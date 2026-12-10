$env:PYTHONIOENCODING = 'utf-8'
$py = 'E:\Python313\python.exe'
$out = 'F:\Daodao\_review_out.txt'
& $py 'F:\Daodao\tools\run_review.py' 2>&1 | Out-File -LiteralPath $out -Encoding utf8
