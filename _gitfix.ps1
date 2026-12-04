Set-Location 'F:\Daodao'
$log = 'F:\Daodao\gitfix.log'
"[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] start 1.98" | Out-File -FilePath $log -Encoding utf8 -Append
foreach ($f in @('.git\index.lock','.git\HEAD.lock','.git\refs\remotes\origin\main.lock','.git\ORIG_HEAD.lock','.git\config.lock','.git\packed-refs.lock')) {
  if (Test-Path $f) { Remove-Item -LiteralPath $f -Force -ErrorAction SilentlyContinue }
}
$git = 'E:\Git\cmd\git.exe'
(& $git add -A 2>&1 | Out-String) | Out-File -FilePath $log -Encoding utf8 -Append
(& $git commit -m "1.98 ride head nod on bands + release" 2>&1 | Out-String) | Out-File -FilePath $log -Encoding utf8 -Append
(& $git push 2>&1 | Out-String) | Out-File -FilePath $log -Encoding utf8 -Append
"[$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')] end 1.98" | Out-File -FilePath $log -Encoding utf8 -Append