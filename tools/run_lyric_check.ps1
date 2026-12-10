$env:PYTHONIOENCODING = 'utf-8'
$py = 'E:\Python313\python.exe'
$sc = 'F:\Daodao\tools\lyric_batch.py'
$out = 'F:\Daodao\_lyric_out.txt'
& $py $sc 2>&1 | Out-File -LiteralPath $out -Encoding utf8
