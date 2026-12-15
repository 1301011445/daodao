# 道 · 计划任务健康巡检
# v1.0 2026-12-15 | 把所有 Dao*/DAO* 任务的最近结果、下次触发、关键设置汇总成一张表
#   判据：上次结果非 0 且不是"正在运行(0x41301)"→ 记 FAIL；已启用却没有任何下次触发 → 记 NONE
#   只读不修，输出 F:\Daodao\tools\_任务健康.txt，末尾附一行汇总，供人一眼看红点
$ErrorActionPreference = 'Continue'
$out = 'F:\Daodao\tools\_任务健康.txt'
$now = Get-Date

$rows = @()
foreach ($t in (Get-ScheduledTask | Where-Object { $_.TaskName -like 'Dao*' -or $_.TaskName -like 'DAO*' } | Sort-Object TaskName)) {
    $i = Get-ScheduledTaskInfo -TaskName $t.TaskName -TaskPath $t.TaskPath -ErrorAction SilentlyContinue
    $s = $t.Settings
    $code = if ($i) { [uint32]$i.LastTaskResult } else { 0 }
    $next = if ($i -and $i.NextRunTime) { $i.NextRunTime.ToString('MM-dd HH:mm') } else { '' }
    $last = if ($i -and $i.LastRunTime -and $i.LastRunTime.Year -gt 1999) { $i.LastRunTime.ToString('MM-dd HH:mm') } else { '--' }

    $verdict = 'OK'
    if ($t.State -eq 'Disabled') { $verdict = 'OFF' }
    elseif ($code -eq 0x41301) { $verdict = 'RUN' }
    elseif ($code -ne 0) { $verdict = 'FAIL' }
    elseif (-not $next) { $verdict = 'NONE' }
    # 常驻型任务：进程还在就算正常（直接拉起 exe 的任务，退出码 -1 是常态）
    if ($t.TaskName -eq 'DaoPetBoot' -and (Get-Process -Name '道' -ErrorAction SilentlyContinue)) { $verdict = 'RUN' }

    $rows += [pscustomobject]@{
        V       = $verdict
        Name    = $t.TaskName
        State   = $t.State
        Last    = $last
        Code    = ('0x{0:X8}' -f $code)
        Next    = $(if ($next) { $next } else { '--' })
        Batt    = $(if ($s.DisallowStartIfOnBatteries) { '禁' } else { '允' })
        CatchUp = $(if ($s.StartWhenAvailable) { '补' } else { '-' })
        Limit   = $s.ExecutionTimeLimit
        Retry   = $s.RestartCount
    }
}

$bad = @($rows | Where-Object { $_.V -eq 'FAIL' -or $_.V -eq 'NONE' })

# 页面版本一致性（只报不改）
$appVer = $null
$cs = 'F:\Daodao\src\桌面分身\pet.cs'
if (Test-Path -LiteralPath $cs) {
    $m = [regex]::Match([IO.File]::ReadAllText($cs, [Text.Encoding]::UTF8), 'APP_VER\s*=\s*(\d+)')
    if ($m.Success) { $appVer = $m.Groups[1].Value }
}
$pageNote = @()
foreach ($pg in @(
        @{ n = '下载页'; p = 'F:\Daodao\引导页_src\index.html' },
        @{ n = '清单页'; p = 'F:\Daodao\版本清单_src\index.html' })) {
    if (-not (Test-Path -LiteralPath $pg.p)) { $pageNote += ('{0} 源文件缺失' -f $pg.n); continue }
    $txt = [IO.File]::ReadAllText($pg.p, [Text.Encoding]::UTF8)
    $pv = [regex]::Match($txt, 'data-ver="(\d+)"').Groups[1].Value
    $pageNote += ('{0} data-ver={1} 程序={2} {3}' -f $pg.n, $pv, $appVer, $(if ($pv -eq $appVer) { 'OK' } else { 'MISMATCH' }))
}

# 安装包直链体检（下载页 data-exe / data-apk 到底能不能下、字节数对不对）
$linkNote = @()
$dlPage = 'F:\Daodao\引导页_src\index.html'
if (Test-Path -LiteralPath $dlPage) {
    $dl = [IO.File]::ReadAllText($dlPage, [Text.Encoding]::UTF8)
    foreach ($k in @(@{ n = '电脑'; a = 'data-exe'; f = 'F:\Daodao\道.exe' }, @{ n = '手机'; a = 'data-apk'; f = 'F:\Daodao\道.apk' })) {
        $u = [regex]::Match($dl, ($k.a + '="([^"]+)"')).Groups[1].Value
        $local = if (Test-Path -LiteralPath $k.f) { (Get-Item -LiteralPath $k.f).Length } else { $null }
        $resp = & curl.exe -sIL -A 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0' --max-time 20 $u 2>$null | Out-String
        $code = [regex]::Match($resp, 'HTTP/[\d\.]+\s+(\d{3})').Groups[1].Value
        $len = [regex]::Match($resp, '(?im)^content-length:\s*(\d+)').Groups[1].Value
        $v = if ($code -ne '200') { '断链(HTTP ' + $code + ')' } elseif ($len -and $local -and ([int64]$len -eq $local)) { 'OK' } else { '旧包(远端' + $len + ' 本地' + $local + ')' }
        $linkNote += ('{0} {1}' -f $k.n, $v)
    }
}

$lines = @()
$lines += ('道 · 计划任务健康巡检  {0}' -f $now.ToString('yyyy-MM-dd HH:mm:ss'))
$lines += ''
$lines += ($rows | Format-Table -AutoSize | Out-String).TrimEnd()
$lines += ''
$lines += ('[页面] ' + ($pageNote -join ' | '))
$lines += ('[直链] ' + ($linkNote -join ' | '))
$lines += ('[汇总] 共 {0} 个任务，异常 {1} 个{2}' -f $rows.Count, $bad.Count, $(if ($bad.Count) { '：' + (($bad | ForEach-Object { $_.Name + '(' + $_.V + ')' }) -join '、') } else { '' }))

[IO.File]::WriteAllLines($out, $lines, (New-Object Text.UTF8Encoding($false)))
Add-Content -LiteralPath 'F:\Daodao\tools\_last_run.txt' -Value ('[health] ' + $now.ToString('yyyy-MM-dd HH:mm:ss') + ' 任务=' + $rows.Count + ' 异常=' + $bad.Count + ' -> ' + (($bad | ForEach-Object { $_.Name }) -join '、')) -Encoding UTF8
exit 0