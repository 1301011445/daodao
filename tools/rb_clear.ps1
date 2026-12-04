$log = 'F:\Daodao\rb_clear.log'
function Log($m) { "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') $m" | Out-File -FilePath $log -Append -Encoding utf8 }

$freeBefore = [math]::Round(([System.IO.DriveInfo]::new('F')).AvailableFreeSpace/1MB,1)
Log "START freeMB=$freeBefore"

$n = 0; $err = 0
foreach ($bin in @('F:\$Recycle.Bin')) {
    if (-not (Test-Path -LiteralPath $bin)) { continue }
    Get-ChildItem -LiteralPath $bin -Force -ErrorAction SilentlyContinue | ForEach-Object {
        try { Remove-Item -LiteralPath $_.FullName -Recurse -Force -ErrorAction Stop; $n++ }
        catch { $err++; Log "ERR $($_.Exception.Message) $($_.TargetObject)" }
    }
}
Log "DELETED=$n ERR=$err"

# 兜底：让 Shell 走一次清空
try { Clear-RecycleBin -DriveLetter F -Force -ErrorAction Stop; Log 'SHELL_EMPTY=ok' } catch { Log "SHELL_EMPTY=fail $($_.Exception.Message)" }

$freeAfter = [math]::Round(([System.IO.DriveInfo]::new('F')).AvailableFreeSpace/1MB,1)
Log "DONE freeMB=$freeAfter gained=$([math]::Round($freeAfter-$freeBefore,1))"
