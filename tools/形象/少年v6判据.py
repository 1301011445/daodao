# 程序版本：v1.0 | 2026-12-31 | 道·少年 v6（MPFB 3D）判据：更成熟（身高/骨架/高模）+ 更真实（环幕影棚层次/清晰度/无过曝）+ 更灵活（四姿差异）
# 用法：python 少年v6判据.py [--dir 目录]
import os, sys, json, struct, argparse, math
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=r"F:\Daodao\形象\少年v6_20261231")
ap.add_argument("--v5", default=r"F:\Daodao\形象\Blender练习_20261222\mpfb_少年v5")
D = ap.parse_args().dir
TEX = os.path.join(D, "tex")

results = []
def chk(code, name, ok, msg):
    results.append((code, name, bool(ok), msg))

def load(p):
    im = Image.open(p).convert("RGB")
    return np.asarray(im).astype(np.float32) / 255.0

def std(a): return float(a.std())

def lum(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]

def lapvar(a):
    """灰度拉普拉斯方差，衡量清晰度（0~1 尺度）。"""
    g = lum(a)
    k = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(k.var() * 4.0)

# ---------- C1/C2/C3/C13 GLB ----------
glb = os.path.join(D, "白衫少年_v6.glb")
glb_ok, glb_msg = False, "缺文件"
js = None
if os.path.exists(glb):
    b = open(glb, "rb").read()
    magic, ver, total = struct.unpack("<4sII", b[:12])
    jl, jt = struct.unpack("<II", b[12:20])
    try:
        js = json.loads(b[20:20 + jl].decode("utf-8"))
        glb_ok = (magic == b"glTF") and (8_000_000 <= len(b) <= 40_000_000) and (len(js.get("meshes", [])) >= 1)
        glb_msg = "%d B, meshes=%d, skins=%d" % (len(b), len(js.get("meshes", [])), len(js.get("skins", [])))
    except Exception as e:
        glb_msg = "解析失败 %r" % (e,)
chk("C1", "GLB 合法且 8–40MB", glb_ok, glb_msg)

def prim_counts(js):
    tot = 0; mx = 0; nan = 0; maxabs = 0.0
    for m in js.get("meshes", []):
        c = 0
        for p in m.get("primitives", []):
            a = js["accessors"][p["attributes"]["POSITION"]]
            c += a["count"]
            for v in list(a.get("min", [])) + list(a.get("max", [])):
                if not math.isfinite(v): nan += 1
                maxabs = max(maxabs, abs(v))
        tot += c; mx = max(mx, c)
    return tot, mx, nan, maxabs

skins = len(js.get("skins", [])) if js else 0
mats = len(js.get("materials", [])) if js else 0
tot, mx, nan, maxabs = prim_counts(js) if js else (0, 0, 1, 99)
chk("C2", "骨架/网格/材质/高模", skins >= 1 and len(js.get("meshes", [])) >= 5 and mats >= 5 and mx >= 15000 and tot >= 30000,
    "skins=%d meshes=%d mats=%d maxMesh=%d totalVerts=%d" % (skins, len(js.get("meshes", [])) if js else 0, mats, mx, tot))

H = None
if js:
    buf = b[20 + jl + 8:]
    def _acc(i):
        a = js["accessors"][i]
        if "bufferView" not in a: return None
        bv = js["bufferViews"][a["bufferView"]]; off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        n = a["count"]; comps = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]
        return np.frombuffer(buf, dtype="<f4", count=n * comps, offset=off).reshape(n, comps)
    for m in js["meshes"]:
        if "base" in m.get("name", "").lower():
            w = m.get("weights", []); ymax = -9.0; ymin = 9.0
            for prim in m["primitives"]:
                pos = _acc(prim["attributes"]["POSITION"]).copy()
                for k, t in enumerate(prim.get("targets", [])):
                    if k < len(w) and w[k] != 0:
                        d = _acc(t["POSITION"])
                        if d is not None: pos += w[k] * d
                ymax = max(ymax, float(pos[:, 1].max())); ymin = min(ymin, float(pos[:, 1].min()))
            H = ymax - ymin
            break
chk("C3", "蒙皮后身高 1.76–1.86 m（挺拔成年）", H is not None and 1.76 <= H <= 1.86, "height=%.3f m（GLB 带 morph 权重；v5 同法 1.897）" % (H if H else -1))
chk("C13", "顶点有限且 |v|<=5", nan == 0 and 0 < maxabs <= 5, "nan=%d maxabs=%.2f" % (nan, maxabs))

# ---------- C4/C5/C6 贴图换色（与 v5 判据同口径） ----------
cloth = os.path.join(TEX, "casual06_dao.png")
if os.path.exists(cloth):
    a = load(cloth); L = lum(a); h, w = L.shape
    sat = a.max(axis=2) - a.min(axis=2)
    top = slice(0, int(h * 0.50)); bot = slice(int(h * 0.52), h)
    Ls, Lg, ss, sg = L[top], L[bot], sat[top], sat[bot]
    chk("C4", "上装纯白去印花", float(Ls.mean()) >= 0.92 and float(Ls.std()) <= 0.03 and float(ss.mean()) <= 0.03,
        "L=%.3f std=%.4f sat=%.4f" % (Ls.mean(), Ls.std(), ss.mean()))
    chk("C5", "下装浅灰保留织纹", 0.58 <= float(Lg.mean()) <= 0.82 and float(sg.mean()) <= 0.04 and float(Lg.std()) >= 0.05,
        "L=%.3f std=%.4f sat=%.4f" % (Lg.mean(), Lg.std(), sg.mean()))
else:
    chk("C4", "上装纯白去印花", False, "缺贴图"); chk("C5", "下装浅灰保留织纹", False, "缺贴图")
hair = [f for f in os.listdir(TEX) if f.startswith("hair_")] if os.path.isdir(TEX) else []
if hair:
    a = load(os.path.join(TEX, hair[0])); L = lum(a)
    bright = L[L > 0.08]
    chk("C6", "黑碎发", bright.size > 100 and float(bright.mean()) <= 0.32 and float(bright.std()) <= 0.12,
        "meanL=%.3f stdL=%.3f" % (float(bright.mean()), float(bright.std())))
else:
    chk("C6", "黑碎发", False, "缺贴图")

# ---------- C7 四视图 ----------
views = ["v6_front.png", "v6_34.png", "v6_side.png", "v6_back.png"]
vok = all(os.path.exists(os.path.join(D, v)) for v in views)
vm = []
if vok:
    for v in views:
        a = load(os.path.join(D, v))
        vm.append("%s %dx%d std=%.3f" % (v.split("_")[1][:5], a.shape[1], a.shape[0], std(a)))
    ok = all(Image.open(os.path.join(D, v)).size == (800, 1200) and std(load(os.path.join(D, v))) >= 0.02 for v in views)
else:
    ok = False
chk("C7", "四视图 800x1200 齐全", ok, "; ".join(vm) if vok else "缺图")

# ---------- C8 面部特写 + hero 对焦区清晰度 ----------
def lapvar_crop(a):
    L = lum(a); h, w = L.shape
    g = L[int(h * 0.25):int(h * 0.85), int(w * 0.25):int(w * 0.75)]
    k = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(k.var() * 4.0)

fok = os.path.exists(os.path.join(D, "v6_face.png")) and os.path.exists(os.path.join(D, "v6_hero.png"))
if fok:
    fa = load(os.path.join(D, "v6_face.png")); ha = load(os.path.join(D, "v6_hero.png"))
    fsharp = lapvar_crop(fa); hsharp = lapvar_crop(ha)
    ok = Image.open(os.path.join(D, "v6_face.png")).size == (960, 960) and Image.open(os.path.join(D, "v6_hero.png")).size == (900, 1200) \
         and fsharp >= 0.0020 and hsharp >= 0.0012 and std(fa) >= 0.02 and std(ha) >= 0.02
    chk("C8", "面部特写 960x960 + hero 900x1200 对焦区清晰", ok, "face lap=%.4f std=%.3f; hero lap=%.4f std=%.3f" % (fsharp, std(fa), hsharp, std(ha)))
else:
    chk("C8", "面部特写 960x960 + hero 900x1200 对焦区清晰", False, "缺图")

# ---------- C9 四姿 + 姿态差异（角色更灵活） ----------
poses = ["v6_pose_1_stand.png", "v6_pose_2_wave.png", "v6_pose_3_stride.png", "v6_pose_4_jump.png"]
if all(os.path.exists(os.path.join(D, p)) for p in poses):
    arrs = [load(os.path.join(D, p)) for p in poses]
    ref = arrs[0]
    diffs = [float((np.abs(a - ref).max(axis=2) > 0.10).mean()) for a in arrs[1:]]
    sizes_ok = all(Image.open(os.path.join(D, p)).size == (600, 900) for p in poses)
    ok = sizes_ok and all(d >= 0.02 for d in diffs) and all(std(a) >= 0.02 for a in arrs)
    chk("C9", "四姿 600x900 且姿态差异明显（变化像素≥2%）", ok, "changed=%s" % ",".join("%.3f" % d for d in diffs))
else:
    chk("C9", "四姿 600x900 且姿态差异明显", False, "缺图")

# ---------- C10 无过曝 / 白边 ----------
if os.path.exists(os.path.join(D, "v6_front.png")):
    a = load(os.path.join(D, "v6_front.png"))
    pw = float(((a > 0.985).all(axis=2)).mean())
    chk("C10", "无过曝白块（pureWhite<=2%）", pw <= 0.02, "pureWhite=%.4f std=%.3f" % (pw, std(a)))
else:
    chk("C10", "无过曝白块（pureWhite<=2%）", False, "缺图")

# ---------- C11 影棚层次（更真实：深灰蓝环幕带侧向渐变 + 地面更亮，有空间纵深；v5 为纯色底 LR 差=0） ----------
if os.path.exists(os.path.join(D, "v6_front.png")):
    a = load(os.path.join(D, "v6_front.png")); L = lum(a); h, w = L.shape
    top = L[: int(h * 0.055)]; bot = L[int(h * 0.945):]
    left = float(top[:, : int(w * 0.18)].mean()); right = float(top[:, int(w * 0.82):].mean())
    lrdiff = abs(left - right); tbdiff = abs(float(bot.mean()) - float(top.mean()))
    chk("C11", "影棚环幕有层次（背景渐变+地面纵深）", lrdiff >= 0.004 and tbdiff >= 0.25 and float(top.mean()) <= 0.50,
        "topLRdiff=%.4f top=%.3f bottom=%.3f TBdiff=%.3f" % (lrdiff, float(top.mean()), float(bot.mean()), tbdiff))
else:
    chk("C11", "影棚环幕有层次（背景渐变+地面纵深）", False, "缺图")

# ---------- C12 拼图 ----------
def imsize(n):
    p = os.path.join(D, n)
    return Image.open(p).size if os.path.exists(p) else (0, 0)
s1 = imsize("v6_四视图.png"); s2 = imsize("v6_姿态图.png"); s3 = imsize("对比_v5_vs_v6.png")
ok = s1[0] >= 3000 and s1[1] >= 1150 and s2[0] >= 2300 and s2[1] >= 900 and s3[0] >= 1150 and s3[1] >= 1000
chk("C12", "拼图齐全（四视图/姿态图/对比图）", ok, "四视图 %dx%d; 姿态图 %dx%d; 对比图 %dx%d" % (s1 + s2 + s3))

# ---------- 输出 ----------
n = len(results); p = sum(1 for _, _, ok, _ in results if ok); f = n - p
for code, name, ok, msg in results:
    print("[%s] %s %s | %s" % (code, "PASS" if ok else "FAIL", name, msg))
print("V6CHK|checks=%d|pass=%d|fail=%d|%s" % (n, p, f, "PASS" if f == 0 else "FAIL"))
sys.exit(0 if f == 0 else 1)
