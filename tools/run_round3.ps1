$env:PYTHONIOENCODING = 'utf-8'
$out = 'F:\Daodao\_round3_out.txt'
& 'E:\Python313\python.exe' 'F:\Daodao\tools\run_round3.py' 2>&1 | Out-File -LiteralPath $out -Encoding utf8
