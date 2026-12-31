# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | v2.61 七号黑发少年立绘升级为 3D 手办质感（桌面/手机同步 + 手位重标）
r"""7 号黑发少年立绘统一判据 v1.0（v2.61）

背景：7 号（黑发少年：黑碎发 + 白短袖衬衫 + 浅灰长裤 + 黑鞋）旧站立立绘只有 154x529、锯齿白晕重
（semi/opaque=0.271），与它早已是 3D 手办质感的走路八帧画风断层。v2.61 用 image_edit 参考旧立绘/
12 号成图/7 号走帧重绘 1672x2508 全身像，MediaKit 人像抠透明底，预乘 alpha 缩放重排：
  桌面 face_7.png 154x529（内容 142x511，居中 x=6,y=9，沿用旧画布不触发排布改动）
  手机 dao.html FACES[7] 280x420 WebP q95（内容 116x419，居中 x=82,y=0，沿用旧占位）
右手握剑手位按新掌心重标：桌面 0.7994/0.5316、手机 0.6358/0.5314（旧 0.8052/0.5255、0.6357/0.5310）。

判据：
  F1 桌面立绘规格：154x529 RGBA，内容高 505–515、宽 136–146，四边留白 ≥1px
  F2 透明底干净：四角全透明，semi/opaque ≤0.12（旧图 0.271 不过），且与旧图哈希不同
  F3 手机内嵌同图：FACES[7] 解 WebP 280x420，内容高 410–420、宽 110–122，semi/opaque ≤0.12，
     且裁去留白后与桌面立绘内容缩到 64x160 的预乘 RGBA 平均绝对差 ≤10/255（证同源换图）
  F4 手位锚点：pet.cs WPN_AX/AY[7]=0.7994/0.5316、dao.html=0.6358/0.5314，且锚点落在对应立绘
     alpha>=128 的实心掌区（3px 内有实心像素）
  F5 桌面走路八帧不回归：_bundle/walk8_7_1..8.png 192x384 八帧非空且不同帧 ≥6
  F6 手机走路条图不回归：src/_apk/assets/walk8_7.png 1536x384，八格非空且不同帧 ≥6
  F7 版本与同步（动态，不写死版本号）：HTML_VER=APP_VER=manifest versionCode，versionName 与
     versionCode 同号（261→2.61），道-随身版.html 与 dao.html 逐字节一致

用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\7号立绘统一判据.py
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
BAK = os.path.join(ROOT, r"_bak\v261_20261231\face_7.png")
EXP_AX_D, EXP_AY_D = 0.7994, 0.5316
EXP_AX_M, EXP_AY_M = 0.6358, 0.5314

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


def stats(im, thr=200):
    a = np.asarray(im)[:, :, 3]
    ys, xs = np.where(a >= thr)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
    af = a.astype(np.float32) / 255.0
    semi = int(((af > 0.03) & (af < 0.97)).sum())
    opaque = int((af >= 0.97).sum())
    return a, (x0, y0, x1, y1), semi / max(1, opaque), int((a >= 200).sum())


# ---------- F1 桌面立绘规格 ----------
face = rgba(os.path.join(BUN, "face_7.png"))
a, (x0, y0, x1, y1), ratio, opaque = stats(face)
cw, ch = x1 - x0 + 1, y1 - y0 + 1
margins = (x0, y0, face.width - 1 - x1, face.height - 1 - y1)
chk("F1 桌面立绘规格", face.size == (154, 529) and 505 <= ch <= 515 and 136 <= cw <= 146 and min(margins) >= 1,
    f"size={face.size} content={cw}x{ch} margins={margins} opaque={opaque}")

# ---------- F2 透明底干净 ----------
corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
old_ratio = None
old_md5 = None
if os.path.exists(BAK):
    ob = rgba(BAK)
    ao = np.asarray(ob)[:, :, 3].astype(np.float32) / 255.0
    old_ratio = float(((ao > 0.03) & (ao < 0.97)).sum()) / max(1, int((ao >= 0.97).sum()))
    old_md5 = hashlib.md5(open(BAK, "rb").read()).hexdigest()
cur_md5 = hashlib.md5(open(os.path.join(BUN, "face_7.png"), "rb").read()).hexdigest()
chk("F2 透明底干净", ratio <= 0.12 and all(c == 0 for c in corners) and old_md5 is not None and cur_md5 != old_md5,
    f"semi/opaque={ratio:.3f} (旧图 {None if old_ratio is None else round(old_ratio, 3)}) corners={corners} 已换新={cur_md5 != old_md5}")

# ---------- F3 手机内嵌同图 ----------
s = open(DAO, encoding="utf-8").read()
i = s.find("var FACES = [")
j = s.find("];", i)
block = s[i:j]
uris = re.findall(r'"(data:image/webp;base64,[^"]+)"', block)
mob_src_ok = len(uris) == 14 and uris[7].startswith("data:image/webp;base64,")
mob_im = None
m_info = "无"
m_ok = False
if mob_src_ok:
    mb = base64.b64decode(uris[7].split(",", 1)[1])
    mob_im = Image.open(io.BytesIO(mb)).convert("RGBA")
    ma, (mx0, my0, mx1, my1), mratio, mopaque = stats(mob_im)
    mw, mh = mx1 - mx0 + 1, my1 - my0 + 1
    dc = face.crop((x0, y0, x1 + 1, y1 + 1))
    mc = mob_im.crop((mx0, my0, mx1 + 1, my1 + 1))
    r1 = premul_resize(dc, (64, 160))
    r2 = premul_resize(mc, (64, 160))
    p1 = np.asarray(r1).astype(np.float32) * (np.asarray(r1)[:, :, 3:4].astype(np.float32) / 255.0)
    p2 = np.asarray(r2).astype(np.float32) * (np.asarray(r2)[:, :, 3:4].astype(np.float32) / 255.0)
    mae = float(np.abs(p1 - p2).mean())
    m_ok = mob_im.size == (280, 420) and 410 <= mh <= 420 and 110 <= mw <= 122 and mratio <= 0.12 and mae <= 10.0
    m_info = f"FACES[7]={mob_im.size} content={mw}x{mh} semi/opaque={mratio:.3f} 同源MAE={mae:.2f}/255"
chk("F3 手机内嵌同图", mob_src_ok and mob_im is not None and m_ok, m_info)

# ---------- F4 手位锚点 ----------
pet = open(PET, encoding="utf-8-sig").read()
axs = re.search(r"WPN_AX\s*=\s*\{([^}]+)\}", pet).group(1)
ays = re.search(r"WPN_AY\s*=\s*\{([^}]+)\}", pet).group(1)
d_ax = [float(v.strip().rstrip("f")) for v in axs.split(",")]
d_ay = [float(v.strip().rstrip("f")) for v in ays.split(",")]
hax = re.search(r"WPN_AX\s*=\s*\[([^\]]+)\]", s).group(1)
hay = re.search(r"WPN_AY\s*=\s*\[([^\]]+)\]", s).group(1)
m_ax = [float(v) for v in hax.split(",")]
m_ay = [float(v) for v in hay.split(",")]
d_px, d_py = d_ax[7] * face.width, d_ay[7] * face.height
d_near = bool(np.asarray(face)[:, :, 3][max(0, int(round(d_py)) - 2):int(round(d_py)) + 3, max(0, int(round(d_px)) - 2):int(round(d_px)) + 3].max() >= 128)
m_px, m_py = m_ax[7] * mob_im.width, m_ay[7] * mob_im.height
m_near = bool(np.asarray(mob_im)[:, :, 3][max(0, int(round(m_py)) - 2):int(round(m_py)) + 3, max(0, int(round(m_px)) - 2):int(round(m_px)) + 3].max() >= 128)
d_ok = abs(d_ax[7] - EXP_AX_D) <= 0.0015 and abs(d_ay[7] - EXP_AY_D) <= 0.0015 and d_near
m_ok2 = abs(m_ax[7] - EXP_AX_M) <= 0.0015 and abs(m_ay[7] - EXP_AY_M) <= 0.0015 and m_near
chk("F4 手位锚点", len(d_ax) == 14 and len(d_ay) == 14 and len(m_ax) == 14 and len(m_ay) == 14 and d_ok and m_ok2,
    f"桌面={d_ax[7]:.4f}/{d_ay[7]:.4f}@({d_px:.1f},{d_py:.1f})实心={d_near} 手机={m_ax[7]:.4f}/{m_ay[7]:.4f}@({m_px:.1f},{m_py:.1f})实心={m_near}")

# ---------- F5 桌面走路八帧 ----------
fr = []
for k in range(1, 9):
    p = os.path.join(BUN, f"walk8_7_{k}.png")
    if os.path.exists(p):
        im = rgba(p)
        am = np.asarray(im)[:, :, 3] >= 200
        fr.append((im.size, int(am.sum()), hashlib.md5(np.asarray(im).tobytes()).hexdigest()))
diffs = len(set(x[2] for x in fr))
chk("F5 桌面走路八帧不回归", len(fr) == 8 and all(x[0] == (192, 384) and x[1] > 10000 for x in fr) and diffs >= 6,
    f"frames={len(fr)} sizes={sorted(set(x[0] for x in fr))} 不同帧={diffs}")

# ---------- F6 手机走路条图 ----------
p7 = os.path.join(ROOT, r"src\_apk\assets\walk8_7.png")
st = rgba(p7)
sa = np.asarray(st)[:, :, 3] >= 200
fw = 192
cells = [int(sa[:, k * fw:(k + 1) * fw].sum()) for k in range(8)]
uniq = len(set(hashlib.md5(sa[:, k * fw:(k + 1) * fw].tobytes()).hexdigest() for k in range(8)))
chk("F6 手机走路条图不回归", st.size == (1536, 384) and all(c > 10000 for c in cells) and uniq >= 6,
    f"size={st.size} 八格实体={cells} 不同帧={uniq}")

# ---------- F7 版本与同步（动态） ----------
hv = re.search(r"var\s+HTML_VER\s*=\s*['\"](\d+)['\"]", s)
hv = hv.group(1) if hv else "?"
av = re.search(r"APP_VER\s*=\s*(\d+)", pet)
av = av.group(1) if av else "?"
man = open(MAN, encoding="utf-8-sig").read()
vc = re.search(r'android:versionCode="(\d+)"', man)
vn = re.search(r'android:versionName="([^"]+)"', man)
vc = vc.group(1) if vc else "?"
vn = vn.group(1) if vn else "?"
expect_vn = "%d.%02d" % (int(vc) // 100, int(vc) % 100) if vc.isdigit() else "?"
same = open(DAO, "rb").read() == open(DAO2, "rb").read()
same_num = hv == av == vc and hv != "?" and vn == expect_vn
chk("F7 版本与同步", same_num and same, f"HTML_VER={hv} APP_VER={av} manifest={vc}/{vn} 期望vn={expect_vn} 随身版一致={same}")

ok = sum(1 for x in CANDS if x)
print(f"FACE7SYNC|{ok}/{len(CANDS)}|{'PASS' if ok == len(CANDS) else 'FAIL'}")
sys.exit(0 if ok == len(CANDS) else 1)
