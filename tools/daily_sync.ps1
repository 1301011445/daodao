# 程序版本：v0.3 | 2026-12-22 | 第40类落地：新增 Ensure-VoiceRuntime 每轮从 src 补回 %TEMP%\daovoice\play_mp3.py（-VoiceOnly 干跑），修 Temp 清理后语音播放缺件
# 道的每日同步：电脑端和手机端始终是同一版
# 逻辑：源码比 exe 新就重编译；apk 里的页面和 dao.html 不一致就重打；
#       随身版网页跟着 dao.html 走。手机在局域网里从 8848/apk 就能拿到最新包。
param([switch]$VoiceOnly)
$ErrorActionPreference = 'Continue'
$root = 'F:\Daodao'
$log  = Join-Path $root '同步日志.txt'
function Log([string]$m) {
    $line = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + '  ' + $m
    Add-Content -LiteralPath $log -Value $line -Encoding utf8
}

# 第40类落地：声音运行时脚本（play_mp3.py）放 %TEMP%\daovoice，Storage Sense 清临时文件会把它带走。
# 每轮同步开始时从源码目录补回缺失件，已存在且同大小就不动（幂等）。
function Ensure-VoiceRuntime {
    $srcVoice = Join-Path $root 'src\桌面分身'
    $dstVoice = Join-Path $env:TEMP 'daovoice'
    if (-not (Test-Path -LiteralPath $dstVoice)) { New-Item -ItemType Directory -Path $dstVoice -Force | Out-Null }
    $restored = 0
    $srcPlay = Join-Path $srcVoice 'play_mp3.py'
    $dstPlay = Join-Path $dstVoice 'play_mp3.py'
    if (Test-Path -LiteralPath $srcPlay) {
        $need = $true
        if (Test-Path -LiteralPath $dstPlay) {
            $need = ((Get-Item -LiteralPath $dstPlay).Length -ne (Get-Item -LiteralPath $srcPlay).Length)
        }
        if ($need) {
            Copy-Item -LiteralPath $srcPlay -Destination $dstPlay -Force
            $restored = 1
        }
    }
    Log ('语音运行时自还: restored=' + $restored)
    return $restored
}
if ($VoiceOnly) { $null = Ensure-VoiceRuntime; exit 0 }

$srcCs    = Join-Path $root 'src\桌面分身\pet.cs'
$exe      = Join-Path $root '道.exe'
$html     = Join-Path $root 'src\_apk\assets\dao.html'
$apk      = Join-Path $root '道.apk'
$apkSrc   = Join-Path $root 'src\_apk\Dao.apk'
$portable = Join-Path $root '道-随身版.html'
$sevenZ   = 'E:\Tools\7-Zip\7z.exe'
if (-not (Test-Path -LiteralPath $sevenZ)) { $sevenZ = 'C:\Program Files\7-Zip\7z.exe' }
$jdk = 'E:\AndroidTools\jdk_ext\jdk-17.0.20.1+1'
$bt  = 'E:\AndroidTools\sdk\build-tools\34.0.0'
$ks  = Join-Path $root 'src\_apk\dao.jks'
$bd  = 'F:\Daodao\tools\build_exe.ps1'

$changed = @()
Log '--- 每日同步开始 ---'

# 1) 随身版网页
if (Test-Path -LiteralPath $html) {
    $need = $true
    if (Test-Path -LiteralPath $portable) {
        if ((Get-Item -LiteralPath $portable).LastWriteTime -ge (Get-Item -LiteralPath $html).LastWriteTime) { $need = $false }
    }
    if ($need) {
        Copy-Item -LiteralPath $html -Destination $portable -Force
        # 桌面那份是给快捷方式用的入口，跟着一起换，免得点开的还是旧版
        $deskHtml = Join-Path ([Environment]::GetFolderPath('Desktop')) '道-随身版.html'
        Copy-Item -LiteralPath $html -Destination $deskHtml -Force
        $changed += '随身版网页已更新'
        Log '随身版网页已更新'
    }
} else { Log '找不到 dao.html，跳过随身版' }

# 2) 电脑端是否需要重编译
if ((Test-Path -LiteralPath $srcCs) -and (Test-Path -LiteralPath $exe)) {
    if ((Get-Item -LiteralPath $srcCs).LastWriteTime -gt (Get-Item -LiteralPath $exe).LastWriteTime) {
        Log '源码比 exe 新，开始重新编译'
        if (Test-Path -LiteralPath $bd) {
            $bout = Join-Path $root '构建输出.txt'
            # 用独立进程跑构建脚本：它失败时会 exit 1，同进程调用会把本脚本一起终止，
            # 后面打 apk 的步骤就再也不会执行
            $psExe = Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
            & $psExe -NoProfile -ExecutionPolicy Bypass -File $bd *>&1 | Out-File -LiteralPath $bout -Encoding utf8
            $bcode = $LASTEXITCODE
            # 构建脚本成功时输出 BUILD_OK，失败输出 BUILD_FAIL 并以非 0 退出；
            # 不能只看"跑完了"就报编译成功，否则编译失败也会被写成已重新编译
            $okLine   = @(Select-String -LiteralPath $bout -Pattern 'BUILD_OK'   -SimpleMatch -Encoding utf8 | Select-Object -Last 1)
            $failLine = @(Select-String -LiteralPath $bout -Pattern 'BUILD_FAIL' -SimpleMatch -Encoding utf8 | Select-Object -Last 1)
            if ($okLine.Count -gt 0 -and $bcode -eq 0) {
                Log ('编译成功: ' + $okLine[0].Line.Trim())
                $changed += '电脑端已重新编译'
            } else {
                $why = if ($failLine.Count -gt 0) { $failLine[0].Line.Trim() } else { 'exit=' + $bcode }
                Log ('编译失败，旧版继续运行（未部署新 exe）: ' + $why)
                $changed += '电脑端编译失败'
            }
        } else { Log '找不到构建脚本，跳过编译' }
    }
}

# 3) 手机端 apk 里是不是最新的页面
$needApk = $false
if ((Test-Path -LiteralPath $html) -and (Test-Path -LiteralPath $apk)) {
    $tmp = Join-Path $env:TEMP ('daoapk_' + [Guid]::NewGuid().ToString('N').Substring(0,8))
    New-Item -ItemType Directory -Path $tmp -Force | Out-Null
    try {
        & $sevenZ e $apk ('-o' + $tmp) 'assets\dao.html' -y | Out-Null
        if (Test-Path -LiteralPath (Join-Path $tmp 'dao.html')) {
            # 2026-12-18：本机 PATH 缺 System32 时 Get-FileHash 可能不可用，改用 .NET MD5，避免误判后重打 APK
            $md5 = [System.Security.Cryptography.MD5]::Create()
            $b1 = $md5.ComputeHash([System.IO.File]::ReadAllBytes((Join-Path $tmp 'dao.html')))
            $b2 = $md5.ComputeHash([System.IO.File]::ReadAllBytes($html))
            $h1 = ([System.BitConverter]::ToString($b1) -replace '-', '')
            $h2 = ([System.BitConverter]::ToString($b2) -replace '-', '')
            if ($h1 -ne $h2) { $needApk = $true; Log 'apk 内的页面与源码不一致' }
            else { Log 'apk 内页面已是最新' }
        } else { $needApk = $true; Log 'apk 里没找到页面' }
    } catch { $needApk = $true; Log ('读 apk 失败: ' + $_.Exception.Message) }
    Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue
} else { Log '缺 apk 或页面文件，跳过打包' }

if ($needApk) {
    Log '开始重打手机安装包'
    $env:JAVA_HOME = $jdk
    $env:PATH = "$jdk\bin;$bt;$env:PATH"
    $adir = Join-Path $root 'src\_apk'
    $m = Join-Path $adir '_daily_m.apk'
    $a = Join-Path $adir '_daily_a.apk'
    try {
        Copy-Item -LiteralPath $apkSrc -Destination $m -Force
        Push-Location $adir
        & $sevenZ a -tzip $m 'assets\dao.html' | Out-Null
        Pop-Location
        & (Join-Path $bt 'zipalign.exe') -f -p 4 $m $a | Out-Null
        & (Join-Path $bt 'apksigner.bat') sign --ks $ks --ks-pass 'pass:daodao123' --key-pass 'pass:daodao123' --out $apkSrc $a 2>&1 | Out-Null
        & (Join-Path $bt 'apksigner.bat') verify $apkSrc | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Copy-Item -LiteralPath $apkSrc -Destination $apk -Force
            $changed += '手机端安装包已重打'
            Log '安装包已重打，签名校验通过'
        } else { Log '签名校验没过，保留旧包' }
    } catch { Log ('打包出错: ' + $_.Exception.Message) }
    Remove-Item -LiteralPath $m -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $a -Force -ErrorAction SilentlyContinue
}

if ($changed.Count -eq 0) { Log '两端本来就是同一版，无需改动' }
Log ('结果: ' + (($changed | ForEach-Object { $_ }) -join '、'))
# 同步后先自还语音运行时，再做功能体检
$null = Ensure-VoiceRuntime
# 每天收尾做一次功能体检，缺件写进日志（不打断同步）
$chk = Join-Path $root 'tools\check_features.ps1'
if (Test-Path -LiteralPath $chk) {
    try {
        $out = & (Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe') -NoProfile -ExecutionPolicy Bypass -File $chk -Quiet 2>&1
        $tailLines = @($out)
        Log ('功能体检：' + $tailLines[$tailLines.Count - 1])
    } catch { Log ('功能体检失败: ' + $_.Exception.Message) }
}
Log '--- 每日同步结束 ---'