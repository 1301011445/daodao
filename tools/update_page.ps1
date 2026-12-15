# 每天把下载页的版本号、体积、日期对齐本机真实安装包，然后发布
# v1.2 2026-12-15：
#   ① 先查直链能不能下、字节数对不对；对不上就只记日志，绝不把版本号往前推
#      （12-15 发现页面上 data-exe/data-apk 两个 aka 直链已 404，而 v1.1 仍会把 data-ver 推到 234，
#        等于对外宣称发了新包、点下去却下不到东西）
#   ② 体积文字改成通用匹配：电脑/手机 X.X MB、道.exe · vX.XX · X.X MB
#   ③ appId 用下载页 app_17hnj8acgs2；lark-cli 只在豆包会话沙箱里，扫 sandbox_envs_dir 取最新
#   ④ 日志独立到 tools\_page_out.txt
param([switch]$NoPublish)   # -NoPublish 只对齐源码不发布，用于排障试跑
$ErrorActionPreference = 'Continue'
$src = 'F:\Daodao\引导页_src'
$page = Join-Path $src 'index.html'
$repo = 'F:\Daodao'
$appId = 'app_17hnj8acgs2'
$log = Join-Path $repo 'tools\_page_out.txt'

function Find-LarkCli {
    $c = @(Get-Command lark-cli.exe -ErrorAction SilentlyContinue)
    if ($c.Count -gt 0) { return $c[0].Source }
    $c = @(Get-Command lark-cli -ErrorAction SilentlyContinue)
    if ($c.Count -gt 0) { return $c[0].Source }
    $base = Join-Path $env:LOCALAPPDATA 'Doubao\User Data\Default\sandbox_envs_dir\envs'
    if (Test-Path -LiteralPath $base) {
        $hit = Get-ChildItem -LiteralPath $base -Recurse -Depth 2 -Filter 'lark-cli.exe' -ErrorAction SilentlyContinue |
               Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($hit) { return $hit.FullName }
    }
    return $null
}

function L($m) {
    $line = "[{0}] {1}" -f (Get-Date -f 'yyyy-MM-dd HH:mm:ss'), $m
    Add-Content -LiteralPath $log -Value $line -Encoding UTF8
    $all = @(Get-Content -LiteralPath $log -Encoding UTF8)
    if ($all.Count -gt 200) { [IO.File]::WriteAllLines($log, $all[($all.Count-200)..($all.Count-1)], (New-Object Text.UTF8Encoding($true))) }
}

# 直链体检：返回 @{ ok=bool; length=远端字节; note=说明 }
function Test-PkgLink($url) {
    if (-not $url) { return @{ ok = $false; length = $null; note = '没有直链' } }
    $ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
    try {
        $resp = & curl.exe -sIL -A $ua --max-time 25 $url 2>$null | Out-String
    } catch { return @{ ok = $false; length = $null; note = 'curl 调不起来' } }
    $code = [regex]::Match($resp, 'HTTP/[\d\.]+\s+(\d{3})').Groups[1].Value
    $len = [regex]::Match($resp, '(?im)^content-length:\s*(\d+)').Groups[1].Value
    if ($code -ne '200') { return @{ ok = $false; length = $null; note = ('HTTP ' + $code) } }
    if (-not $len) { return @{ ok = $false; length = $null; note = '拿不到 Content-Length' } }
    return @{ ok = $true; length = [int64]$len; note = ('HTTP 200 len=' + $len) }
}

if (-not (Test-Path -LiteralPath $page)) { L '下载页源码不在本机，本轮跳过网页更新'; exit 0 }

# 当前真实版本号：以程序为准
$ver = $null
$cs = Join-Path $repo 'src\桌面分身\pet.cs'
if (Test-Path -LiteralPath $cs) {
    $m = [regex]::Match([IO.File]::ReadAllText($cs, [Text.Encoding]::UTF8), 'APP_VER\s*=\s*(\d+)')
    if ($m.Success) { $ver = $m.Groups[1].Value }
}
$raw = [IO.File]::ReadAllText($page, [Text.Encoding]::UTF8)
if (-not $ver) { $ver = [regex]::Match($raw, 'data-ver="(\d+)"').Groups[1].Value }

$exe = Get-Item -LiteralPath (Join-Path $repo '道.exe') -ErrorAction SilentlyContinue
$apk = Get-Item -LiteralPath (Join-Path $repo '道.apk') -ErrorAction SilentlyContinue
$exeMB = if ($exe) { [math]::Round($exe.Length / 1MB, 1) } else { $null }
$apkMB = if ($apk) { [math]::Round($apk.Length / 1MB, 1) } else { $null }

# ---- 闸门：直链必须能下，且字节数和本地包一致 ----
$lnkExe = [regex]::Match($raw, 'data-exe="([^"]+)"').Groups[1].Value
$lnkApk = [regex]::Match($raw, 'data-apk="([^"]+)"').Groups[1].Value
$chkExe = Test-PkgLink $lnkExe
$chkApk = Test-PkgLink $lnkApk
$okExe = $chkExe.ok -and $exe -and ($chkExe.length -eq $exe.Length)
$okApk = $chkApk.ok -and $apk -and ($chkApk.length -eq $apk.Length)
L ('直链体检 电脑: ' + $chkExe.note + ' 本地=' + $(if ($exe) { $exe.Length } else { '无' }) + ' -> ' + $(if ($okExe) { '符' } else { '不符' }))
L ('直链体检 手机: ' + $chkApk.note + ' 本地=' + $(if ($apk) { $apk.Length } else { '无' }) + ' -> ' + $(if ($okApk) { '符' } else { '不符' }))
if (-not ($okExe -and $okApk)) {
    L ('包体没对上（程序 v' + $ver + '，页面直链下的还是旧包或已失效），本轮不改版本号、不发布；发版请先传新包换 data-exe/data-apk')
    exit 0
}

$today = Get-Date -f 'yyyy-MM-dd'
$before = $raw
$raw = $raw -replace 'data-ver="\d+"', ('data-ver="' + $ver + '"')
if ($exeMB) { $raw = $raw -replace '(电脑\s*|道\.exe[^\d]{0,12})\d+\.\d+\s*MB', ('${1}' + $exeMB + ' MB') }
if ($apkMB) { $raw = $raw -replace '(手机\s*|道\.apk[^\d]{0,12})\d+\.\d+\s*MB', ('${1}' + $apkMB + ' MB') }
$raw = [regex]::Replace($raw, '\d{4}-\d{2}-\d{2}', $today)

if ($raw -eq $before) {
    L ('下载页内容已经是最新的（v' + $ver + ' / 电脑 ' + $exeMB + 'MB / 手机 ' + $apkMB + 'MB / ' + $today + '）')
} else {
    Copy-Item -LiteralPath $page -Destination (Join-Path $src ('index.v' + $ver + '.bak')) -Force
    [IO.File]::WriteAllText($page, $raw, (New-Object Text.UTF8Encoding($false)))
    L ('下载页已对齐：v' + $ver + ' / 电脑 ' + $exeMB + 'MB / 手机 ' + $apkMB + 'MB / ' + $today)
}

# ---- 版本清单页同步（同一套闸门之后才动，保证两页 data-ver / 字节数一起走） ----
$manSrc = 'F:\Daodao\版本清单_src'
$manPage = Join-Path $manSrc 'index.html'
$manApp = 'app_17hpue26uuw'
if (Test-Path -LiteralPath $manPage) {
    $mr = [IO.File]::ReadAllText($manPage, [Text.Encoding]::UTF8)
    $mbefore = $mr
    $mr = $mr -replace 'data-ver="\d+"', ('data-ver="' + $ver + '"')
    if ($exe) { $mr = $mr -replace '(电脑\s*)[\d,]+(\s*字节)', ('${1}' + $exe.Length.ToString('N0').Replace(',', ',') + '${2}') }
    if ($apk) { $mr = $mr -replace '(手机\s*)[\d,]+(\s*字节)', ('${1}' + $apk.Length.ToString('N0') + '${2}') }
    if ($mr -ne $mbefore) {
        Copy-Item -LiteralPath $manPage -Destination (Join-Path $manSrc ('index.v' + $ver + '.bak')) -Force
        [IO.File]::WriteAllText($manPage, $mr, (New-Object Text.UTF8Encoding($false)))
        L ('清单页已对齐：v' + $ver + ' / 电脑 ' + $exe.Length + ' 字节 / 手机 ' + $apk.Length + ' 字节')
    } else {
        L ('清单页已经是最新的（v' + $ver + '）')
    }
}

# 发布（cwd 与 lark-cli 必须同一条命令，路径用相对）
if ($NoPublish) { L '（-NoPublish 试跑）只对齐源码，不发布'; exit 0 }
$cli = Find-LarkCli
if (-not $cli) {
    L 'lark-cli 不在本机（只有豆包会话沙箱里有），本轮只对齐源码、不发布；要发布请在豆包会话里跑一次'
    exit 0
}
L ('lark-cli = ' + $cli)

function Publish($dir, $id, $name) {
    Push-Location $dir
    $out = (& $cli apps +deploy --file-path ./index.html --app-id $id 2>$null | Out-String)
    Pop-Location
    $json = $null
    $st = $out.IndexOf('{')
    if ($st -ge 0) { try { $json = $out.Substring($st) | ConvertFrom-Json } catch { } }
    if (-not $json) {
        L ($name + ' 发布返回看不懂: ' + ($out -replace "`r?`n", ' ').Substring(0, [Math]::Min(160, $out.Length)))
        return $false
    }
    if ($json.ok -ne $true) {
        L ($name + ' 发布失败: ' + ($json.error | ConvertTo-Json -Depth 4 -Compress))
        return $false
    }
    $url = $json.data.online_url
    $rid = $json.data.release_id
    if (-not $url -and $rid) {
        for ($i = 0; $i -lt 12; $i++) {
            Start-Sleep -Seconds 10
            $r = & $cli apps +release-get --app-id $id --release-id $rid 2>&1 | Out-String
            $st2 = $r.IndexOf('{')
            if ($st2 -lt 0) { continue }
            try { $rj = $r.Substring($st2) | ConvertFrom-Json } catch { continue }
            if ($rj.data.status -eq 'finished') { $url = $rj.data.online_url; break }
        }
    }
    if ($url) { L ($name + ' 已发布 -> ' + $url) } else { L ($name + ' 发布受理了，但没等到完成（release ' + $rid + '）') }
    return $true
}

$okDl = Publish $src $appId '下载页'
$okMan = $true
if (Test-Path -LiteralPath $manPage) { $okMan = Publish $manSrc $manApp '清单页' }
if ($okDl -and $okMan) { exit 0 } else { exit 1 }