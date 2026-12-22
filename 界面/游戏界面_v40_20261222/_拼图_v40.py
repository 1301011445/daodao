# -*- coding: utf-8 -*-
# v4.0 四时对照拼图
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = os.path.join(HERE, "view")
OUT = os.path.join(HERE, "四时对照")
os.makedirs(OUT, exist_ok=True)
FB = r"C:\Windows\Fonts\msyhbd.ttc"
FR = r"C:\Windows\Fonts\msyh.ttc"
def F(path, size): return ImageFont.truetype(path, size)
BG = (14, 18, 24); CARD = (24, 30, 40); GOLD = (255, 214, 140); GREY = (168, 180, 196)
SC = {"春": (122, 196, 110), "夏": (86, 190, 150), "秋": (232, 168, 74), "冬": (150, 190, 232)}

def rounded(im, r):
    mask = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(mask); d.rounded_rectangle([0, 0, im.size[0]-1, im.size[1]-1], radius=r, fill=255)
    return im, mask

def collage(out_name, title, subtitle, col1, col2, tiles, cols, tw, th, footer):
    gap = 14; pad = 24; head = 92; cap = 36; foot = 34
    rows = (len(tiles) + cols - 1) // cols
    W = pad * 2 + cols * tw + (cols - 1) * gap
    H = head + rows * (th + cap) + (rows - 1) * gap + foot + 14
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    # header
    d.text((pad, 16), title, font=F(FB, 40), fill=GOLD)
    f = F(FR, 19); w1 = d.textlength(col1, font=f); w2 = d.textlength(col2, font=f)
    x0 = W - pad - w1 - w2 - 28
    d.text((x0, 30), col1, font=f, fill=GOLD); d.text((x0 + w1 + 28, 30), col2, font=f, fill=GREY)
    d.line([pad, head - 14, W - pad, head - 14], fill=(60, 70, 86), width=1)
    for i, (fn, name, season, note) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = pad + c * (tw + gap); y = head + r * (th + cap + gap)
        # card
        d.rounded_rectangle([x, y, x + tw, y + th + cap], radius=10, fill=CARD)
        p = os.path.join(VIEW, fn)
        src = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
        _, mask = rounded(src, 10)
        im.paste(src, (x, y), mask)
        # caption strip
        cy = y + th
        chip = SC[season]
        f1 = F(FB, 17); wn = d.textlength(name, font=f1)
        d.rounded_rectangle([x + 10, cy + 6, x + 10 + 30, cy + 30], radius=6, fill=chip)
        d.text((x + 25 - d.textlength(season, font=F(FB, 16)) / 2, cy + 5), season, font=F(FB, 16), fill=(20, 24, 30))
        d.text((x + 48, cy + 5), name, font=f1, fill=(240, 244, 250))
        d.text((x + 48 + wn + 12, cy + 8), note, font=F(FR, 15), fill=GREY)
    d.text((pad, H - foot - 4), footer, font=F(FR, 16), fill=GREY)
    path = os.path.join(OUT, out_name); im.save(path, optimize=True)
    print("SAVED", path, im.size, os.path.getsize(path))

# 1) 乡道四季 2x2
collage("四时_乡道四季.png",
        "道 · 万象世界 v4.0「四时之境」",
        "乡道 · 春夏秋冬", "一季一景 · 随节气而变", "默认按真实月份自动换季，也可手动或按 T 切换",
        [("四时_country_spring.png", "乡道", "春", "桃李新绿、花瓣纷飞，田野返青"),
         ("四时_country_summer.png", "乡道", "夏", "浓荫深碧、天色湛蓝，流萤浮空"),
         ("四时_country_autumn.png", "乡道", "秋", "红枫金叶、田野染金，落叶簌簌"),
         ("四时_country_winter.png", "乡道", "冬", "雪覆屋瓦、地白枝疏，常绿戴雪飞雪漫天")],
        2, 640, 380,
        "季节栏：春 / 夏 / 秋 / 冬 / 随节气 ｜ 键盘 T 循环换季 ｜ 树木随风轻摆、天光水色同步渐变")

# 2) 全场景四季巡礼 4x4
T = [
    ("四时_mountain_spring.png", "山川", "春", "新绿漫坡、云雾缭绕"),
    ("四时_mountain_autumn.png", "山川", "秋", "红枫金坡、落叶满谷"),
    ("四时_mountain_winter.png", "山川", "冬", "雪峰素裹、地白树疏"),
    ("四时_temple_spring.png", "祠堂", "春", "桃映古刹、嫩绿满庭"),
    ("四时_temple_autumn.png", "祠堂", "秋", "金叶铺庭、古木染秋"),
    ("四时_temple_winter.png", "祠堂", "冬", "雪落檐角、常绿戴雪"),
    ("四时_school_summer.png", "学校", "夏", "浓荫操场、蓝天白云"),
    ("四时_school_winter.png", "学校", "冬", "雪盖跑道、场地一白"),
    ("四时_stream_winter.png", "溪流", "冬", "冰水映雪、石上覆白"),
    ("四时_river_autumn.png", "河流", "秋", "金岸归舟、芦花泛黄"),
    ("四时_sea_winter.png", "大海", "冬", "白滩冰浪、椰影挂雪"),
    ("四时_sky_spring.png", "天空", "春", "浮岛花雨、彩虹横空"),
    ("四时_town_summer.png", "城镇", "夏", "绿荫长街、夏夜微风"),
    ("四时_town_winter.png", "城镇", "冬", "雪巷夜色、檐下飞雪"),
    ("四时_exotic_winter.png", "异域", "冬", "紫夜飞琼、晶林映雪"),
    ("四时_city_winter.png", "高楼", "冬", "夜雪微斑、街灯映寒"),
]
collage("四时_万景巡礼.png",
        "万象世界 v4.0 · 四时万景",
        "11 个场景 · 四季换装", "天光 / 雾 / 光 / 水 / 树 / 地 / 飞物 全联动", "未列入的雨隘保留夜雨基调；按 T 或点季节栏可在任意场景即时换季",
        T, 4, 440, 261,
        "同一套四时规则覆盖 乡道/山川/祠堂/学校/溪流/河流/大海/天空/城镇/高楼/异域 共 11 景，切换场景时自动沿用当前季节")