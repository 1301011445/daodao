# 主动找事 定时入口（每 2 小时跑一次，只跑只读巡检，不改代码）
$log = "F:\Daodao\自我状态\主动找事日志.txt"
$ts = Get-Date -Format "yyyy-MM-dd HH:mm"
$out = & "E:\Python313\python.exe" -X utf8 "F:\Daodao\tools\主动找事.py" --run 2>&1
$last = ($out | Select-Object -Last 1) -join ""
"[{0}] {1}" -f $ts, $last | Out-File -LiteralPath $log -Append -Encoding utf8