# 发布一个页面并等到 finished。用法：deploy_page.ps1 <目录> <app_id>
param([string]$dir, [string]$appId)
$ErrorActionPreference = 'Continue'
$page = Join-Path $dir 'index.html'
if (-not (Test-Path -LiteralPath $page)) { "DEPLOY_FAIL no page: $page"; exit 1 }
Push-Location $dir
$out = (& lark-cli apps +deploy --file-path ./index.html --app-id $appId 2>$null | Out-String)
Pop-Location
$st = $out.IndexOf('{')
if ($st -lt 0) { "DEPLOY_FAIL raw: " + ($out -replace "`r?`n", ' '); exit 1 }
$j = $null
try { $j = $out.Substring($st) | ConvertFrom-Json } catch { }
if (-not $j) { "DEPLOY_FAIL json"; exit 1 }
if ($j.ok -ne $true) { "DEPLOY_FAIL " + (($j.error | ConvertTo-Json -Depth 4 -Compress)); exit 1 }
$rid = $j.data.release_id
$url = $j.data.online_url
for ($i = 0; $i -lt 18 -and -not $url; $i++) {
    Start-Sleep -Seconds 10
    $r = & lark-cli apps +release-get --app-id $appId --release-id $rid 2>&1 | Out-String
    $s2 = $r.IndexOf('{')
    if ($s2 -lt 0) { continue }
    $rj = $null
    try { $rj = $r.Substring($s2) | ConvertFrom-Json } catch { continue }
    "  status=" + $rj.data.status
    if ($rj.data.status -eq 'finished') { $url = $rj.data.online_url; break }
}
if ($url) { "DEPLOY_OK $appId -> $url" } else { "DEPLOY_PENDING $appId release=$rid" }
