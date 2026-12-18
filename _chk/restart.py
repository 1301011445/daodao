import subprocess, time, os
subprocess.run(['taskkill','/F','/IM','道.exe'], capture_output=True)
time.sleep(2)
os.startfile(r'F:\Daodao\道.exe')
print('started')