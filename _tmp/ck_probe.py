import sqlite3, os, shutil, glob
paths = [
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\Network\Cookies"),
    os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Network\Cookies"),
]
roots = [os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data"), os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data")]
for r in roots:
    if os.path.isdir(r):
        for d in os.listdir(r):
            if d.startswith("Profile"):
                paths.append(os.path.join(r, d, "Network", "Cookies"))
for p in paths:
    if not os.path.exists(p):
        print("MISS", p); continue
    tmp = os.path.expandvars(r"%TEMP%\ck_probe.db")
    try:
        shutil.copy(p, tmp)
        c = sqlite3.connect(tmp)
        rows = c.execute("select host_key,count(*),max(expires_utc) from cookies where host_key like '%goofish%' or host_key like '%taobao%' group by host_key").fetchall()
        print(p, "=>", rows[:8])
    except Exception as e:
        print("ERR", p, e)
# 查找其它可能含 goofish 的 Cookies 文件
for pat in [r"C:\Users\LDY\AppData\Local\Doubao\User Data\**\Cookies", r"C:\Users\LDY\AppData\Roaming\**\Cookies", r"F:\Daodao\**\Cookies"]:
    for f in glob.glob(pat, recursive=True)[:20]:
        print("FOUND", f)