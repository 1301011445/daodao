# 程序版本：v1.0 | 2026-12-23 | 少年 Blender v5 专业资产判据：GLB 合法/网格精度/身高/上装纯白去印花/下装浅灰/黑发/渲染齐全/对照图/无白边/无 NaN
# 用法：python 少年v5判据.py [--dir <mpfb_少年v5 目录>] [--json]
import os, sys, json, struct, argparse

DEFAULT_DIR = r"F:\Daodao\形象\Blender练习_20261222\mpfb_少年v5"


def load_glb(path):
    b = open(path, "rb").read()
    if len(b) < 20:
        return None, 0
    magic, ver, length = struct.unpack("<4sII", b[:12])
    if magic != b"glTF" or ver != 2:
        return None, len(b)
    clen, ctype = struct.unpack("<I4s", b[12:20])
    if ctype != b"JSON":
        return None, len(b)
    try:
        return json.loads(b[20:20 + clen].decode("utf-8")), len(b)
    except Exception:
        return None, len(b)


def tex_stats(path):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    arr = np.asarray(im).astype(np.float32) / 255.0
    rgb = arr[..., :3]
    mx = rgb.max(2); mn = rgb.min(2)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    L = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    h = arr.shape[0]
    return {
        "size": im.size,
        "top": (float(L[:h // 2].mean()), float(sat[:h // 2].mean()), float(L[:h // 2].std())),
        "bot": (float(L[h // 2:].mean()), float(sat[h // 2:].mean()), float(L[h // 2:].std())),
        "allL": float(L.mean()),
        "finite": bool(np.isfinite(arr).all()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=DEFAULT_DIR)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    d = a.dir
    res = []

    def add(cid, name, ok, detail):
        res.append((cid, name, bool(ok), detail))

    # C1 GLB 合法
    glb = os.path.join(d, "白衫少年_mpfb.glb")
    j, sz = load_glb(glb) if os.path.exists(glb) else (None, 0)
    add("C1", "GLB 合法且体量 8–40MB", j is not None and 8_000_000 <= sz <= 40_000_000,
        "exists=%s size=%.1fMB magic=%s" % (os.path.exists(glb), sz / 1e6, "ok" if j else "bad"))

    # C2 网格精度
    meshes = j.get("meshes", []) if j else []
    acc = j.get("accessors", []) if j else []
    prims = []
    for m in meshes:
        for p in m.get("primitives", []):
            pa = p.get("attributes", {}).get("POSITION")
            if pa is not None and pa < len(acc):
                prims.append((m.get("name", ""), acc[pa]))
    counts = [x[1].get("count", 0) for x in prims]
    big = max(counts) if counts else 0
    total = sum(counts)
    ok2 = (j is not None and len(j.get("skins", [])) >= 1 and len(meshes) >= 5 and len(j.get("materials", [])) >= 5
           and big >= 15000 and total >= 30000)
    add("C2", "骨架/网格/材质齐全且高模精度", ok2,
        "skins=%d meshes=%d mats=%d maxMesh=%d totalVerts=%d" % (
            len(j.get("skins", [])) if j else 0, len(meshes), len(j.get("materials", [])) if j else 0, big, total))

    # C3 身高（人体网格 base 的最长一条）
    body_top = None
    for name, ac in prims:
        mx = ac.get("max") or []
        if name == "base" and len(mx) >= 2:
            if body_top is None or ac.get("count", 0) > body_top[0]:
                body_top = (ac.get("count", 0), float(mx[1]))
    ok3 = body_top is not None and 1.60 <= body_top[1] <= 1.80
    add("C3", "人体身高 1.60–1.80 m", ok3, "bodyTop=%s" % ("%.3f" % body_top[1] if body_top else "NA"))

    # C4/C5 衣裤贴图
    ct = os.path.join(d, "tex", "casual06_dao.png")
    cs = tex_stats(ct) if os.path.exists(ct) else None
    ok4 = cs is not None and cs["top"][0] >= 0.92 and cs["top"][1] <= 0.03 and cs["top"][2] <= 0.03
    add("C4", "上装纯白去印花(顶半 L≥0.92,sat≤0.03,std≤0.03)", ok4,
        "L=%.3f sat=%.3f std=%.3f" % (cs["top"] if cs else (0, 0, 0)))
    ok5 = cs is not None and 0.58 <= cs["bot"][0] <= 0.82 and cs["bot"][1] <= 0.04 and cs["bot"][2] >= 0.05
    add("C5", "下装浅灰保留织纹(底半 L0.58–0.82,sat≤0.04,std≥0.05)", ok5,
        "L=%.3f sat=%.3f std=%.3f" % (cs["bot"] if cs else (0, 0, 0)))

    # C6 黑发
    hair = None
    td = os.path.join(d, "tex")
    if os.path.isdir(td):
        for f in os.listdir(td):
            if f.startswith("hair_") and f.endswith(".png"):
                hair = os.path.join(td, f); break
    hs = tex_stats(hair) if hair else None
    ok6 = hs is not None and hs["allL"] <= 0.25
    add("C6", "黑发(发贴图平均亮度 ≤0.25)", ok6,
        "%s allL=%s" % (os.path.basename(hair) if hair else "NA", ("%.3f" % hs["allL"]) if hs else "NA"))

    # C7 渲染齐全非空
    import numpy as np
    from PIL import Image
    need = [("v5_front.png", 640, 960), ("v5_34.png", 640, 960), ("v5_side.png", 640, 960),
            ("v5_back.png", 640, 960), ("v5_face.png", 720, 720)]
    bad = []; stds = []
    for fn, mw, mh in need:
        p = os.path.join(d, fn)
        if not os.path.exists(p):
            bad.append(fn + ":missing"); continue
        im = Image.open(p).convert("RGB")
        arr = np.asarray(im).astype(np.float32) / 255.0
        sd = float(arr.std())
        stds.append(sd)
        if im.size[0] < mw or im.size[1] < mh or sd < 0.02:
            bad.append("%s:%s,std=%.3f" % (fn, im.size, sd))
    add("C7", "五张渲染齐全、分辨率达标、非空(std≥0.02)", len(bad) == 0, "std=" + ",".join("%.3f" % s for s in stds) + " bad=" + str(bad))

    # C8 四视图 + 对照图
    p8a = os.path.join(d, "v5_四视图.png"); p8b = os.path.join(d, "对比_少年立绘vs专业版.png")
    ok8 = os.path.exists(p8a) and os.path.exists(p8b)
    dims = []
    if ok8:
        for p in (p8a, p8b):
            im = Image.open(p); dims.append("%dx%d" % im.size)
        w1, h1 = Image.open(p8a).size
        w2, h2 = Image.open(p8b).size
        ok8 = w1 >= 2400 and w2 >= 1800 and h2 >= 900
    add("C8", "四视图拼图(≥2400 宽)+before/after 对照图(≥1800×900)", ok8, ",".join(dims) if dims else "missing")

    # C9 无白边/过曝（前视图纯白像素占比 ≤2%）
    pw = 0.0
    p9 = os.path.join(d, "v5_front.png")
    if os.path.exists(p9):
        arr = np.asarray(Image.open(p9).convert("RGB")).astype(np.float32) / 255.0
        pw = float(((arr[..., 0] >= 250 / 255) & (arr[..., 1] >= 250 / 255) & (arr[..., 2] >= 250 / 255)).mean())
    ok9 = os.path.exists(p9) and pw <= 0.02
    add("C9", "前视图无成片过曝/白边(纯白像素≤2%)", ok9, "pureWhite=%.4f" % pw)

    # C10 无 NaN / 越界
    ok10 = j is not None and all(
        (ac.get("min") is None or all(abs(v) <= 5 and v == v for v in ac["min"])) and
        (ac.get("max") is None or all(abs(v) <= 5 and v == v for v in ac["max"])) for ac in acc)
    tex_nan = all(t["finite"] for t in (cs, hs) if t is not None)
    ok10 = ok10 and tex_nan
    add("C10", "accessor 数值有限且 |v|≤5、贴图无 NaN", ok10, "accessors=%d texFinite=%s" % (len(acc), tex_nan))

    npass = sum(1 for r in res if r[2])
    nfail = len(res) - npass
    if a.json:
        print(json.dumps([{"id": r[0], "name": r[1], "pass": r[2], "detail": r[3]} for r in res], ensure_ascii=False))
    for cid, name, ok, detail in res:
        print("%s %s  %s   %s" % ("PASS" if ok else "FAIL", cid, name, detail))
    print("BOYV5|checks=%d|pass=%d|fail=%d|%s" % (len(res), npass, nfail, "PASS" if nfail == 0 else "FAIL"))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())