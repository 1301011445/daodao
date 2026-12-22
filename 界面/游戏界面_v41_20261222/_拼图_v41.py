# -*- coding: utf-8 -*-
# v4.1 天候对照拼图
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = os.path.join(HERE, "view")
OUT = os.path.join(HERE, "天候对照")
os.makedirs(OUT, exist_ok=True)
FB = r"C:\Windows\Fonts\msyhbd.ttc"; FR = r"C:\Windows\Fonts\msyh.ttc"
def F(p, s): return ImageFont.truetype(p, s)
BG = (14, 18, 24); CARD = (24, 30, 40); GOLD = (255, 214, 140); GREY = (168, 180, 196)
SC = {"晴": (246, 206, 110), "暖": (255, 176, 110), "烈": (255, 140, 80), "阴": (160, 172, 186), "风": (140, 214, 200), "雨": (120, 170, 230), "雪": (214, 232, 250)}

def collage(out_name, title, col1, col2, tiles, cols, tw, th, footer):
    gap = 14; pad = 24; head = 92; cap = 36; foot = 34
    rows = (len(tiles) + cols - 1) // cols
    W = pad * 2 + cols * tw + (cols - 1) * gap
    H = head + rows * (th + cap) + (rows - 1) * gap + foot + 14
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((pad, 16), title, font=F(FB, 40), fill=GOLD)
    f = F(FR, 19); w1 = d.textlength(col1, font=f); w2 = d.textlength(col2, font=f)
    x0 = W - pad - w1 - w2 - 28
    d.text((x0, 30), col1, font=f, fill=GOLD); d.text((x0 + w1 + 28, 30), col2, font=f, fill=GREY)
    d.line([pad, head - 14, W - pad, head - 14], fill=(60, 70, 86), width=1)
    for i, (fn, name, chip, note) in enumerate(tiles):
        r, c = divmod(i, cols)
        x = pad + c * (tw + gap); y = head + r * (th + cap + gap)
        d.rounded_rectangle([x, y, x + tw, y + th + cap], radius=10, fill=CARD)
        src = Image.open(os.path.join(VIEW, fn)).convert("RGB").resize((tw, th), Image.LANCZOS)
        mask = Image.new("L", (tw, th), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, tw - 1, th - 1], radius=10, fill=255)
        im.paste(src, (x, y), mask)
        cy = y + th
        col = SC.get(chip[0], GOLD)
        f1 = F(FB, 17); wn = d.textlength(name, font=f1)
        cw = max(30, int(d.textlength(chip, font=F(FB, 15))) + 14)
        d.rounded_rectangle([x + 10, cy + 6, x + 10 + cw, cy + 30], radius=6, fill=col)
        d.text((x + 10 + cw / 2 - d.textlength(chip, font=F(FB, 15)) / 2, cy + 6), chip, font=F(FB, 15), fill=(20, 24, 30))
        d.text((x + 10 + cw + 8, cy + 5), name, font=f1, fill=(240, 244, 250))
        d.text((x + 10 + cw + 8 + wn + 12, cy + 8), note, font=F(FR, 15), fill=GREY)
    d.text((pad, H - foot - 4), footer, font=F(FR, 16), fill=GREY)
    path = os.path.join(OUT, out_name); im.save(path, optimize=True)
    print("SAVED", path, im.size, os.path.getsize(path))

collage("天候_乡道七候.png",
        "道 · 万象世界 v4.1「四时天候」",
        "乡道 · 一景七候", "天候栏：晴 / 暖阳 / 烈日 / 阴 / 风 / 雨 / 雪 / 随天时（键盘 Y 循环）",
        [("天候_country_summer_clear.png", "晴（夏）", "晴", "天朗气清，薄云缓走，流萤浮空"),
         ("天候_country_spring_warm.png", "暖阳（春）", "暖", "暖阳斜照，金辉柔铺，桃李初绽"),
         ("天候_country_summer_sun.png", "烈日（夏）", "烈", "骄阳当空，光斑炽亮，天色湛蓝"),
         ("天候_country_summer_overcast.png", "阴（夏）", "阴", "阴云压顶，天色铅灰，日隐光沉"),
         ("天候_country_summer_wind.png", "风（夏）", "风", "大风起兮，树摇云走，绿叶横飞"),
         ("天候_country_summer_rain.png", "雨（夏）", "雨", "雨丝斜落，云层低垂，长街湿暗"),
         ("天候_country_winter_snow.png", "雪（冬）", "雪", "雪片纷纷，天地一白，枝头覆雪"),
         ("天候_country_autumn_wind.png", "秋风（秋）", "风", "金风送爽，赤叶横飞，云奔如马")],
        4, 640, 380,
        "天候叠在四时之上：天光/雾/光/水/飞物/树摆全联动；风天树摆 ±0.06rad、云速 ×6.5；阴/雨/雪压顶云 16 团；雨丝 520 条、雪片 420 枚绕相机循环")

collage("天候_万象八景.png",
        "万象世界 v4.1 · 天候 × 万象",
        "各景天候实录 · 11 景通用", "随天时：春·暖阳 / 夏·烈日 / 秋·晴 / 冬·雪",
        [("天候_temple_spring_rain.png", "祠堂 · 春雨", "雨", "雨打檐铃，青石生凉"),
         ("天候_sea_summer_sun.png", "大海 · 夏烈日", "烈", "碧海骄阳，帆影白云"),
         ("天候_town_summer_rain.png", "城镇 · 夏雨", "雨", "雨落长街，行人撑伞"),
         ("天候_city_winter_snow.png", "高楼 · 冬雪", "雪", "雪落楼群，街面斑白"),
         ("天候_mountain_autumn_wind.png", "山川 · 秋风", "风", "云奔峰顶，红叶横飞"),
         ("天候_school_spring_overcast.png", "学校 · 春阴", "阴", "阴天操场，天色沉静"),
         ("天候_river_autumn_rain.png", "河流 · 秋雨", "雨", "秋雨绵绵，河面生烟"),
         ("天候_sky_summer_sun.png", "天空 · 夏烈日", "烈", "云海骄阳，虹挂浮岛")],
        4, 440, 261,
        "夜景（城镇 / 异域）遇阴雨雪自动换暗云、不出太阳；雨隘（起始夜雨）天候特效全部关闭，保持原夜雨")