# 程序版本：v1.0 | 2026-12-31 | 道·少年 v7（人物轮·皮肤材质写实）判据：v7 blend/glb 合法、皮肤参数落地、面部/主视觉肤色与微纹理提升、多角度齐全、v6 未改可回滚
# 用法：python 少年v7判据.py [--dir 目录]
import os, sys, json, struct, hashlib, argparse, math
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--dir", default=r"F:\Daodao\形象\少年v7_20261231")
ap.add_argument("--v6", default=r"F:\Daodao\形象\少年v6_20261231")
A = ap.parse_args(); D = A.dir; V6 = A.v6
results = []
def chk(code, name, ok, msg):
    results.append((code, name, bool(ok), msg))

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def load(p):
    im = Image.open(p).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255.0
    return im.size, a

def lum(a): return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]

def lap_whole(a):
    L = lum(a); k = L[1:-1, 1:-1] * 4 - L[:-2, 1:-1] - L[2:, 1:-1] - L[1:-1, :-2] - L[1:-1, 2:]
    return float(k.var() * 4.0)

# ---------- C1 GLB 合法/结构 ----------
glb = os.path.join(D, "白衫少年_v7.glb")
glb_ok, glb_msg, js, raw, jl = False, "缺文件", None, b"", 0
if os.path.exists(glb):
    raw = open(glb, "rb").read()
    magic, ver, total = struct.unpack("<4sII", raw[:12])
    jl, jt = struct.unpack("<II", raw[12:20])
    try:
        js = json.loads(raw[20:20 + jl].decode("utf-8"))
        glb_ok = (magic == b"glTF") and (8_000_000 <= len(raw) <= 40_000_000) and len(js.get("meshes", [])) >= 1
        glb_msg = "%d B, meshes=%d, skins=%d" % (len(raw), len(js.get("meshes", [])), len(js.get("skins", [])))
    except Exception as e:
        glb_msg = "解析失败 %r" % (e,)
chk("C1", "v7 GLB 合法且 8–40MB", glb_ok, glb_msg)

tot = mx = nan = 0; maxabs = 0.0; H = None
if js:
    for m in js.get("meshes", []):
        c = 0
        for p in m.get("primitives", []):
            ac = js["accessors"][p["attributes"]["POSITION"]]
            c += ac["count"]
            for v in list(ac.get("min", [])) + list(ac.get("max", [])):
                if not math.isfinite(v): nan += 1
                maxabs = max(maxabs, abs(v))
        tot += c; mx = max(mx, c)
    buf = raw[20 + jl + 8:]
    def _acc(i):
        ac = js["accessors"][i]
        if "bufferView" not in ac: return None
        bv = js["bufferViews"][ac["bufferView"]]; off = bv.get("byteOffset", 0) + ac.get("byteOffset", 0)
        comps = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[ac["type"]]
        return np.frombuffer(buf, dtype="<f4", count=ac["count"] * comps, offset=off).reshape(ac["count"], comps)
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
            H = ymax - ymin; break
skins = len(js.get("skins", [])) if js else 0
mats = len(js.get("materials", [])) if js else 0
chk("C2", "骨架/网格/材质/高模完整", skins >= 1 and len(js.get("meshes", [])) >= 5 and mats >= 5 and mx >= 15000 and tot >= 30000,
    "skins=%d meshes=%d mats=%d maxMesh=%d totalVerts=%d" % (skins, len(js.get("meshes", [])) if js else 0, mats, mx, tot))
chk("C3", "蒙皮后身高 1.76–1.86 m 且顶点有限", H is not None and 1.76 <= H <= 1.86 and nan == 0 and 0 < maxabs <= 5,
    "height=%.3f m nan=%d maxabs=%.2f" % (H if H else -1, nan, maxabs))

# ---------- C4/C5 皮肤参数落地（sidecar + Blender 实数探针） ----------
try:
    sp = json.load(open(os.path.join(D, "v7_skin_params.json"), encoding="utf-8"))
    pr = json.load(open(os.path.join(D, "v7_blend_probe.json"), encoding="utf-8"))
    v7p = sp["params"]["v7"]["DaoBoy_Body.body"]; v6p = sp["params"]["v6"]["DaoBoy_Body.body"]
    bp = pr["materials"]["DaoBoy_Body.body"]; be = pr["materials"]["DaoBoy_Body.ears"]
    ok = (0.60 <= bp["Pore strength"] <= 0.75 and 1100 <= bp["Pore scale"] <= 1500 and 0.52 <= bp["Roughness"] <= 0.58
          and bp["Clearcoat"] <= 0.03 and bp["SSS strength"] >= 0.26 and pr["bump_distance"] >= 0.0014
          and abs(be["Pore strength"] - bp["Pore strength"]) < 1e-4 and abs(be["Roughness"] - bp["Roughness"]) < 1e-4
          and pr["nan"] == 0 and pr["mesh_verts"] >= 30000 and pr["image_size"] == [2048, 2048])
    chk("C4", "v7 blend 皮肤参数落地（身体+耳一致）", ok,
        "Pore %.2f(scale %.0f, detail %.1f) Rough %.2f Clearcoat %.3f SSS %.2f bump %.4f verts=%d nan=%d tex=%s" % (
            bp["Pore strength"], bp["Pore scale"], bp["Pore detail"], bp["Roughness"], bp["Clearcoat"], bp["SSS strength"], pr["bump_distance"], pr["mesh_verts"], pr["nan"], pr["image_size"]))
    ok2 = (v6p["Pore strength"] <= 0.3 and v6p["Roughness"] <= 0.48 and v6p["Clearcoat"] >= 0.08
           and bp["Pore strength"] > v6p["Pore strength"] + 0.3 and bp["Roughness"] > v6p["Roughness"] + 0.04
           and bp["Clearcoat"] < v6p["Clearcoat"] * 0.5)
    chk("C5", "相对 v6 默认：毛孔↑ / 粗糙↑ / 清漆高光↓", ok2,
        "v6 Pore %.2f Rough %.2f Clearcoat %.2f → v7 Pore %.2f Rough %.2f Clearcoat %.3f" % (
            v6p["Pore strength"], v6p["Roughness"], v6p["Clearcoat"], bp["Pore strength"], bp["Roughness"], bp["Clearcoat"]))
except Exception as e:
    chk("C4", "v7 blend 皮肤参数落地（身体+耳一致）", False, "读取失败 %r" % (e,))
    chk("C5", "相对 v6 默认：毛孔↑ / 粗糙↑ / 清漆高光↓", False, "读取失败")

# ---------- C6 面部肤色/微纹理（同机位 960，v6→v7） ----------
mp = os.path.join(D, "v7_皮肤指标.json")
if os.path.exists(mp):
    M = json.load(open(mp, encoding="utf-8"))
    f6, f7, fd = M["face_v6"], M["face_v7"], M["face_delta"]
    ok = (f6["size"] == [960, 960] and f7["size"] == [960, 960] and f7["finite"]
          and -0.08 <= fd["L_rel"] <= -0.02 and 0.04 <= fd["sat_abs"] <= 0.11 and 0.025 <= fd["RminusB_abs"] <= 0.09
          and f7["Lstd"] >= 0.09)
    chk("C6", "面部肤色：提血色去惨白且不过橙", ok,
        "L %.4f→%.4f(%+.1f%%) sat %.3f→%.3f(%+.3f) R-B %.3f→%.3f std %.3f" % (
            f6["Lmean"], f7["Lmean"], fd["L_rel"] * 100, f6["sat"], f7["sat"], fd["sat_abs"], f6["RminusB"], f7["RminusB"], f7["Lstd"]))
    ok = (fd["lap_rel"] >= 0.03 and f7["clip94"] <= 0.001 and f7["grad"] >= f6["grad"])
    chk("C7", "面部微纹理增强且无过曝高光", ok,
        "lap %.5f→%.5f(%+.1f%%) grad %.5f→%.5f clip94 %.5f→%.5f" % (
            f6["lap"], f7["lap"], fd["lap_rel"] * 100, f6["grad"], f7["grad"], f6["clip94"], f7["clip94"]))
    h6, h7, hd = M["hero_v6"], M["hero_v7"], M["hero_delta"]
    ok = (h6["size"] == [900, 1200] and h7["size"] == [900, 1200] and h7["finite"]
          and -0.08 <= hd["L_rel"] <= -0.015 and 0.04 <= hd["sat_abs"] <= 0.11 and 0.02 <= hd["RminusB_abs"] <= 0.09
          and h7["clip94"] <= 0.001)
    chk("C8", "主视觉肤色同向改善且无过曝", ok,
        "L %.4f→%.4f(%+.1f%%) sat %.3f→%.3f(%+.3f) R-B %.3f→%.3f clip %.5f" % (
            h6["Lmean"], h7["Lmean"], hd["L_rel"] * 100, h6["sat"], h7["sat"], hd["sat_abs"], h6["RminusB"], h7["RminusB"], h7["clip94"]))
else:
    for c, n in (("C6", "面部肤色：提血色去惨白且不过橙"), ("C7", "面部微纹理增强且无过曝高光"), ("C8", "主视觉肤色同向改善且无过曝")):
        chk(c, n, False, "缺 v7_皮肤指标.json")

# ---------- C9 主视觉整体清晰度不回归 + C10 多角度图 ----------
if os.path.exists(os.path.join(D, "v7_hero.png")) and os.path.exists(os.path.join(V6, "v6_hero.png")):
    sz6, a6 = load(os.path.join(V6, "v6_hero.png")); sz7, a7 = load(os.path.join(D, "v7_hero.png"))
    l6, l7 = lap_whole(a6), lap_whole(a7)
    chk("C9", "主视觉整体清晰度不回归（≥v6 的 95%）", l7 >= l6 * 0.95 and a7.std() >= 0.02,
        "whole lap %.5f→%.5f(%+.1f%%) std %.3f→%.3f" % (l6, l7, (l7 / l6 - 1) * 100, a6.std(), a7.std()))
else:
    chk("C9", "主视觉整体清晰度不回归（≥v6 的 95%）", False, "缺 hero 图")
views = ["v7_front.png", "v7_34.png", "v7_side.png", "v7_back.png"]
okv = True; msgv = []
for v in views:
    p = os.path.join(D, v)
    if not os.path.exists(p): okv = False; msgv.append(v + " 缺"); continue
    sz, a = load(p); fin = bool(np.isfinite(a).all()); okv = okv and sz == (800, 1200) and fin and a.std() >= 0.02
    msgv.append("%dx%d" % sz)
chk("C10", "多角度四视图 800x1200 齐全且无 NaN", okv, "; ".join(msgv))

# ---------- C11 拼图/对照/可回滚守卫 ----------
def imsize(n):
    p = os.path.join(D, n)
    return Image.open(p).size if os.path.exists(p) else (0, 0)
s1 = imsize("v7_四视图.png"); s2 = imsize("对比_v6_vs_v7_皮肤.png")
chk("C11", "四视图拼图 3200x1200 + 前后对照图 1600x1770", s1 == (3200, 1200) and s2 == (1600, 1770), "四视图 %s; 对照 %s" % (s1, s2))
bf = os.path.join(D, "before", "v6_face.png"); bb = os.path.join(D, "before", "白衫少年_v6.blend")
okg = (os.path.exists(bf) and os.path.exists(bb) and md5(bf) == md5(os.path.join(V6, "v6_face.png"))
       and md5(bb) == md5(os.path.join(V6, "白衫少年_v6.blend")) and md5(bb) != md5(os.path.join(D, "白衫少年_v7.blend")))
chk("C12", "v6 原件未动、before 备份可回滚且 v7 为独立新文件", okg,
    "before_face_md5=%s v7_blend_diff=%s" % (md5(bf)[:8] if os.path.exists(bf) else "NA", "yes" if os.path.exists(bb) and os.path.exists(os.path.join(D, "白衫少年_v7.blend")) and md5(bb) != md5(os.path.join(D, "白衫少年_v7.blend")) else "no"))

# ---------- 输出 ----------
n = len(results); p = sum(1 for _, _, ok, _ in results if ok); f = n - p
for code, name, ok, msg in results:
    print("[%s] %s %s | %s" % (code, "PASS" if ok else "FAIL", name, msg))
print("V7CHK|checks=%d|pass=%d|fail=%d|%s" % (n, p, f, "PASS" if f == 0 else "FAIL"))
sys.exit(0 if f == 0 else 1)
