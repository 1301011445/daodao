# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-31 | sp12 白衫少年白底/手位判据：查手机内嵌立绘脚底白块、腿间白条、两端武器锚点是否落在右手掌心（v1.1 手掌窗口改窄：手机 y215–245、桌面 y236–278，不再把前臂算进掌心）
r"""背景（2026-12-30）：
  手机随身版 v253 里 sp12 白衫少年 ① 脚底有一大片白底残留（腿间还有一条白缝）、肩头有白角；
  ② 长剑挂在身侧没贴手。根因：dao.html 的 FACES[12] 用的是 11-22 旧 bundle face_12 缩图（v71 只换了
  bundle/apk 素材，没换内嵌 webp）；WPN_AX/WPN_AY[12] 还是 0.6893/0.5509（与立绘手位偏 ~17px 图内）。

七项口径（全部基于当前文件实算，不读历史记录）：
  S1 手机 FACES[12] 脚底带（最下 15%）亮白中性像素 = 0           —— 查脚底白块
  S2 手机 FACES[12] 腿间竖条（x 0.46~0.56W, y 0.55~0.92H）亮白 = 0 —— 查腿间白缝
  S3 手机立绘对齐：头顶 y / 鞋底 y / 躯干中心 x 与 v253 基线偏差 <= 3px —— 换图不跑位
  S4 手机 WPN_AX/AY[12] 落在右手掌心（肤色质心，窗口 y215–245 @420 高）<= 3 px
  S5 桌面 bundle face_12 的 pet.cs WPN_AX/AY[12] 落在右手掌心（窗口 y236–278 @481 高）<= 3 px
  S6 随身版 与 src\_apk\assets\dao.html 字节一致
  S7 APK 内 dao.html 与源码一致，且 HTML_VER == APK versionCode == pet.cs APP_VER（防“只换页面不重打包”）
用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\sp12白底手位判据.py
尾行：SP12WHITE|s1..s7|PASS/FAIL
"""
import io, os, re, json, hashlib, base64, zipfile, shutil, subprocess, tempfile
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
DAO = os.path.join(ROOT, r"src\_apk\assets\dao.html")
PORT = os.path.join(ROOT, r"道-随身版.html")
PET = os.path.join(ROOT, r"src\桌面分身\pet.cs")
MAN = os.path.join(ROOT, r"src\_apk\AndroidManifest.xml")
APK = os.path.join(ROOT, r"道.apk")
BUN_FACE12 = os.path.join(ROOT, r"src\桌面分身\_bundle\face_12.png")
AAPT = r"E:\AndroidTools\sdk\build-tools\34.0.0\aapt.exe"


def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def arr_span(t, name):
    i = t.find("var " + name + " = [")
    if i < 0:
        i = t.find(name + " = [")
    j = t.find("[", i)
    depth = 0; k = j; instr = False; q = ""
    while k < len(t):
        c = t[k]
        if instr:
            if c == q: instr = False
            k += 1; continue
        if c in "\"'": instr = True; q = c
        elif c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0: return j, k + 1
        k += 1
    raise RuntimeError("no array " + name)


def decode_face12(t):
    a, b = arr_span(t, "FACES")
    items = re.findall(r'"(data:image/[^"]+)"', t[a:b])
    assert len(items) == 14, len(items)
    b64 = items[12].split("base64,", 1)[1]
    return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGBA")


def num_arr(t, name):
    m = re.search(r"var " + name + r" = \[([^\]]+)\];", t)
    assert m, name
    return [float(x) for x in m.group(1).split(",")]


def white_mask(im):
    a = np.asarray(im).astype(int)
    rgb = a[:, :, :3]; al = a[:, :, 3]
    mn = rgb.min(axis=2); mx = rgb.max(axis=2)
    return (al > 20) & (mn >= 228) & ((mx - mn) <= 16)


def hand_centroid(im, y0, y1, x0f, ref_h=420.0):
    """右手掌心肤色质心。y0/y1 为「ref_h 高参考画布」上的像素行（手机 ref_h=420，桌面 bundle ref_h=481）。
    v1.1：窗口只取手掌本身（手机 y215–245、桌面 y236–278），不再把前臂/手腕下段算进质心。"""
    a = np.asarray(im).astype(int)
    h, w = a.shape[:2]
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    skin = (al > 200) & (r > 150) & (r > g + 15) & (g > b - 10) & (b < r - 25)
    py0, py1 = int(round(h * y0 / ref_h)), int(round(h * y1 / ref_h))
    x0 = int(w * x0f)
    m = skin[py0:py1, x0:]
    ys, xs = np.where(m)
    assert len(xs) > 50, "hand skin not found"
    return xs.mean() + x0, ys.mean() + py0


def main():
    t = read(DAO)
    res = []

    def ok(name, cond, detail):
        res.append((name, bool(cond), detail))
        print(("PASS " if cond else "FAIL ") + name + "  " + detail)

    im12 = decode_face12(t)
    w, h = im12.size
    wm = white_mask(im12)
    # S1 脚底带（最下 15%）
    s1 = int(wm[int(h * 0.85):, :].sum())
    ok("S1 脚底白块", s1 == 0, "bottom15%%_white=%d (老图曾 900+)" % s1)
    # S2 腿间竖条
    s2 = int(wm[int(h * 0.55):int(h * 0.92), int(w * 0.46):int(w * 0.56)].sum())
    ok("S2 腿间白缝", s2 == 0, "leg_gap_white=%d (老图曾 300+)" % s2)
    # S3 对齐基线：头顶 24 / 鞋底 404 / 躯干中心 141（v253 旧帧实测）
    a = np.asarray(im12).astype(int)
    al = a[:, :, 3] > 20
    top = int(np.where(al)[0].min())
    dark = (a[:, :, 3] > 128) & (a[:, :, :3].max(axis=2) < 90)
    shoe_bot = int(np.where(dark)[0].max())
    cs = []
    for y in range(100, 300, 4):
        xx = np.where(al[y])[0]
        if len(xx): cs.append((xx.min() + xx.max()) / 2.0)
    cx = float(np.mean(cs))
    d3 = max(abs(top - 24), abs(shoe_bot - 404), abs(cx - 141.0))
    ok("S3 立绘对齐", d3 <= 3, "top=%d(24) shoe_bot=%d(404) cx=%.1f(141) maxd=%.1f" % (top, shoe_bot, cx, d3))
    # S4 手机锚点
    hx, hy = hand_centroid(im12, 215, 245, 0.55, 420.0)
    ax, ay = num_arr(t, "WPN_AX"), num_arr(t, "WPN_AY")
    px, py = ax[12] * w, ay[12] * h
    d4 = max(abs(px - hx), abs(py - hy))
    ok("S4 手机手位锚点", d4 <= 3, "锚点像素(%.1f,%.1f) 掌心(%.1f,%.1f) 偏差最大 %.1fpx" % (px, py, hx, hy, d4))
    # S5 桌面锚点
    bun = Image.open(BUN_FACE12).convert("RGBA")
    bw, bh = bun.size
    bhx, bhy = hand_centroid(bun, 236, 278, 0.55, 481.0)
    pet = read(PET)
    pos = pet.find("static readonly float[] WPN_AX")
    m1 = re.search(r"WPN_AX\s*=\s*\{([^}]+)\}", pet[pos:])
    m2 = re.search(r"WPN_AY\s*=\s*\{([^}]+)\}", pet[pos:])
    pax = [float(x.strip().rstrip("f")) for x in m1.group(1).split(",")]
    pay = [float(x.strip().rstrip("f")) for x in m2.group(1).split(",")]
    dpx, dpy = pax[12] * bw, pay[12] * bh
    d5 = max(abs(dpx - bhx), abs(dpy - bhy))
    ok("S5 桌面手位锚点", d5 <= 3, "锚点像素(%.1f,%.1f) 掌心(%.1f,%.1f) 偏差最大 %.1fpx" % (dpx, dpy, bhx, bhy, d5))
    # S6 随身版一致
    h1 = hashlib.md5(open(DAO, "rb").read()).hexdigest()
    h2 = hashlib.md5(open(PORT, "rb").read()).hexdigest()
    ok("S6 随身版同步", h1 == h2, "dao=%s 随身=%s" % (h1[:10], h2[:10]))
    # S7 APK 同步与版本一致
    try:
        html_ver = re.search(r"var HTML_VER='(\d+)'", t).group(1)
        app_ver = re.search(r"APP_VER = (\d+);", pet).group(1)
        man_txt = read(MAN)
        man_code = re.search(r'android:versionCode="(\d+)"', man_txt).group(1)
        z = zipfile.ZipFile(APK)
        apk_html = z.read("assets/dao.html")
        same = hashlib.md5(apk_html).hexdigest() == h1
        vc = None
        if os.path.exists(AAPT):
            tmp = os.path.join(tempfile.gettempdir(), "sp12chk_%d.apk" % os.getpid())
            shutil.copy2(APK, tmp)
            try:
                out = subprocess.run([AAPT, "dump", "badging", tmp], capture_output=True, timeout=60)
                mt = re.search(r"versionCode='(\d+)'", out.stdout.decode("utf-8", "replace"))
                vc = mt.group(1) if mt else None
            finally:
                try: os.remove(tmp)
                except Exception: pass
        vs = {html_ver, app_ver, man_code, vc}
        ok("S7 APK同步与版本", same and len(vs) == 1,
           "apk_html_same=%s html=%s app=%s manifest=%s apk_manifest=%s" % (same, html_ver, app_ver, man_code, vc))
    except Exception as e:
        ok("S7 APK同步与版本", False, "异常:%s" % e)

    npass = sum(1 for _, c, _ in res if c)
    verdict = "PASS" if npass == len(res) else "FAIL"
    print("SP12WHITE|%d/%d|%s" % (npass, len(res), verdict))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
