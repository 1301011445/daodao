import sqlite3, os, shutil
paths = [
    os.path.expandvars(r"%LOCALAPPDATA%\Doubao\User Data\aha\users\3577ece9622acc702a58cc317c5d7ac7\profile_explorer\Network\Cookies"),
    os.path.expandvars(r"%LOCALAPPDATA%\Doubao\User Data\Default\Network\Cookies"),
]
for p in paths:
    tmp = os.path.expandvars(r"%TEMP%\ck_probe2.db")
    try:
        shutil.copy(p, tmp)
        c = sqlite3.connect(tmp)
        rows = c.execute("select host_key,name,length(encrypted_value) from cookies where host_key like '%goofish%' or host_key like '%taobao%' or host_key like '%alibaba%' limit 20").fetchall()
        print(os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))), "=>", rows)
    except Exception as e:
        print("ERR", p, e)
# 找 aha profile 目录
root = os.path.expandvars(r"%LOCALAPPDATA%\Doubao\User Data\aha")
for d in os.listdir(root):
    print("aha/", d)
u = os.path.join(root, "users", "3577ece9622acc702a58cc317c5d7ac7")
if os.path.isdir(u):
    print(os.listdir(u))
    for r, ds, fs in os.walk(u):
        if r.count(os.sep) - u.count(os.sep) <= 2:
            print(r, ds[:10], fs[:10])