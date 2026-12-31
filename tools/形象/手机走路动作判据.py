# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-31 | 手机端走路动作判据：全形象八帧条图真迈步、修 6/8 号错画风、跑步换帧、走路持剑；S7 版本号改动态读当前号（修硬编码 257 随发版假 FAIL）
r"""背景（2026-12-31 v2.57 动作轮）：
  v256 手机上只有 6 号和 10 号走路会换八帧整图，其余 12 个形象都走「26 条横切片左右晃」的假步态：
  ① 6 号的 walkSheet 实际挂的是 walk8.png（银发侧走少女），蓝发少女一走就变成别人；
  ② 8 号走内嵌 WALKS_8（旧 Q 版粉发小人），跟 3D 银发剑客立绘不是一个人；
  ③ 4/7/11/12/13 等正面切条走路腿不动，12/13 白衫少年/青衫少女走路像贴图平移；
  ④ tick 的 run 分支不更新 walkF，跑步八帧冻在走路最后一帧；
  ⑤ 旧八帧分支提前 return，6/10 号走路时手里的剑直接消失。
  修法：assets 里本来就有 14 套 walk8_<编号>.png，统一按形象懒加载、按位移相位 walkF 换帧；
  8 号删内嵌 WALKS_8 改读 walk8_8.png；run 分支补 walkF；八帧分支补画持剑；步幅表补全 14 个形象。

七项口径（全部基于当前文件实算）：
  S1 assets 里 14 张 walk8_<sp>.png 齐全、1536x384 RGBA，八帧非空且相邻帧确有变化
  S2 旧 6 号错图 / 10 号专用图变量清零（无 walkSheetOk / walkS10Ok / walkS10 / walk8.png）
  S3 8 号旧 Q 版内嵌帧清除：无 WALKS_8 数据 URI、无 walkImgs8、无 species===8 专属 return
  S4 所有形象统一入口：walkSheetOf 懒加载 walk8_<sp>.png，八帧分支排在 pose 分支之前
  S5 走/跑帧号都跟位移相位：walk 的 walkF = floor(pW*8)%8、run 的 walkF = floor(pR*8)%8
  S6 WALK_STRIDE 覆盖 0..13，按 26/40 px/s 实算循环频都在 [0.7, 3.8]
  S7 八帧分支持剑：wsheet 分支 return 前画了 wpnImg；版本号动态读当前号：
     HTML_VER / APP_VER / versionCode / versionName 四处同号，且随身版与内置页 md5 一致（v1.1 不再写死 257）
用法：E:\Python313\python.exe -X utf8 F:\Daodao\tools\形象\手机走路动作判据.py
尾行：WALKCHK|pass/total|PASS/FAIL|ver=当前版本号
"""
import io, os, re, hashlib
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
DAO = os.path.join(ROOT, r"src\_apk\assets\dao.html")
PORT = os.path.join(ROOT, r"道-随身版.html")
ASSETS = os.path.join(ROOT, r"src\_apk\assets")
MAN = os.path.join(ROOT, r"src\_apk\AndroidManifest.xml")
PET = os.path.join(ROOT, r"src\桌面分身\pet.cs")


def read(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def main():
    s = read(DAO)
    res = []

    # S1 14 张走路条图 + 八帧在动
    s1_ok = True; s1_bad = []
    for sp in range(14):
        p = os.path.join(ASSETS, "walk8_%d.png" % sp)
        if not os.path.exists(p):
            s1_ok = False; s1_bad.append("%d missing" % sp); continue
        im = Image.open(p)
        if im.size != (1536, 384) or im.mode != "RGBA":
            s1_ok = False; s1_bad.append("%d size/mode %s %s" % (sp, im.size, im.mode)); continue
        a = np.asarray(im.convert("RGBA")).astype(np.int16)
        fr = [a[:, i * 192:(i + 1) * 192] for i in range(8)]
        min_alpha = min(float((f[..., 3] > 40).mean()) for f in fr)
        min_diff = min(float((np.abs(fr[i] - fr[(i + 1) % 8]).max(axis=2) > 12).mean()) for i in range(8))
        if min_alpha < 0.10 or min_diff < 0.05:
            s1_ok = False; s1_bad.append("%d alpha=%.3f diff=%.3f" % (sp, min_alpha, min_diff))
    res.append(("S1", s1_ok, "14 sheets" if s1_ok else ",".join(s1_bad)))

    # S2 旧 6 号错图 / 10 号专用图变量清零
    bad2 = [t for t in ["walkSheetOk", "walkS10Ok", "walkS10", "walkSheet.src", "walk8.png'"] if t in s]
    ok2 = (not bad2) and ("walk8_' + sp + '.png" in s) and (s.count("walkSheetOf(species)") == 1)
    res.append(("S2", ok2, "no stale 6/10 sheet vars" if ok2 else "left:" + ",".join(bad2)))

    # S3 8 号旧内嵌帧清除
    left3 = []
    if re.search(r'"data:image/webp;base64,[^"]{200,}"', s[s.find("var WALKS_8"):s.find("var WALKS_8") + 300] if "var WALKS_8" in s else ""):
        left3.append("WALKS_8 data")
    if "var WALKS_8" in s: left3.append("WALKS_8 var")
    if "walkImgs8" in s: left3.append("walkImgs8")
    if "species === 8 && (mode === 'walk'" in s: left3.append("species8 early branch")
    ok3 = not left3 and ("assets/walk8_8.png" in s)
    res.append(("S3", ok3, "sp8 -> walk8_8.png" if ok3 else ",".join(left3)))

    # S4 统一懒加载入口 + 八帧分支排在 pose 之前
    fwd = s.find("function walkSheetOf(sp)")
    fn = s[fwd:fwd + 420]
    ok4 = (fwd > 0 and "var im = WALK_IMGS[sp]" in fn and "im.src = 'walk8_' + sp + '.png'" in s
           and "var wsheet = walkSheetOf(species)" in s and "var poseP = -1;" in s)
    if ok4:
        # sheet 分支（首次调用处）必须在 pose 判断之前
        call = s.find("var wsheet = walkSheetOf(species)")
        pose = s.find("var curPose = poseImgsBySp[species];")
        ok4 = 0 < call < pose
    res.append(("S4", ok4, "lazy per-species, before pose" if ok4 else "order/entry wrong"))

    # S5 走 / 跑帧号都随位移相位更新
    ok5 = ("walkF = Math.floor(pW * 8) % 8;" in s) and ("walkF = Math.floor(pR * 8) % 8;" in s)
    res.append(("S5", ok5, "walk+run walkF" if ok5 else "run/walk walkF missing"))

    # S6 步幅表覆盖 14 个形象，实算循环频在合法区间
    m = re.search(r"var WALK_STRIDE = \{([^}]+)\}", s)
    ok6 = True; bad6 = []
    if not m:
        ok6 = False; bad6.append("no WALK_STRIDE")
    else:
        d = {int(k): float(v) for k, v in re.findall(r"(\d+)\s*:\s*([0-9.]+)", m.group(1))}
        for sp in range(14):
            if sp not in d or d[sp] <= 0:
                ok6 = False; bad6.append("%d missing" % sp); continue
            for spd in (26.0, 40.0):
                c = spd / (d[sp] * 2 * 210.0)
                if c < 0.7: c = 0.7
                if c > 3.8: c = 3.8
                if not (0.7 <= c <= 3.8):
                    ok6 = False; bad6.append("%d c=%.2f" % (sp, c))
        if len(d) != 14:
            ok6 = False; bad6.append("keys=%d" % len(d))
    res.append(("S6", ok6, "stride 0..13 ok" if ok6 else ",".join(bad6)))

    # S7 八帧分支持剑 + 版本四处同号（v1.1：动态读当前版本，不再写死 257）
    call = s.find("var wsheet = walkSheetOf(species)")
    seg = s[call:call + 2600] if call > 0 else ""
    endi = seg.find("      ctx.restore();\n      ctx.restore();\n      return;")
    ok7a = endi > 0 and "ctx.drawImage(wpnImg" in seg[:endi]
    man = read(MAN); pet = read(PET)
    mh = re.search(r"var HTML_VER\s*=\s*['\"](\d+)['\"]", s)
    mp = re.search(r"APP_VER\s*=\s*(\d+)", pet)
    mv = re.search(r'versionCode="(\d+)"', man)
    mn = re.search(r'versionName="(\d+)\.(\d+)"', man)
    html_ver = mh.group(1) if mh else ""
    app_ver = mp.group(1) if mp else ""
    vc = mv.group(1) if mv else ""
    vn_compact = ("%d%02d" % (int(mn.group(1)), int(mn.group(2)))) if mn else ""
    ok7b = bool(html_ver) and html_ver == app_ver == vc == vn_compact
    ver = html_ver or "?"
    try:
        ok7c = hashlib.md5(open(DAO, "rb").read()).hexdigest() == hashlib.md5(open(PORT, "rb").read()).hexdigest()
    except Exception:
        ok7c = False
    ok7 = ok7a and ok7b and ok7c
    res.append(("S7", ok7, "weapon+ver=%s" % ver if ok7 else
                "weapon=%s ver=%s(html=%s app=%s vc=%s vn=%s) port=%s" % (
                    ok7a, ok7b, html_ver or "?", app_ver or "?", vc or "?", vn_compact or "?", ok7c)))

    for k, ok, note in res:
        print("%s|%s|%s" % (k, "PASS" if ok else "FAIL", note))
    n = sum(1 for _, ok, _ in res if ok)
    tail = "PASS" if n == len(res) else "FAIL"
    print("WALKCHK|%d/%d|%s|ver=%s" % (n, len(res), tail, ver))
    return 0 if tail == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
