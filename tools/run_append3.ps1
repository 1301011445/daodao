$env:PYTHONIOENCODING = 'utf-8'
$out = 'F:\Daodao\_append3_out.txt'
& 'E:\Python313\python.exe' 'F:\Daodao\tools\append_ledgers3.py' 2>&1 | Out-File -LiteralPath $out -Encoding utf8
