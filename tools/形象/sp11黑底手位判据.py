# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | sp11 黑底/动作画风断层与 4/6/7/11 手位判据：防 11 号机械少年再显示黑底 Q 版机器人、防恐龙/蓝发少女被错挂旧动作图，并校验手机/桌面武器锚点贴住右手
r"""背景（2026-12-31 v2.56 画面轮）：
  v255 排查发现：① 11 号机械少年的手机动作图 POSES_11[0] 左下整块纯黑不透明，实际渲染成黑色大方块，
  且 Q 版无五官机器人画风与 FACES[11] 成人比例机甲断层；② 旧 POSE_SETS 把 POSES（蓝发少女平面大眼动作图）
  错挂给 4 号恐龙少女，且按日期把 POSES 顶成 POSES_7/POSES_11（2/3 的日子 4 号会变成别人）；
  ③ 4/6/7/11 号武器锚点离真实右手掌心 10~35px。
  修法：POSE_SETS 只保留 7 号黑发少年的 POSES_7；删掉日期覆盖；4/6/11 统一走 3D 立绘本体；
  手机与桌面分别按各自立绘实测右掌重标 4/6/7/11 的 WPN 锚点。

六项口径（全部基于当前文件实算）：
  S1 POSE_SETS 只剩 7 号，且 11 号不会再走黑底 Q 版动作图
  S2 已删掉按日期覆盖 POSES 的旧逻辑（无 TODAY_SP / POSES = POSES_7 / POSES_11）
  S3 FACES[11] 四角透明且全透明像素 >= 40%（无整块黑底）
  S4 手机 WPN 锚点 4/6/7/11 与各立绘实测右掌坐标偏差 <= 3px
  S5 桌面 pet.cs WPN 锚点 4/6/7/11 与各 face_i.png 实测右掌坐标偏差 <= 3px
  S6 随身版与 APK 内 dao.html 同源，HTML_VER/APP_VER/manifest/APK 版本同号
用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\sp11黑底手位判据.py
尾行：SP11POSE|s1..s6|PASS/FAIL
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
BUNDLE = os.path.join(ROOT, r"src\桌面分身\_bundle")
AAPT = r"E:\AndroidTools\sdk\build-tools\34.0.0\aapt.exe"

# 实测右手掌心像素坐标（手机 280x420 立绘坐标系 / 桌面 face_i.png 原图坐标系）
MOBILE_PALM = {4: (108.0, 214.0), 6: (174.0, 217.0), 7: (178.0, 223.0), 11: (193.0, 225.0)}
DESKTOP_PALM = {4: (127.0, 235.0), 6: (212.0, 265.0), 7: (125.0, 280.0), 11: (157.0, 266.0)}


def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def decode_faces(t):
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


def num_arr(t, name):
    m = re.search(r"var " + name + r" = \[([^\]]+)\];", t)
    assert m, name
    return [float(x) for x in m.group(1).split(",")]


def pet_arrs(pet):
    pos = pet.find("static readonly float[] WPN_AX")
    m1 = re.search(r"WPN_AX\s*=\s*\{([^}]+)\}", pet[pos:])
    m2 = re.search(r"WPN_AY\s*=\s*\{([^}]+)\}", pet[pos:])
    ax = [float(x.strip().rstrip("f")) for x in m1.group(1).split(",")]
    ay = [float(x.strip().rstrip("f")) for x in m2.group(1).split(",")]
    return ax, ay


def main():
    t = read(DAO)
    pet = read(PET)
    res = []

    def ok(name, cond, detail):
        res.append((name, bool(cond), detail))
        print(("PASS " if cond else "FAIL ") + name + "  " + detail)

    m = re.search(r"var POSE_SETS = \{([^}]+)\};", t)
    ps = m.group(1).strip() if m else ""
    ok("S1 POSE_SETS 只剩 7 号", ps == "7: POSES_7", "POSE_SETS={%s}（4/6/11 号改走 3D 立绘本体）" % ps)

    bad = [x for x in ("var TODAY_SP", "POSES = POSES_7", "POSES = POSES_11") if x in t]
    ok("S2 无日期覆盖 POSES", not bad, "残留=%s" % (bad or "无"))

    faces = decode_faces(t)
    im11 = faces[11]
    a = np.asarray(im11)
    corners = [tuple(a[y, x]) for y, x in ((0, 0), (0, -1), (-1, 0), (-1, -1))]
    trans = float((a[:, :, 3] < 16).mean())
    transparent_corners = all(int(c[3]) == 0 for c in corners)
    ok("S3 FACES[11] 无黑底", transparent_corners and trans >= 0.40,
       "四角透明=%s 全透明=%.1f%% size=%dx%d" % (transparent_corners, trans * 100, im11.width, im11.height))

    try:
        m_ax, m_ay = num_arr(t, "WPN_AX"), num_arr(t, "WPN_AY")
        worst = 0.0; detail = []
        for sp, (hx, hy) in MOBILE_PALM.items():
            w, h = faces[sp].size
            px, py = m_ax[sp] * w, m_ay[sp] * h
            d = max(abs(px - hx), abs(py - hy))
            worst = max(worst, d)
            detail.append("sp%d %.1fpx" % (sp, d))
        ok("S4 手机手位 4/6/7/11", worst <= 3.0, "最大偏差 %.1fpx（%s）" % (worst, ", ".join(detail)))
    except Exception as e:
        ok("S4 手机手位 4/6/7/11", False, "异常:%s" % e)

    try:
        dax, day = pet_arrs(pet)
        worst = 0.0; detail = []
        for sp, (hx, hy) in DESKTOP_PALM.items():
            im = Image.open(os.path.join(BUNDLE, "face_%d.png" % sp))
            w, h = im.size
            px, py = dax[sp] * w, day[sp] * h
            d = max(abs(px - hx), abs(py - hy))
            worst = max(worst, d)
            detail.append("sp%d %.1fpx" % (sp, d))
        ok("S5 桌面手位 4/6/7/11", worst <= 3.0, "最大偏差 %.1fpx（%s）" % (worst, ", ".join(detail)))
    except Exception as e:
        ok("S5 桌面手位 4/6/7/11", False, "异常:%s" % e)

    h1 = hashlib.md5(open(DAO, "rb").read()).hexdigest()
    h2 = hashlib.md5(open(PORT, "rb").read()).hexdigest()
    try:
        html_ver = re.search(r"var HTML_VER='(\d+)'", t).group(1)
        app_ver = re.search(r"APP_VER = (\d+);", pet).group(1)
        man_code = re.search(r'android:versionCode="(\d+)"', read(MAN)).group(1)
        z = zipfile.ZipFile(APK)
        same_apk = hashlib.md5(z.read("assets/dao.html")).hexdigest() == h1
        vc = None
        if os.path.exists(AAPT):
            tmp = os.path.join(tempfile.gettempdir(), "sp11chk_%d.apk" % os.getpid())
            shutil.copy2(APK, tmp)
            try:
                out = subprocess.run([AAPT, "dump", "badging", tmp], capture_output=True, timeout=60)
                mt = re.search(r"versionCode='(\d+)'", out.stdout.decode("utf-8", "replace"))
                vc = mt.group(1) if mt else None
            finally:
                try: os.remove(tmp)
                except Exception: pass
        vs = {html_ver, app_ver, man_code, vc}
        ok("S6 随身版/APK 同步与版本", h1 == h2 and same_apk and len(vs) == 1,
           "dao=%s 随身=%s apk_html_same=%s ver=%s/%s/%s/%s" % (h1[:10], h2[:10], same_apk, html_ver, app_ver, man_code, vc))
    except Exception as e:
        ok("S6 随身版/APK 同步与版本", False, "异常:%s" % e)

    npass = sum(1 for _, c, _ in res if c)
    verdict = "PASS" if npass == len(res) else "FAIL"
    print("SP11POSE|%d/%d|%s" % (npass, len(res), verdict))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
