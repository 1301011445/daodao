$env:PYTHONIOENCODING = 'utf-8'
$py = 'E:\Python313\python.exe'
$sc = 'F:\Daodao\tools\append_ledgers.py'
$out = 'F:\Daodao\_append_out.txt'
& $py $sc 2>&1 | Out-File -LiteralPath $out -Encoding utf8
