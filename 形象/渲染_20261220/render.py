# -*- coding: utf-8 -*-
"""道 · 万象世界 角色设定集渲染（2026-12-20 形象+动作优化轮）
产出：
  out/设定集_新立绘三帧影棚.png   2560×1440  三张高清重绘立绘的影棚/展台/三点光风格设定集页
  out/走路循环分解_设定集.png     2560×1560  sp13、sp8 各 8 帧走路分解（含相位标注与判据读数）
  out/走路循环_影棚预览.mp4 / .gif            双角色并排循环走路预览（90ms/帧）
素材：新立绘高分辨率源（sp13/sp8 抠底图、sp12 v70 修锯齿源）；走路帧取 src/_apk/assets。
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = "/home/user/道"
OUT = os.path.join(ROOT, "形象/渲染_20261220/out")
FR = os.path.join(ROOT, "形象/渲染_20261220/frames")
os.makedirs(OUT, exist_ok=True); os.makedirs(FR, exist_ok=True)
SER_B = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
SER_M = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Medium.ttc"
SANS_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
SANS_M = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
SANS_L = "/usr/share/fonts/opentype/noto/NotoSansCJK-Light.ttc"
GOLD = (201, 168, 106); GOLD_DIM = (150, 126, 82); TEXT = (232, 232, 226); SUB = (160, 166, 178)

def F(path, size): return ImageFont.truetype(path, size)

def bg_studio(W, H, horizon=None, glow=(0.5, 0.42), accent=(70, 92, 128)):
    """渐变棚景 + 顶部柔光 + 地面"""
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([15, 17, 23]); bot = np.array([27, 31, 41])
    img = top[None, None, :] + (bot - top)[None, None, :] * y[:, :, None]
    img = np.repeat(img, W, axis=1).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    cx, cy = glow[0] * W, glow[1] * H
    r = np.sqrt(((xx - cx) / (W * 0.55)) ** 2 + ((yy - cy) / (H * 0.55)) ** 2)
    spot = np.clip(1 - r, 0, 1) ** 2.2
    for k in range(3): img[..., k] += spot * accent[k] * 0.55
    if horizon:
        f = np.zeros((H, 1, 1)); hz = int(horizon * H)
        base = np.array([10, 11, 15], float); sheen = np.array([22, 26, 36], float)
        for yy2 in range(hz, H):
            t = (yy2 - hz) / max(1, H - hz)
            img[yy2, :, :] = base + (sheen - base) * (1 - t) ** 6 * 0.9 + (img[yy2, :, :] - base) * 0.10
        # 地平线亮边
        img[hz - 1:hz + 1, :, :] += np.array([60, 54, 40])
    return np.clip(img, 0, 255).astype(np.uint8)

def add_grain(img, amt=3.0, seed=7):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amt, img.shape[:2] + (1,))
    return np.clip(img.astype(np.float32) + n, 0, 255).astype(np.uint8)

def radial_glow_layer(W, H, cx, cy, rx, ry, color, strength=90):
    layer = np.zeros((H, W, 4), np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
    a = np.clip(1 - d, 0, 1) ** 1.8 * strength
    layer[..., 0], layer[..., 1], layer[..., 2] = color
    layer[..., 3] = a
    return Image.fromarray(layer.astype(np.uint8), "RGBA")

def rim_light(rgba, accent=(170, 215, 255)):
    """给立绘加冷色轮廓光晕：alpha 外扩模糊染色，叠在身后"""
    a = rgba.split()[3]
    halo = Image.new("RGBA", rgba.size, accent + (0,))
    halo.putalpha(a.filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.55)))
    return halo

def fit_h(rgba, h):
    return rgba.resize((max(1, round(rgba.width * h / rgba.height)), h), Image.LANCZOS)

def contact_shadow(W, h=26, alpha=150, blur=14):
    im = Image.new("L", (W, h * 2), 0)
    d = ImageDraw.Draw(im); d.ellipse((10, h // 2, W - 10, h // 2 + h), fill=alpha)
    return im.filter(ImageFilter.GaussianBlur(blur))

def gold_rule(d, x0, y, x1, c=GOLD, w=2):
    d.line((x0, y, x1, y), fill=c, width=w)
    for xx in (x0, x1):
        d.polygon([(xx, y - 6), (xx + 6, y), (xx, y + 6), (xx - 6, y)], fill=c)

# ---------------------------------------------------------------- 1) 设定集主图
def render_poster():
    W, H = 2560, 1440
    horizon = 0.735
    bg = bg_studio(W, H, horizon=horizon, glow=(0.5, 0.36), accent=(64, 86, 122))
    canvas = Image.fromarray(bg).convert("RGBA")
    # 背景大柔光（角色身后）
    canvas.alpha_composite(radial_glow_layer(W, H, 520, 600, 620, 640, (90, 140, 190), 46))
    canvas.alpha_composite(radial_glow_layer(W, H, 1280, 580, 660, 660, (120, 140, 170), 40))
    canvas.alpha_composite(radial_glow_layer(W, H, 2040, 600, 620, 640, (90, 150, 170), 46))
    d = ImageDraw.Draw(canvas)
    # 顶部标题
    d.text((96, 58), "道 · DAO", font=F(SANS_M, 28), fill=GOLD)
    d.text((W // 2 - 330, 40), "万象世界 · 角色设定集", font=F(SER_B, 74), fill=TEXT)
    d.text((W - 96 - 520, 78), "形象优化轮 · 2026-12-20 · 影棚渲染", font=F(SANS_L, 30), fill=SUB)
    gold_rule(d, 96, 148, W - 96)
    # 三条光柱
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(beam)
    chars = [
        dict(x=520, name="青衫少女", sub="sp13 · 「道」少女默认形", tag="高清重绘 · 参考原立绘", src="/tmp/newlook/sp13_cut.png",
             met="1086×2172 源 → 192×384 · 体高 362 · 清晰度 33.1", accent=(120, 190, 200)),
        dict(x=1280, name="白衫少年", sub="sp12 · 「道」少年默认形", tag="v70 高清重制 · 肩袖锯齿修补", src=ROOT + "/形象/立绘_少年_20261220/after/少年_站姿_v70_修锯齿.png",
             met="1256×1877 源 → 192×384 · 体高 362 · 清晰度 29.5", accent=(170, 180, 200)),
        dict(x=2040, name="银发剑客", sub="sp8 · 古风剑客", tag="高清重绘 · 参考原立绘", src="/tmp/newlook/sp8_cut.png",
             met="1086×2172 源 → 192×384 · 体高 362 · 清晰度 38.6", accent=(120, 175, 210)),
    ]
    for c in chars:
        cx = c["x"]
        poly = [(cx - 60, 150), (cx + 60, 150), (cx + 400, int(H * horizon) + 6), (cx - 400, int(H * horizon) + 6)]
        bd.polygon(poly, fill=c["accent"] + (22,))
    beam = beam.filter(ImageFilter.GaussianBlur(22)); canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas)
    # 展台
    for c in chars:
        cx = c["x"]; py = int(H * horizon) + 26
        sh = contact_shadow(440, 30, 190, 16); canvas.paste((0, 0, 0), (cx - 220, py - 34), sh)
        d = ImageDraw.Draw(canvas)
        d.ellipse((cx - 225, py - 34, cx + 225, py + 52), fill=(22, 25, 34, 235), outline=(70, 76, 92), width=2)
        d.ellipse((cx - 178, py - 20, cx + 178, py + 34), fill=(30, 35, 48, 255), outline=GOLD_DIM, width=2)
        d.arc((cx - 178, py - 20, cx + 178, py + 34), 200, 340, fill=c["accent"] + (255,), width=3)
        # 角色
        im = Image.open(c["src"]).convert("RGBA")
        bb = im.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox(); im = im.crop(bb)
        hfig = 800 if c["name"] != "银发剑客" else 780
        fig = fit_h(im, hfig)
        # 轻微调色（对比+饱和）
        rgb = ImageEnhance.Color(fig.convert("RGB")).enhance(1.06); fig = Image.merge("RGBA", (*rgb.split(), fig.split()[3]))
        halo = rim_light(fig, accent=(150, 200, 240)); canvas.alpha_composite(halo, (cx - fig.width // 2, py + 22 - hfig - 8))
        canvas.alpha_composite(fig, (cx - fig.width // 2, py + 22 - hfig))
        d = ImageDraw.Draw(canvas)
        # 名签
        d.text((cx - 92, py + 78), c["name"], font=F(SER_B, 44), fill=TEXT)
        d.text((cx - 150, py + 138), c["sub"], font=F(SANS_L, 25), fill=GOLD)
        d.text((cx - 150, py + 176), c["tag"], font=F(SANS_L, 22), fill=SUB)
        d.text((cx - 172, py + 210), c["met"], font=F(SANS_L, 21), fill=SUB)
    # 底栏
    gold_rule(d, 96, H - 96, W - 96, GOLD_DIM, 1)
    d.text((96, H - 76), "立绘体检 LOOK 14/14 PASS   ·   走路循环 ACT 6/14 PASS   ·   3× 超采样合成   ·   渐变棚景 / 冷色轮廓光 / 展台 / 接触阴影", font=F(SANS_L, 25), fill=SUB)
    d.text((W - 96 - 240, H - 76), "道 · 2026-12-20", font=F(SANS_M, 25), fill=GOLD)
    out = add_grain(np.asarray(canvas.convert("RGB")), 2.2)
    p = os.path.join(OUT, "设定集_新立绘三帧影棚.png"); Image.fromarray(out).save(p); print("saved", p)

# ---------------------------------------------------------------- 2) 走路分解设定集
PHASES = ["接触", "下沉", "支撑过渡", "前伸", "换边接触", "下沉", "支撑过渡", "前伸"]
def render_walk_sheet():
    W, H = 2560, 1560
    bg = bg_studio(W, H, glow=(0.5, 0.3), accent=(56, 76, 106))
    canvas = Image.fromarray(bg).convert("RGBA"); d = ImageDraw.Draw(canvas)
    d.text((96, 56), "道 · DAO", font=F(SANS_M, 28), fill=GOLD)
    d.text((W // 2 - 380, 40), "动作设定 · 走路循环分解（8 帧）", font=F(SER_B, 70), fill=TEXT)
    d.text((W - 96 - 500, 76), "动作域走路判据 v1.0 · G1–G8 全过", font=F(SANS_L, 30), fill=SUB)
    gold_rule(d, 96, 146, W - 96)
    rows = [
        dict(sp=13, name="青衫少女", sub="sp13 · 「道」少女默认形", met="邻差 14.66–35.08|节奏比 2.39|接缝 0.58×|近帧对 9.38|心摆 7.64%|摆幅 18.23%", accent=(120, 190, 200), phases=["接触", "下沉", "支撑过渡", "前伸", "换边接触", "下沉", "支撑过渡", "前伸"]),
        dict(sp=8, name="银发剑客", sub="sp8 · 古风剑客", met="邻差 15.15–38.22|节奏比 2.52|接缝 1.42×|近帧对 11.91|心摆 14.91%|摆幅 23.44%", accent=(120, 175, 210), phases=["接触", "下沉", "支撑过渡", "换边接触", "前伸", "下沉", "支撑过渡", "前伸"]),
    ]
    top = 190
    rowh = 650
    for r, row in enumerate(rows):
        y0 = top + r * rowh
        d.rounded_rectangle((96, y0, W - 96, y0 + 596), radius=18, fill=(20, 23, 31, 190), outline=(52, 58, 72), width=2)
        # 左侧文字块
        d.rectangle((96, y0, 104, y0 + 596), fill=row["accent"] + (255,))
        d.text((136, y0 + 40), row["name"], font=F(SER_B, 52), fill=TEXT)
        d.text((138, y0 + 118), row["sub"], font=F(SANS_L, 27), fill=GOLD)
        d.text((138, y0 + 176), "8 帧循环 · 12fps · 90ms/帧", font=F(SANS_L, 24), fill=SUB)
        mets = [m.strip() for m in row["met"].split("|") if m.strip()]
        for i, m in enumerate(mets):
            d.text((138, y0 + 224 + i * 33), m, font=F(SANS_L, 22), fill=TEXT if i % 2 == 0 else SUB)
        d.text((138, y0 + 440), "ACT|species=1|pass=1|fail=0|PASS", font=F(SANS_M, 23), fill=(126, 214, 150))
        d.text((138, y0 + 484), "顺序：1 2 3 4 5 6 7 8" + ("（4↔5 重排）" if row["sp"] == 8 else ""), font=F(SANS_L, 21), fill=SUB)
        d.text((138, y0 + 524), "规格：192×384 · 体高 342 · 底线 373", font=F(SANS_L, 21), fill=SUB)
        # 8 帧
        x0 = 520; fh = 452; fw = 226; gap = 11
        for i in range(8):
            fr = Image.open(os.path.join(ROOT, "src/_apk/assets/walk8_%d_%d.png" % (row["sp"], i + 1))).convert("RGBA")
            s = fh / 384.0; fr2 = fr.resize((round(192 * s), fh), Image.LANCZOS)
            cx = x0 + i * (fw + gap); cy = y0 + 26
            # 卡片底
            d.rounded_rectangle((cx, cy + 22, cx + fw, cy + fh + 46), radius=12, fill=(28, 32, 43, 255), outline=(58, 64, 80), width=1)
            # 地面接触阴影
            sh = contact_shadow(fw - 30, 16, 150, 8); canvas.paste((0, 0, 0), (cx + 15, cy + fh + 16), sh)
            canvas.alpha_composite(fr2, (cx + (fw - fr2.width) // 2, cy + 6))
            d = ImageDraw.Draw(canvas)
            d.text((cx + 12, cy + 30), "%02d" % (i + 1), font=F(SANS_B, 24), fill=row["accent"])
            d.text((cx + 12, cy + fh + 24), row["phases"][i], font=F(SANS_M, 21), fill=TEXT)
            # 底部帧差条（与下一帧差）
            adj = getattr(render_walk_sheet, "_adj", None)
        # 连接箭头
        for i in range(7):
            ax = x0 + i * (fw + gap) + fw + 1; ay = y0 + 26 + fh // 2
            d.polygon([(ax, ay - 7), (ax + 11, ay), (ax, ay + 7)], fill=GOLD_DIM)
    gold_rule(d, 96, H - 96, W - 96, GOLD_DIM, 1)
    d.text((96, H - 74), "ACT|species=14|pass=6|fail=8|missing=[11]|FAIL   （通过：sp0 sp1 sp8 sp10 sp12 sp13）   ·   剩余：sp11 缺帧；sp2–7、sp9 重复帧 ·   影棚暗底合成", font=F(SANS_L, 25), fill=SUB)
    out = add_grain(np.asarray(canvas.convert("RGB")), 2.2)
    p = os.path.join(OUT, "走路循环分解_设定集.png"); Image.fromarray(out).save(p); print("saved", p)

# ---------------------------------------------------------------- 3) 循环预览视频帧
def render_video():
    W, H = 1280, 720
    base = bg_studio(W, H, horizon=0.80, glow=(0.5, 0.32), accent=(60, 82, 116))
    pairs = [(13, "青衫少女  sp13", (120, 190, 200)), (8, "银发剑客  sp8", (120, 175, 210))]
    frames = []
    for k in range(8 * 5):  # 5 圈
        i = k % 8
        canvas = Image.fromarray(base).convert("RGBA")
        d = ImageDraw.Draw(canvas)
        d.text((60, 40), "万象世界 · 走路循环", font=F(SER_B, 46), fill=TEXT)
        d.text((W - 60 - 300, 54), "影棚渲染 · 8 帧循环 · 90ms/帧", font=F(SANS_L, 22), fill=SUB)
        d.line((60, 112, W - 60, 112), fill=GOLD_DIM, width=2)
        for c, (sp, nm, acc) in enumerate(pairs):
            cx = 360 + c * 560; py = 606
            canvas.alpha_composite(radial_glow_layer(W, H, cx, py - 190, 240, 250, acc, 34)); d = ImageDraw.Draw(canvas)
            sh = contact_shadow(230, 18, 180, 10); canvas.paste((0, 0, 0), (cx - 115, py - 16), sh); d = ImageDraw.Draw(canvas)
            d.ellipse((cx - 116, py - 18, cx + 116, py + 30), fill=(22, 25, 34, 235), outline=(70, 76, 92), width=2)
            d.ellipse((cx - 92, py - 10, cx + 92, py + 20), fill=(30, 35, 48, 255), outline=GOLD_DIM, width=1)
            fr = Image.open(os.path.join(ROOT, "src/_apk/assets/walk8_%d_%d.png" % (sp, i + 1))).convert("RGBA")
            hfig = 420; fr2 = fr.resize((round(192 * hfig / 384), hfig), Image.LANCZOS)
            canvas.alpha_composite(fr2, (cx - fr2.width // 2, py + 8 - hfig))
            d = ImageDraw.Draw(canvas)
            d.text((cx - 140, py + 44), nm, font=F(SER_B, 30), fill=TEXT)
            # 帧点
            for j in range(8):
                col = acc if j == i else (70, 76, 92)
                d.ellipse((cx - 68 + j * 18, py + 92, cx - 58 + j * 18, py + 102), fill=col)
        frames.append(canvas.convert("RGB"))
    for k, f in enumerate(frames):
        f.save(os.path.join(FR, "f%03d.png" % k))
    # gif（局部调色板）
    frames[0].save(os.path.join(OUT, "走路循环_影棚预览.gif"), save_all=True, append_images=frames[1:], duration=90, loop=0, optimize=False)
    print("frames", len(frames))

if __name__ == "__main__":
    render_poster(); render_walk_sheet(); render_video()
