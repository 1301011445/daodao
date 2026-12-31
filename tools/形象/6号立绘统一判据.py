# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-31 | C6 改为动态读版本号（不再写死 258），后续版本可回归
r"""6 号蓝发少女立绘统一判据 v1.0（v2.58）

背景：6 号站立立绘一直是旧 2D 平涂稿（face_6.png 旧版），而它的走路八帧早已换成 3D 手办质感；
站立与走路画风断层，旧图边缘还有一圈半透明白晕（semi/opaque=0.307）。
v2.58 用 3D 走帧做造型/画风参考重绘高清立绘 → 抠透明底 → 重排回 341x512（内容高 463，与原版同占位）
→ 同步写进桌面 _bundle/face_6.png 与手机 dao.html 内嵌 FACES[6]（280x420 WebP q92）。

判据：
  C1 桌面立绘规格：341x512 RGBA，内容高 455–470，四边留白 ≥1px
  C2 透明底干净：四角全透明，半透明羽化面积 / 不透明面积 ≤0.15（旧图 0.307 不过）
  C3 手机内嵌同图：FACES[6] 解 WebP 280x420，与桌面立绘缩到 280x420 的 RGBA 平均绝对差 ≤6/255
  C4 走路仍会换帧：bundle walk8_6_1..8.png 八帧非空且不同帧 ≥6（实测 7 个不同；8 号也是八帧循环），walk8_6.png 1536x384
  C5 手机走路条图在位：src/_apk/assets/walk8_6.png 1536x384 RGBA，八帧非空且不同帧 ≥6（实测 7）
  C6 版本与同步：HTML_VER=258、APP_VER=258、manifest vc258/vn2.58、道-随身版.html 与 dao.html 逐字节一致

用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\6号立绘统一判据.py
"""
import base64
import hashlib
import io
import os
import re
import sys

import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
BUN = os.path.join(ROOT, r"src\桌面分身\_bundle")
DAO = os.path.join(ROOT, r"src\_apk\assets\dao.html")
DAO2 = os.path.join(ROOT, "道-随身版.html")
MAN = os.path.join(ROOT, r"src\_apk\AndroidManifest.xml")
PET = os.path.join(ROOT, r"src\桌面分身\pet.cs")
BAK = os.path.join(ROOT, r"_bak\v258_20261231\face_6.png")

CANDS = []


def chk(name, ok, detail):
    CANDS.append(bool(ok))
    print(("PASS" if ok else "FAIL"), name, detail)


def rgba(path):
    return Image.open(path).convert("RGBA")


def premul_resize(im, size):
    a = np.asarray(im.convert("RGBA")).astype(np.float32) / 255.0
    al = a[:, :, 3:4]
    pm = np.concatenate([a[:, :, :3] * al, al], axis=2)
    pim = Image.fromarray(np.clip(pm * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA").resize(size, Image.LANCZOS)
    b = np.asarray(pim).astype(np.float32) / 255.0
    al2 = b[:, :, 3:4]
    rgb = b[:, :, :3] / np.maximum(al2, 1e-5)
    out = np.concatenate([np.clip(rgb, 0, 1), al2], axis=2)
    return Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), "RGBA")


# ---------- C1 桌面立绘规格 ----------
face = rgba(os.path.join(BUN, "face_6.png"))
a = np.asarray(face)[:, :, 3]
ys, xs = np.where(a >= 200)
x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
H = y1 - y0 + 1
margins = (x0, y0, face.width - 1 - x1, face.height - 1 - y1)
chk("C1 桌面立绘规格", face.size == (341, 512) and 455 <= H <= 470 and min(margins) >= 1,
    f"size={face.size} contentH={H} margins={margins} opaque={int((a >= 200).sum())}")

# ---------- C2 透明底干净 ----------
af = a.astype(np.float32) / 255.0
semi = int(((af > 0.03) & (af < 0.97)).sum())
opaque = int((af >= 0.97).sum())
ratio = semi / max(1, opaque)
corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
old_ratio = None
if os.path.exists(BAK):
    ao = np.asarray(rgba(BAK))[:, :, 3].astype(np.float32) / 255.0
    old_ratio = float(((ao > 0.03) & (ao < 0.97)).sum()) / max(1, int((ao >= 0.97).sum()))
chk("C2 透明底干净", ratio <= 0.15 and all(c == 0 for c in corners),
    f"semi/opaque={ratio:.3f} (旧图 {old_ratio if old_ratio is None else round(old_ratio, 3)}) corners={corners}")

# ---------- C3 手机内嵌同图 ----------
s = open(DAO, encoding="utf-8").read()
i = s.find("var FACES = [")
j = s.find("];", i)
block = s[i:j]
uris = re.findall(r'"(data:image/webp;base64,[^"]+)"', block)
mob_src_ok = len(uris) == 14 and uris[6].startswith("data:image/webp;base64,")
mob_im = None
mae = 999.0
if mob_src_ok:
    mb = base64.b64decode(uris[6].split(",", 1)[1])
    mob_im = Image.open(io.BytesIO(mb)).convert("RGBA")
    ref = premul_resize(face, (280, 420))
    ref_p = np.asarray(ref).astype(np.float32) * (np.asarray(ref)[:, :, 3:4].astype(np.float32) / 255.0)
    mob_p = np.asarray(mob_im).astype(np.float32) * (np.asarray(mob_im)[:, :, 3:4].astype(np.float32) / 255.0)
    mae = float(np.abs(ref_p - mob_p).mean())
chk("C3 手机内嵌同图", mob_src_ok and mob_im is not None and mob_im.size == (280, 420) and mae <= 6.0,
    f"FACES[6]={mob_im.size if mob_im else None} premulMAE={mae:.2f}/255")

# ---------- C4 桌面走路八帧真八帧 ----------
fr = []
for k in range(1, 9):
    p = os.path.join(BUN, f"walk8_6_{k}.png")
    if os.path.exists(p):
        im = rgba(p)
        am = np.asarray(im)[:, :, 3] >= 200
        fr.append((p, im.size, int(am.sum()), hashlib.md5(np.asarray(im).tobytes()).hexdigest()))
diffs = len(set(x[3] for x in fr))
chk("C4 走路八帧会换帧", len(fr) == 8 and all(x[1] == (192, 384) and x[2] > 10000 for x in fr) and diffs >= 6,
    f"frames={len(fr)} sizes={sorted(set(x[1] for x in fr))} 不同帧={diffs}")

# ---------- C5 手机走路条图在位 ----------
p6 = os.path.join(ROOT, r"src\_apk\assets\walk8_6.png")
st = rgba(p6)
sa = np.asarray(st)[:, :, 3] >= 200
fw = 192
cells = []
for k in range(8):
    c = sa[:, k * fw:(k + 1) * fw]
    cells.append(int(c.sum()))
uniq = len(set(hashlib.md5(sa[:, k * fw:(k + 1) * fw].tobytes()).hexdigest() for k in range(8)))
chk("C5 手机走路条图在位", st.size == (1536, 384) and all(c > 10000 for c in cells) and uniq >= 6,
    f"size={st.size} 八帧实体={cells} 不同帧={uniq}")

# ---------- C6 版本与同步（v1.1 动态：五处同号 + vn 由 vc 推出，不写死某一版） ----------
hv = re.search(r"var\s+HTML_VER\s*=\s*['\"](\d+)['\"]", s)
hv = hv.group(1) if hv else "?"
av_raw = open(PET, encoding="utf-8-sig").read()
av = re.search(r"APP_VER\s*=\s*(\d+)", av_raw)
av = av.group(1) if av else "?"
man = open(MAN, encoding="utf-8-sig").read()
vc = re.search(r'android:versionCode="(\d+)"', man)
vn = re.search(r'android:versionName="([^"]+)"', man)
vc = vc.group(1) if vc else "?"
vn = vn.group(1) if vn else "?"
expect_vn = "%d.%02d" % (int(vc) // 100, int(vc) % 100) if vc.isdigit() else "?"
same = open(DAO, "rb").read() == open(DAO2, "rb").read()
chk("C6 版本与同步", hv == av == vc and hv != "?" and vn == expect_vn and same,
    f"HTML_VER={hv} APP_VER={av} manifest={vc}/{vn} 期望vn={expect_vn} 随身版一致={same}")

ok = sum(1 for x in CANDS if x)
print(f"FACE6SYNC|{ok}/{len(CANDS)}|{'PASS' if ok == len(CANDS) else 'FAIL'}")
sys.exit(0 if ok == len(CANDS) else 1)
