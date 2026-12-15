# Daily auto inspection runner for Dao  (v1.2 2026-12-15)
#   ① 结论直接取 inspect_dao.py 的退出码（0=PASS 1=FAIL 其它=出错），不再正则匹配中文"结论"——
#      以前用重定向文本匹配，计划任务里编码一变就失手（v1.1 在 08:23 那次就判成 UNKNOWN）
#   ② _last_run.txt 改为复制巡检报告本体（python 自己写的 UTF-8 文件），而不是复制重定向日志
#   ③ 任务退出码只表示"跑没跑成"：报告写出来了就是成功，结论在报告里
$ErrorActionPreference = 'Continue'
$py     = 'F:\Daodao\tools\inspect_dao.py'
$log    = 'F:\Daodao\tools\_inspect_out.txt'
$dst    = 'F:\Daodao\tools\_last_run.txt'
$repDir = 'F:\Daodao\巡检报告'

$started = Get-Date
$env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'
if (Test-Path -LiteralPath $log) { Remove-Item -LiteralPath $log -Force -ErrorAction SilentlyContinue }
& 'E:\Python313\python.exe' -X utf8 $py *> $log
$code = $LASTEXITCODE

# 结论 = 退出码
$verdict = switch ($code) { 0 { 'PASS' } 1 { 'FAIL' } default { ('ERROR(' + $code + ')') } }

# 找本次刚写出的巡检报告
$rep = $null
if (Test-Path -LiteralPath $repDir) {
    $rep = Get-ChildItem -LiteralPath $repDir -Filter '巡检_*.txt' -ErrorAction SilentlyContinue |
           Where-Object { $_.LastWriteTime -ge $started.AddMinutes(-1) } |
           Sort-Object LastWriteTime -Descending | Select-Object -First 1
}
$reportOk = $false
if ($rep) {
    $reportOk = ($rep.Length -gt 200)
    try { Copy-Item -LiteralPath $rep.FullName -Destination $dst -Force } catch { }
}
if (-not $reportOk) {
    # 兜底：报告没落地就看重定向日志（多半是 python 直接崩了）
    if ((Test-Path -LiteralPath $log) -and ((Get-Item -LiteralPath $log).Length -gt 200)) {
        $reportOk = $true
        try { Copy-Item -LiteralPath $log -Destination $dst -Force } catch { }
    }
}

# --- 两页版本核对（下载页 / 版本清单页） ---
$appVer = $null
$cs = 'F:\Daodao\src\桌面分身\pet.cs'
if (Test-Path -LiteralPath $cs) {
    $m = [regex]::Match([IO.File]::ReadAllText($cs, [Text.Encoding]::UTF8), 'APP_VER\s*=\s*(\d+)')
    if ($m.Success) { $appVer = $m.Groups[1].Value }
}
$pageLines = @()
foreach ($pg in @(
        @{ n = '下载页'; p = 'F:\Daodao\引导页_src\index.html'; app = 'app_17hnj8acgs2' },
        @{ n = '清单页'; p = 'F:\Daodao\版本清单_src\index.html'; app = 'app_17hpue26uuw' })) {
    if (-not (Test-Path -LiteralPath $pg.p)) {
        $pageLines += ('[page] {0}({1}) 源文件不在本机' -f $pg.n, $pg.app); continue
    }
    $t = [IO.File]::ReadAllText($pg.p, [Text.Encoding]::UTF8)
    $mv = [regex]::Match($t, 'data-ver="(\d+)"')
    $pv = if ($mv.Success) { $mv.Groups[1].Value } else { '?' }
    $state = if ($appVer -and $pv -eq $appVer) { 'OK' } else { 'MISMATCH' }
    $pageLines += ('[page] {0}({1}) data-ver={2} 程序={3} {4}' -f $pg.n, $pg.app, $pv, $appVer, $state)
}

$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
$elapsed = [int]((Get-Date) - $started).TotalSeconds
$repName = if ($rep) { $rep.Name } else { '无' }
$tail = @(('[runner] ' + $stamp + ' exit=' + $code + ' verdict=' + $verdict + ' 用时=' + $elapsed + 's 报告=' + $repName)) + $pageLines
Add-Content -LiteralPath $dst -Value '' -Encoding UTF8
Add-Content -LiteralPath $dst -Value $tail -Encoding UTF8

if ($reportOk) { exit 0 }
exit 1