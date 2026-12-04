$ErrorActionPreference = 'Continue'
$git = 'E:\Git\cmd\git.exe'
$root = 'F:\Daodao'
$log = Join-Path $root 'gitfix.log'
function L($s) { Add-Content -LiteralPath $log -Value ("[" + (Get-Date -Format 'yyyy-MM-dd HH:mm:ss') + "] " + $s) -Encoding utf8 }
Set-Location $root
$locks = @('.git\HEAD.lock','.git\index.lock','.git\packed-refs.lock','.git\AUTO_MERGE.lock','.git\refs\heads\main.lock','.git\refs\remotes\origin\main.lock')
foreach ($l in $locks) { $p = Join-Path $root $l; if (Test-Path -LiteralPath $p) { try { Remove-Item -LiteralPath $p -Force; L ("del " + $l) } catch { L ("del fail " + $l + " " + $_.Exception.Message) } } }
$out1 = & $git add -A 2>&1 | Out-String
L ("add: " + $out1.Trim())
$out2 = & $git commit -m "1.96 手机端骑乘动作对齐桌面：位移推相位、0.16s 强度阻尼、落蹄冲击、停步 0.40s 落回蹄位" 2>&1 | Out-String
L ("commit: " + $out2.Trim())
$out3 = & $git push origin main 2>&1 | Out-String
L ("push: " + $out3.Trim())
$out4 = & $git log --oneline -2 2>&1 | Out-String
L ("log: " + $out4.Trim())
L "DONE"
