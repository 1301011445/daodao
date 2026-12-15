# -*- coding: utf-8 -*-
# 程序版本：v0.1 | 2026-12-15 | 一条命令把「发版完没完」全查一遍：五处版本、包体、/ping、两页本地与线上
import io, json, os, re, sys, socket, urllib.request

F = r"F:\Daodao"
out = []
def ok(name, cond, detail):
    out.append(("PASS" if cond else "FAIL", name, detail))

def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()

pet = read(os.path.join(F, r"src\桌面分身\pet.cs"))
m = re.search(r"APP_VER\s*=\s*(\d+)", pet)
app_ver = m.group(1) if m else "?"

html = read(os.path.join(F, r"src\_apk\assets\dao.html"))
m = re.search(r"HTML_VER\s*=\s*'(\d+)'", html)
html_ver = m.group(1) if m else "?"

mf = read(os.path.join(F, r"src\_apk\AndroidManifest.xml"))
vc = (re.search(r'android:versionCode="(\d+)"', mf) or [None, "?"])[1]
vn = (re.search(r'android:versionName="([^"]+)"', mf) or [None, "?"])[1]

exe_p = os.path.join(F, "道.exe"); apk_p = os.path.join(F, "道.apk")
exe_sz = os.path.getsize(exe_p) if os.path.exists(exe_p) else -1
apk_sz = os.path.getsize(apk_p) if os.path.exists(apk_p) else -1

led = json.load(io.open(os.path.join(F, r"自我状态\版本账本.json"), encoding="utf-8"))
real_pc = str((led.get("真用", {}).get("电脑", {}) or {}).get("版本", "?"))
real_ph = str((led.get("真用", {}).get("手机", {}) or {}).get("版本", "?"))

ping = ""
try:
    ping = urllib.request.urlopen("http://127.0.0.1:8848/ping", timeout=4).read().decode("utf-8", "replace")
except Exception as e:
    ping = "ERR:%s" % e
app_ver_ping = (re.search(r"\|(\d+)\|", ping) or [None, "?"])[1]

P1 = os.path.join(r"C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html")
P2 = os.path.join(r"C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html")
lv1 = (re.search(r'data-ver="(\d+)"', read(P1)) or [None, "?"])[1] if os.path.exists(P1) else "MISS"
lv2 = (re.search(r'data-ver="(\d+)"', read(P2)) or [None, "?"])[1] if os.path.exists(P2) else "MISS"

def online(app_id):
    try:
        s = urllib.request.urlopen("https://4mf81m04wehh3.doubao.link/app/%s" % app_id, timeout=20).read().decode("utf-8", "replace")
        return (re.search(r'data-ver="(\d+)"', s) or [None, "?"])[1]
    except Exception as e:
        return "ERR"

ov1 = online("app_17hpue26uuw"); ov2 = online("app_17jdxkgf27q")

# 判据
ok("五处同号", len({app_ver, html_ver, vc, lv1, lv2}) == 1 and app_ver != "?",
   "源码exe=%s html=%s manifest=%s/%s 本地清单=%s 本地落地=%s" % (app_ver, html_ver, vc, vn, lv1, lv2))
ok("已在线运行", ping.startswith("OK|") and app_ver_ping == app_ver, "ping=%s" % ping.strip())
ok("线上两页同步", ov1 == app_ver and ov2 == app_ver, "清单线上=%s 落地线上=%s 期望=%s" % (ov1, ov2, app_ver))
ok("包体存在", exe_sz > 30_000_000 and apk_sz > 30_000_000, "exe=%d B apk=%d B" % (exe_sz, apk_sz))
ok("电脑真用对齐", real_pc == app_ver, "账本真用电脑=%s" % real_pc)
ok("手机真用对齐", real_ph == app_ver, "账本真用手机=%s（落后就记 Q-007，不算本轮失败）" % real_ph)

for st, name, detail in out:
    print("%s %-10s %s" % (st, name, detail))
hard = [o for o in out if o[0] == "FAIL" and o[1] != "手机真用对齐"]
print("RELEASE_SELFCHECK|checks=%d|hard_fail=%d|%s" % (len(out), len(hard), "PASS" if not hard else "FAIL"))
print("版本身份：v%s（%s）｜exe %d B｜apk %d B" % (app_ver, vn, exe_sz, apk_sz))
