@echo off
cd /d "F:\Daodao"
ping 127.0.0.1 -n 4 >nul
move /y "F:\Daodao\updates\µÀ.exe" "F:\Daodao\µÀ.exe" >nul
ping 127.0.0.1 -n 3 >nul
explorer.exe "F:\Daodao\µÀ.exe"
del "%~f0"
