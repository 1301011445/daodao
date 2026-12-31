# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-31 | P4/P6 版本号改为按版本账本 current 动态生成（不再写死 2.60），后续发版可回归
# 程序版本：v1.0 | 2026-12-31 | 落地页优化判据：首屏 CTA、更新记录折叠、hero 瘦身与懒加载、移动端排版、线上同步
"""落地页优化判据 v1.0（2026-12-31）

针对「道」下载/落地页本轮优化，七条可复跑：
  P1 三处源文件同 MD5：引导页_src\\index.html、道落地页\\道_落地页_v069.html、道落地页\\index.html
  P2 页面版本/直链/字节数与版本账本 current 一致（data-ver/data-exe/data-apk/按钮 data-bytes）
  P3 资源完整：所有 img src 在两处 assets 存在；hero.webp ≤80KB、hero.png 兜底 ≤300KB 且页面引用 webp
  P4 首屏结构：hero → 最新更新(2.60) → dl-block → changelog → 形象墙；折叠区含 2.59/2.58/2.57/2.56
  P5 响应式/无障碍/性能静态项：≤600px 单列 hero 规则、9 张首屏以下图片懒加载+宽高、按钮 aria-label、toast aria-live
  P6 线上两页（app_17jdxkgf27q、app_17hnj8acgs2）已同步新结构与 hero.webp（HTTP 200）
  P7 Playwright 真跑 390×844：无横向溢出、下载区在首屏内、hero 加载 480 宽、滚动后 11 图全载、无 console error、更新记录可展开

用法：E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\界面\\落地页优化判据.py
末行：PAGEOPT|checks=7|pass=x|fail=y|PASS/FAIL
"""
import hashlib
import io
import json
import os
import re
import sys
import urllib.request

ROOT = r"F:\Daodao"
GUIDE = os.path.join(ROOT, r"引导页_src\index.html")
LAND_DIR = r"C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页"
LAND = os.path.join(LAND_DIR, r"道_落地页_v069.html")
LAND_IDX = os.path.join(LAND_DIR, "index.html")
GUIDE_ASSETS = os.path.join(ROOT, r"引导页_src\assets")
LAND_ASSETS = os.path.join(LAND_DIR, "assets")
LEDGER = os.path.join(ROOT, r"自我状态\版本账本.json")
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

rows = []


def add(code, ok, detail):
    rows.append((code, ok, detail))


def read(p):
    return io.open(p, encoding="utf-8").read()


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


s = read(LAND)


def fetch(url, limit=400000):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    r = urllib.request.urlopen(req, timeout=20)
    return r.status, r.read(limit)


# P1 三源一致
if all(os.path.exists(p) for p in (GUIDE, LAND, LAND_IDX)):
    hs = [md5(p) for p in (GUIDE, LAND, LAND_IDX)]
    add("P1", len(set(hs)) == 1, "三源 MD5=%s" % ("一致 " + hs[0][:10] if len(set(hs)) == 1 else "不一致 " + str([h[:8] for h in hs])))
else:
    add("P1", False, "存在缺失源文件")

# P2 版本账本一致
CUR = ""
CUR_V = ""
try:
    led = json.load(io.open(LEDGER, encoding="utf-8"))
    cur = str(led.get("current", ""))
    CUR = cur
    CUR_V = "%d.%02d" % (int(cur) // 100, int(cur) % 100) if cur.isdigit() else ""
    hist = (led.get("历史") or [{}])[-1]
    links = hist.get("直链") or {}
    exe_link = links.get("exe") or ""
    apk_link = links.get("apk") or ""
    dv = re.search(r'data-ver="(\d+)"', s).group(1)
    be = re.search(r'data-src="src_exe"[^>]*data-bytes="(\d+)"', s)
    ba = re.search(r'data-src="src_apk"[^>]*data-bytes="(\d+)"', s)
    byte_ok = bool(be) and be.group(1) == str(hist.get("exe字节", "")) and bool(ba) and ba.group(1) == str(hist.get("apk字节", ""))
    ok2 = (dv == cur and f'data-exe="{exe_link}"' in s and f'data-apk="{apk_link}"' in s and byte_ok)
    add("P2", ok2, "data-ver=%s 账本=%s exe=%s apk=%s 字节=%s/%s" % (
        dv, cur, "同" if exe_link in s else "异", "同" if apk_link in s else "异",
        be.group(1) if be else "-", ba.group(1) if ba else "-"))
except Exception as e:
    add("P2", False, "账本/页面解析失败: %s" % e)

# P3 资源
try:
    srcs = re.findall(r'<img[^>]+src="([^"]+)"', s)
    miss = []
    for rel in sorted(set(srcs)):
        for base in (GUIDE_ASSETS, LAND_ASSETS):
            fp = os.path.join(base, rel.replace("assets/", "").replace("/", os.sep))
            if not os.path.exists(fp):
                miss.append(base + ":" + rel)
    hw_g = os.path.getsize(os.path.join(GUIDE_ASSETS, "hero.webp"))
    hw_l = os.path.getsize(os.path.join(LAND_ASSETS, "hero.webp"))
    hp_g = os.path.getsize(os.path.join(GUIDE_ASSETS, "hero.png"))
    hp_l = os.path.getsize(os.path.join(LAND_ASSETS, "hero.png"))
    ok3 = (not miss and 'src="assets/hero.webp"' in s and 'src="assets/hero.png"' not in s
           and hw_g <= 80000 and hw_l <= 80000 and hp_g <= 300000 and hp_l <= 300000)
    add("P3", ok3, "缺图=%s hero.webp=%d/%d B hero.png=%d/%d B 引用webp=%s" % (
        miss or "无", hw_g, hw_l, hp_g, hp_l, 'src="assets/hero.webp"' in s))
except Exception as e:
    add("P3", False, "资源检查失败: %s" % e)

# P4 首屏结构
try:
    i_hero = s.index('class="hero"')
    i_latest = s.index('class="meta-line latest"')
    i_dl = s.index('class="dl-block"')
    i_ch = s.index('class="changelog"')
    i_wall = s.index("十四个形象，都是手办那种质地")
    latest_seg = s[i_latest:i_dl]
    ch_seg = s[i_ch:i_wall]
    want_prev = []
    if CUR.isdigit():
        for d in range(1, 6):
            n = int(CUR) - d
            want_prev.append("%d.%02d" % (n // 100, n % 100))
    ok4 = (i_hero < i_latest < i_dl < i_ch < i_wall
           and CUR_V != "" and ('<span class="vbadge">%s</span>' % CUR_V) in latest_seg
           and all(('<span class="vbadge">%s</span>' % v) in ch_seg for v in want_prev))
    add("P4", ok4, "顺序 hero<latest<dl<changelog<wall=%s 最新=%s 折叠含前5版=%s" % (
        i_hero < i_latest < i_dl < i_ch < i_wall,
        CUR_V, all(v in ch_seg for v in want_prev)))
except Exception as e:
    add("P4", False, "结构定位失败: %s" % e)

# P5 静态无障碍/性能
try:
    imgs = re.findall(r"<img\b[^>]*>", s)
    all_alt = all(re.search(r'alt="[^"]*"', t) for t in imgs)
    all_wh = all('width=' in t and 'height=' in t for t in imgs)
    lazy = s.count('loading="lazy"')
    ok5 = (s.count('@media (max-width:600px)') >= 1
           and '.hero>div:first-child{display:contents;}' in s
           and lazy == 9 and all_alt and all_wh
           and 'aria-label="下载电脑版 道.exe"' in s and 'aria-label="下载手机版 道.apk"' in s
           and 'role="status" aria-live="polite"' in s)
    add("P5", ok5, "mobileRule=%s lazy=%d img=%d alt=%s wh=%s aria=%s live=%s" % (
        '.hero>div:first-child{display:contents;}' in s, lazy, len(imgs), all_alt, all_wh,
        'aria-label="下载电脑版' in s, 'aria-live="polite"' in s))
except Exception as e:
    add("P5", False, "静态检查失败: %s" % e)

# P6 线上两页
try:
    det = []
    ok6 = True
    for aid in ("app_17jdxkgf27q", "app_17hnj8acgs2"):
        base = "https://4mf81m04wehh3.doubao.link/app/" + aid
        st, raw = fetch(base)
        t = raw.decode("utf-8", "ignore")
        ok = (st == 200 and CUR != "" and ('data-ver="%s"' % CUR) in t and 'class="meta-line latest"' in t
              and '<span class="vbadge"' in t and (">%s</span>" % CUR_V) in t
              and 'class="changelog"' in t and 'assets/hero.webp' in t)
        ast, aw = fetch(base + "/assets/hero.webp", 100000)
        ok = ok and ast == 200 and aw[:4] == b"RIFF" and 20000 < len(aw) <= 80000
        det.append("%s=%s(webp %dB)" % (aid[-4:], "OK" if ok else "BAD", len(aw)))
        ok6 = ok6 and ok
    add("P6", ok6, " ".join(det))
except Exception as e:
    add("P6", False, "线上抓取失败: %s" % e)

# P7 Playwright 真跑
try:
    from playwright.sync_api import sync_playwright
    url = "file:///" + LAND.replace("\\", "/")
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=EDGE, headless=True)
        ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True)
        page = ctx.new_page()
        errs = []
        page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        page.goto(url, wait_until="load")
        page.wait_for_timeout(300)
        first = page.evaluate('''() => {
          const d = document.querySelector('.dl-block').getBoundingClientRect();
          const hi = document.querySelector('.hero-fig img');
          return {sw: document.documentElement.scrollWidth, iw: innerWidth, dlTop: Math.round(d.top),
                  dlY: Math.round(d.top + scrollY), heroW: hi.naturalWidth, heroH: hi.naturalHeight};
        }''')
        # 增量滚动触发懒加载
        sh = page.evaluate("document.documentElement.scrollHeight")
        y = 0
        while y < sh:
            page.evaluate("window.scrollTo(0,%d)" % y)
            page.wait_for_timeout(40)
            y += 600
            sh = page.evaluate("document.documentElement.scrollHeight")
        page.wait_for_timeout(300)
        imgs = page.evaluate("Array.from(document.images).map(i => i.complete && i.naturalWidth > 0)")
        page.evaluate("window.scrollTo(0,0)")
        page.locator(".changelog summary").click()
        page.wait_for_timeout(100)
        ch_open = page.evaluate("document.querySelector('.changelog').open")
        ch_h = page.evaluate("Math.round(document.querySelector('.changelog').getBoundingClientRect().height)")
        ok7 = (first["sw"] == first["iw"] and first["dlTop"] <= 844 and first["heroW"] == 480
               and all(imgs) and len(imgs) == 11 and not errs and ch_open and ch_h > 1000)
        add("P7", ok7, "390px sw=%d/%d dlTop=%d hero=%dx%d imgs=%d/%d errs=%d changelogOpen=%s h=%d" % (
            first["sw"], first["iw"], first["dlTop"], first["heroW"], first["heroH"],
            sum(1 for x in imgs if x), len(imgs), len(errs), ch_open, ch_h))
        ctx.close()
        b.close()
except Exception as e:
    add("P7", False, "Playwright 运行失败: %s" % e)

for code, ok, detail in rows:
    print(("PASS " if ok else "FAIL ") + code + " " + detail)
npass = sum(1 for _, ok, _ in rows if ok)
nfail = len(rows) - npass
print("PAGEOPT|checks=%d|pass=%d|fail=%d|%s" % (len(rows), npass, nfail, "PASS" if nfail == 0 else "FAIL"))
sys.exit(0 if nfail == 0 else 1)
