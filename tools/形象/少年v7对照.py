# 程序版本：v1.0 | 2026-12-31 | 少年 v7 皮肤对照与指标：拼四视图/前后对照图，计算面部/主视觉皮肤亮度·饱和·微纹理·高光指标
import os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

V6 = r"F:\Daodao\形象\少年v6_20261231"
V7 = r"F:\Daodao\形象\少年v7_20261231"


def skin_stats(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255.0
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    mx = a.max(-1); mn = a.min(-1)
    L = 0.2126 * R + 0.7152 * G + 0.0722 * B
    skin = (R > G + 0.02) & (G > B) & (R > 0.3) & (L > 0.25) & (L < 0.95)
    gy, gx = np.gradient(L)
    lap = np.abs(4 * L[1:-1, 1:-1] - L[:-2, 1:-1] - L[2:, 1:-1] - L[1:-1, :-2] - L[1:-1, 2:])
    ms = skin[1:-1, 1:-1]
    sat = (mx - mn) / (mx + 1e-6)
    return {
        "size": list(im.size),
        "skin_frac": round(float(skin.mean()), 5),
        "Lmean": round(float(L[skin].mean()), 5),
        "Lstd": round(float(L[skin].std()), 5),
        "lap": round(float(lap[ms].mean()), 6),
        "grad": round(float(np.hypot(gx, gy)[1:-1, 1:-1][ms].mean()), 6),
        "sat": round(float(sat[skin].mean()), 5),
        "RminusB": round(float(R[skin].mean() - B[skin].mean()), 5),
        "clip94": round(float((mx[skin] > 0.94).mean()), 6),
        "finite": bool(np.isfinite(a).all()),
    }


def main():
    metrics = {
        "face_v6": skin_stats(os.path.join(V6, "v6_face.png")),
        "face_v7": skin_stats(os.path.join(V7, "v7_face.png")),
        "hero_v6": skin_stats(os.path.join(V6, "v6_hero.png")),
        "hero_v7": skin_stats(os.path.join(V7, "v7_hero.png")),
    }
    for k in ("face", "hero"):
        a = metrics[k + "_v6"]; b = metrics[k + "_v7"]
        metrics[k + "_delta"] = {
            "L_rel": round(b["Lmean"] / a["Lmean"] - 1, 4),
            "sat_abs": round(b["sat"] - a["sat"], 4),
            "lap_rel": round(b["lap"] / a["lap"] - 1, 4),
            "RminusB_abs": round(b["RminusB"] - a["RminusB"], 4),
        }
    json.dump(metrics, open(os.path.join(V7, "v7_皮肤指标.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps(metrics, ensure_ascii=False, indent=1))

    # 四视图 3200x1200
    names = ["v7_front.png", "v7_34.png", "v7_side.png", "v7_back.png"]
    sheet = Image.new("RGB", (3200, 1200), (60, 66, 76))
    for i, n in enumerate(names):
        sheet.paste(Image.open(os.path.join(V7, n)).convert("RGB"), (i * 800, 0))
    sheet.save(os.path.join(V7, "v7_四视图.png"))

    # 前后对照：上排面部特写 760，下排 hero 600x800
    W = 1600; H = 1770
    canvas = Image.new("RGB", (W, H), (30, 33, 39))
    d = ImageDraw.Draw(canvas)
    try:
        f_big = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 34)
        f_mid = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 26)
        f_small = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 21)
    except Exception:
        f_big = f_mid = f_small = ImageFont.load_default()
    d.text((28, 16), "道·少年 皮肤材质写实升级：v6（默认） → v7（毛孔/粗糙度/清漆/对比/血色/SSS）", font=f_big, fill=(238, 238, 238))
    d.text((24, 78), "v6 皮肤（Pore 0.20 · Rough 0.45 · Clearcoat 0.10）", font=f_mid, fill=(255, 210, 150))
    d.text((816, 78), "v7 皮肤（Pore 0.85 · Rough 0.55 · Clearcoat 0.015 · 次表面 0.30）", font=f_mid, fill=(150, 225, 255))
    fa = Image.open(os.path.join(V6, "v6_face.png")).convert("RGB").resize((760, 760), Image.LANCZOS)
    fb = Image.open(os.path.join(V7, "v7_face.png")).convert("RGB").resize((760, 760), Image.LANCZOS)
    canvas.paste(fa, (24, 122)); canvas.paste(fb, (816, 122))
    d.text((24, 900), "v6 主视觉（900x1200）", font=f_mid, fill=(255, 210, 150))
    d.text((816, 900), "v7 主视觉（900x1200）", font=f_mid, fill=(150, 225, 255))
    ha = Image.open(os.path.join(V6, "v6_hero.png")).convert("RGB").resize((600, 800), Image.LANCZOS)
    hb = Image.open(os.path.join(V7, "v7_hero.png")).convert("RGB").resize((600, 800), Image.LANCZOS)
    canvas.paste(ha, (100, 940)); canvas.paste(hb, (900, 940))
    fm = metrics["face_v6"]; fn = metrics["face_v7"]; dm = metrics["face_delta"]
    line = "面部肤色：亮度 %.3f→%.3f（%+.1f%%）｜饱和 %.3f→%.3f｜R-B %.3f→%.3f｜微纹理 lap %.5f→%.5f（%+.1f%%）｜>0.94 高光 %.4f→%.4f" % (
        fm["Lmean"], fn["Lmean"], dm["L_rel"] * 100, fm["sat"], fn["sat"], fm["RminusB"], fn["RminusB"],
        fm["lap"], fn["lap"], dm["lap_rel"] * 100, fm["clip94"], fn["clip94"])
    d.text((24, 1742), line[:118], font=f_small, fill=(210, 214, 220))
    canvas.save(os.path.join(V7, "对比_v6_vs_v7_皮肤.png"))


if __name__ == "__main__":
    main()
