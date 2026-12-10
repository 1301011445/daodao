$env:PYTHONIOENCODING = 'utf-8'
$py = 'E:\Python313\python.exe'
$out = 'F:\Daodao\_append2_out.txt'
& $py 'F:\Daodao\tools\append_ledgers2.py' 2>&1 | Out-File -LiteralPath $out -Encoding utf8
