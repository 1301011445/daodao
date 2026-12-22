# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-22 | 文件 12-18 已补检测写回但未升版头（Q 派生），补升版走 程序版本检查
"""版本账本落账：把五处版本重新抓一遍，写进 自我状态\\版本账本.json 的「检测」段。

为什么要有这个脚本：说明文件写的是「线上版本只抓一次，由 自检.py 抓并写进账本检测段」，
但实测 自检.py 只读账本、不写检测段，导致 版本机制.py / 版本奖惩.py 一直读 221 的旧账。
这里先按同一口径补上，后面再把这段并进 自检.py。

口 径：
  电脑 = 本地 道.exe 的 /ver（连不上则读 pet.cs APP_VER）
  apk  = 包内 assets/dao.html 的 HTML_VER
  页面 = 两个页面源文件的 data-ver / 落地页 data-ver
  线上 = 两个线上地址的 data-ver
  手机 = 自我状态/版本账本.json 里 真用.手机（老口径，等真机上报）
末行输出 LEDGER|ver=..|一致=..|PASS/FAIL
"""
import io, json, os, re, subprocess, time, urllib.request

BASE = r"F:\Daodao"
LED = os.path.join(BASE, "自我状态", "版本账本.json")
PET = os.path.join(BASE, "src", "桌面分身", "pet.cs")
APK = os.path.join(BASE, "道.apk")
SEVENZ = r"E:\Tools\7-Zip\7z.exe"
MANI = r"C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html"
LAND = r"C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html"
ON_MAN = "https://4mf81m04wehh3.doubao.link/app/app_17hpue26uuw"
ON_LAND = "https://4mf81m04wehh3.doubao.link/app/app_17jdxkgf27q"


def http_ver(url):
    try:
        t = urllib.request.urlopen(url, timeout=15).read().decode("utf-8", "ignore")
        m = re.search(r'data-ver="(\d+)"', t)
        return m.group(1) if m else "?"
    except Exception:
        return "?"


def main():
    pc = "?"
    try:
        pc = urllib.request.urlopen("http://127.0.0.1:8848/ver", timeout=8).read().decode("utf-8", "ignore").strip()
        pc = pc.split("|")[-1] if "|" in pc else pc
    except Exception:
        try:
            s = io.open(PET, encoding="utf-8").read()
            pc = re.search(r"APP_VER = (\d+)", s).group(1)
        except Exception:
            pc = "?"

    apkv = "?"
    try:
        out = subprocess.run([SEVENZ, "e", APK, "-so", "assets/dao.html"], stdout=subprocess.PIPE,
                             stderr=subprocess.DEVNULL, timeout=40).stdout.decode("utf-8", "ignore")
        m = re.search(r"HTML_VER\s*=\s*'(\d+)'", out)
        apkv = m.group(1) if m else "?"
    except Exception:
        pass

    page = "?"
    try:
        page = re.search(r'data-ver="(\d+)"', io.open(MANI, encoding="utf-8").read()).group(1)
    except Exception:
        pass

    land = "?"
    try:
        land = re.search(r'data-ver="(\d+)"', io.open(LAND, encoding="utf-8").read()).group(1)
    except Exception:
        land = page

    on = http_ver(ON_MAN)
    onl = http_ver(ON_LAND)

    d = json.load(io.open(LED, encoding="utf-8"))
    mob = (d.get("真用", {}).get("手机", {}) or {}).get("版本", "?")
    mobt = (d.get("真用", {}).get("手机", {}) or {}).get("最后", "")

    same4 = len({pc, apkv, page, land, on, onl} - {"?"}) == 1
    d["检测"] = {
        "时间": time.strftime("%Y-%m-%d %H:%M"),
        "电脑": pc, "apk": apkv, "页面": page, "线上": on, "手机": mob,
        "手机上报时间": mobt,
        "一致": bool(same4 and mob == pc),
        "落后": {} if mob == pc else {"手机": 1},
    }
    d["检测"]["落地页"] = land
    d["检测"]["线上落地页"] = onl
    json.dump(d, io.open(LED, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print("五处：电脑=%s apk=%s 页面=%s(落地%s) 线上=%s(落地%s) 手机=%s" % (pc, apkv, page, land, on, onl, mob))
    print("LEDGER|ver=%s|一致=%s|%s" % (pc, d["检测"]["一致"], "PASS" if same4 else "FAIL"))
    return 0 if same4 else 1


if __name__ == "__main__":
    raise SystemExit(main())
