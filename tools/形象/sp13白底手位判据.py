# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | sp13 青衫少女白底/手位判据：查 14 张手机内嵌立绘脚底横贯白影、FACES[13] 构图留白、手机/桌面武器锚点是否落在右手掌心（补 sp12 判据只测 12 号的盲区）
r"""背景（2026-12-31 画面轮）：
  12-30 界面复核记的「白衫少年脚下大片白底 + 武器挂身侧偏约 20px」实测不在 sp12（12 号已干净、锚点 3px 内），
  真身在 sp13 青衫少女：① dao.html 的 FACES[13] 还是旧图，脚下横着一大片白色地面阴影（最宽一行 90+px 亮白）；
  ② WPN_AX/WPN_AY[13] 仍是旧手位 0.7536/0.5349，离新母版右手掌心约 16~20px。

七项口径（全部基于当前文件实算，不读历史记录）：
  S1 14 张内嵌立绘脚底带（最下 15%）单行亮白像素最大值 <= 50px（老 sp13=92，白裙 5 号=37）
  S2 FACES[13] 为 280x420 且四周留白：左/右>=15、上>=20、下>=10，鞋底 y 在 385~410
  S3 手机 WPN_AX/AY[13] 落在右手掌心肤色质心 <= 3px
  S4 桌面 pet.cs WPN_AX/AY[13] 落在 face_13 右手掌心肤色质心 <= 3px
  S5 随身版 与 src\_apk\assets\dao.html 字节一致
  S6 APK 内 dao.html 与源码一致，且 HTML_VER == APP_VER == manifest versionCode == APK aapt versionCode
  S7 FACES[13] 透明底达标（全透明像素 >= 50%），且不含底部宽白条
用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\sp13白底手位判据.py
尾行：SP13WHITE|s1..s7|PASS/FAIL
"""
import io, os, re, hashlib, base64, zipfile, shutil, subprocess, tempfile
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
DAO = os.path.join(ROOT, r"src\_apk\assets\dao.html")
PORT = os.path.join(ROOT, r"道-随身版.html")
PET = os.path.join(ROOT, r"src\桌面分身\pet.cs")
MAN = os.path.join(ROOT, r"src\_apk\AndroidManifest.xml")
APK = os.path.join(ROOT, r"道.apk")
BUN_FACE13 = os.path.join(ROOT, r"src\桌面分身\_bundle\face_13.png")
AAPT = r"E:\AndroidTools\sdk\build-tools\34.0.0\aapt.exe"


def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def decode_all_faces(t):
    i = t.find("var FACES = [")
    assert i >= 0, "no FACES"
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
            if depth == 0: break
        k += 1
    items = re.findall(r'"(data:image/[^"]+)"', t[j:k + 1])
    assert len(items) == 14, len(items)
    return [Image.open(io.BytesIO(base64.b64decode(it.split("base64,", 1)[1]))).convert("RGBA") for it in items]


def white_mask(im):
    a = np.asarray(im).astype(int)
    rgb = a[:, :, :3]; al = a[:, :, 3]
    return (al > 180) & (rgb.min(axis=2) > 225)


def bottom_white_stats(im):
    a = np.asarray(im); h, w = a.shape[:2]
    m = white_mask(im)[int(h * 0.85):, :]
    return int(m.sum()), int(m.sum(axis=1).max()), int((m.sum(axis=1) > 50).sum())


def num_arr(t, name):
    m = re.search(r"var " + name + r" = \[([^\]]+)\];", t)
    assert m, name
    return [float(x) for x in m.group(1).split(",")]


def hand_centroid(im):
    a = np.asarray(im).astype(int); h, w = a.shape[:2]
    r, g, b, al = a[:, :, 0], a[:, :, 1], a[:, :, 2], a[:, :, 3]
    skin = (al > 200) & (r > 150) & (r > g + 15) & (g > b - 10) & (b < r - 25)
    m = skin.copy()
    m[:, :int(w * 0.55)] = False
    m[:int(h * 0.38), :] = False
    m[int(h * 0.62):, :] = False
    ys, xs = np.where(m)
    assert len(xs) >= 50, "hand skin not found"
    return xs.mean(), ys.mean()


def main():
    t = read(DAO)
    res = []

    def ok(name, cond, detail):
        res.append((name, bool(cond), detail))
        print(("PASS " if cond else "FAIL ") + name + "  " + detail)

    faces = decode_all_faces(t)
    stats = [bottom_white_stats(im) for im in faces]
    worst = max(range(14), key=lambda i: stats[i][1])
    ok("S1 脚底无横贯白影", stats[worst][1] <= 50,
       "14张最宽单行亮白=%dpx @FACES[%d]（阈值<=50；老sp13=92，5号白裙=37）" % (stats[worst][1], worst))

    im13 = faces[13]
    w, h = im13.size
    a = np.asarray(im13); ys, xs = np.where(a[:, :, 3] > 16)
    left, top, right, bot = int(xs.min()), int(ys.min()), w - 1 - int(xs.max()), h - 1 - int(ys.max())
    lo, bo = int(xs.min()), int(xs.max())
    shoe_y = h - 1 - bot
    ok("S2 FACES[13] 构图留白", (w, h) == (280, 420) and left >= 15 and right >= 15 and top >= 20 and bot >= 10 and 385 <= shoe_y <= 410,
       "size=%dx%d 留白 左%d 右%d 上%d 下%d 鞋底y=%d" % (w, h, left, right, top, bot, shoe_y))

    try:
        hx, hy = hand_centroid(im13)
        ax, ay = num_arr(t, "WPN_AX")[13], num_arr(t, "WPN_AY")[13]
        px, py = ax * w, ay * h
        d3 = max(abs(px - hx), abs(py - hy))
        ok("S3 手机手位锚点", d3 <= 3, "锚点(%.1f,%.1f) 掌心(%.1f,%.1f) 偏差最大%.1fpx" % (px, py, hx, hy, d3))
    except Exception as e:
        ok("S3 手机手位锚点", False, "异常:%s" % e)

    try:
        bun = Image.open(BUN_FACE13).convert("RGBA")
        bw, bh = bun.size
        bhx, bhy = hand_centroid(bun)
        pet = read(PET)
        pos = pet.find("static readonly float[] WPN_AX")
        m1 = re.search(r"WPN_AX\s*=\s*\{([^}]+)\}", pet[pos:])
        m2 = re.search(r"WPN_AY\s*=\s*\{([^}]+)\}", pet[pos:])
        pax = [float(x.strip().rstrip("f")) for x in m1.group(1).split(",")]
        pay = [float(x.strip().rstrip("f")) for x in m2.group(1).split(",")]
        dpx, dpy = pax[13] * bw, pay[13] * bh
        d4 = max(abs(dpx - bhx), abs(dpy - bhy))
        ok("S4 桌面手位锚点", d4 <= 3, "锚点(%.1f,%.1f) 掌心(%.1f,%.1f) 偏差最大%.1fpx" % (dpx, dpy, bhx, bhy, d4))
    except Exception as e:
        ok("S4 桌面手位锚点", False, "异常:%s" % e)

    h1 = hashlib.md5(open(DAO, "rb").read()).hexdigest()
    h2 = hashlib.md5(open(PORT, "rb").read()).hexdigest()
    ok("S5 随身版同步", h1 == h2, "dao=%s 随身=%s" % (h1[:10], h2[:10]))

    try:
        html_ver = re.search(r"var HTML_VER='(\d+)'", t).group(1)
        app_ver = re.search(r"APP_VER = (\d+);", read(PET)).group(1)
        man_txt = read(MAN)
        man_code = re.search(r'android:versionCode="(\d+)"', man_txt).group(1)
        z = zipfile.ZipFile(APK)
        apk_html = z.read("assets/dao.html")
        same = hashlib.md5(apk_html).hexdigest() == h1
        vc = None
        if os.path.exists(AAPT):
            tmp = os.path.join(tempfile.gettempdir(), "sp13chk_%d.apk" % os.getpid())
            shutil.copy2(APK, tmp)
            try:
                out = subprocess.run([AAPT, "dump", "badging", tmp], capture_output=True, timeout=60)
                mt = re.search(r"versionCode='(\d+)'", out.stdout.decode("utf-8", "replace"))
                vc = mt.group(1) if mt else None
            finally:
                try: os.remove(tmp)
                except Exception: pass
        vs = {html_ver, app_ver, man_code, vc}
        ok("S6 APK同步与版本", same and len(vs) == 1,
           "apk_html_same=%s html=%s app=%s manifest=%s apk_manifest=%s" % (same, html_ver, app_ver, man_code, vc))
    except Exception as e:
        ok("S6 APK同步与版本", False, "异常:%s" % e)

    trans_ratio = float((a[:, :, 3] < 16).mean())
    bw_total, bw_max, bw_wide = stats[13]
    ok("S7 FACES[13] 透明底", trans_ratio >= 0.50 and bw_wide == 0 and bw_max <= 50,
       "transparent=%.1f%% 脚底白=%d 最宽行=%dpx 宽白行=%d" % (trans_ratio * 100, bw_total, bw_max, bw_wide))

    npass = sum(1 for _, c, _ in res if c)
    verdict = "PASS" if npass == len(res) else "FAIL"
    print("SP13WHITE|%d/%d|%s" % (npass, len(res), verdict))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
