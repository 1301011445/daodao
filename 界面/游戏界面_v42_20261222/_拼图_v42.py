# -*- coding: utf-8 -*-
# v4.2 昼夜 + 湖畔 对照拼图
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = os.path.join(HERE, "view")
OUT = os.path.join(HERE, "昼夜对照")
os.makedirs(OUT, exist_ok=True)
FB = r"C:\Windows\Fonts\msyhbd.ttc"; FR = r"C:\Windows\Fonts\msyh.ttc"
def F(p, s): return ImageFont.truetype(p, s)
BG = (12, 16, 26); CARD = (22, 28, 44); GOLD = (255, 214, 140); GREY = (168, 180, 196)
SC = {"晨": (255, 178, 130), "昼": (140, 200, 255), "暮": (244, 130, 92), "夜": (128, 138, 228),
      "晴": (246, 206, 110), "暖": (255, 176, 110), "烈": (255, 140, 80), "阴": (160, 172, 186), "风": (140, 214, 200), "雨": (120, 170, 230), "雪": (214, 232, 250)}

def collage(out_name, title, col1, col2, tiles, cols, tw, th, footer):
    gap = 14; pad = 24; head = 92; cap = 36; foot = 34
    rows = (len(tiles) + cols - 1) // cols
    W = pad * 2 + cols * tw + (cols - 1) * gap
    H = head + rows * (th + cap) + (rows - 1) * gap + foot + 14
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    tf = F(FB, 40)
    while d.textlength(title, font=tf) > W - pad * 2 - 520 and tf.size > 24: tf = F(FB, tf.size - 2)
    d.text((pad, 16), title, font=tf, fill=GOLD)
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

collage("昼夜_乡道四时.png",
        "万象世界 v4.2「昼夜晨暮」",
        "乡道 · 夏 · 四时", "时辰栏：晨/昼/暮/夜/随现实（键盘 U 循环，随现实按真实钟点）",
        [("昼夜_country_summer_clear_dawn.png", "晨（夏）", "晨", "朝霞染天，低日暖橙，露气微凉"),
         ("昼夜_country_summer_clear_day.png", "昼（夏）", "昼", "天光大白，万物分明（原四时天候原样）"),
         ("昼夜_country_summer_clear_dusk.png", "暮（夏）", "暮", "落日在西，紫霞满天，长影铺地"),
         ("昼夜_country_summer_clear_night.png", "夜（夏）", "夜", "深蓝夜幕，星野低垂，月牙挂东，流萤换落瓣")],
        2, 640, 380,
        "昼夜叠在四时 × 天候之上：晨/暮有低日暖橙光斑与暖色云，夜有 700 颗星 + 月牙月晕；夜选烈日/暖阳自动改晴；夜·阴雨雪星月收起、暗云照常")

collage("昼夜_湖畔四景.png",
        "万象世界 v4.2 · 湖畔",
        "新增第 13 景", "静水栈桥 · 荷叶芦苇 · 野鸭远山，四时与昼夜全联动",
        [("昼夜_lake_spring_warm_day.png", "湖畔 · 春 · 暖阳", "暖", "池水初暖，桃花映岸，芦苇轻摇"),
         ("昼夜_lake_summer_sun_day.png", "湖畔 · 夏 · 烈日", "烈", "浓荫蔽日，荷叶田田，野鸭划水"),
         ("昼夜_lake_summer_clear_dusk.png", "湖畔 · 夏 · 暮", "暮", "落日熔金，紫霞入水，远山如黛"),
         ("昼夜_lake_summer_clear_night.png", "湖畔 · 夏 · 夜", "夜", "月下湖面泛银，流萤点点，蛙声在岸")],
        2, 640, 380,
        "湖畔：湖面起伏 + 倒影流光；荷叶/荷花随波轻晃，芦苇随风俯仰（风力越大摆得越开），三只野鸭绕湖划水拖出白痕；冬雪日另有湖畔雪景")

collage("昼夜_万象晨昏.png",
        "万象世界 v4.2 · 昼夜 × 万象",
        "各景晨昏实录", "夜底场景（城镇/异域）也能提亮成白昼；白昼场景入夜见星月",
        [("昼夜_town_summer_clear_day.png", "城镇 · 夏昼", "昼", "夜城提亮成白昼，街市人车如常"),
         ("昼夜_town_autumn_clear_night.png", "城镇 · 秋夜", "夜", "原夜景 + 星月，灯火照旧"),
         ("昼夜_city_summer_clear_dusk.png", "高楼 · 夏暮", "暮", "玻璃幕墙映紫霞，街灯初亮"),
         ("昼夜_city_summer_clear_night.png", "高楼 · 夏夜", "夜", "白昼楼群入夜：深蓝星夜，车流未歇"),
         ("昼夜_temple_spring_clear_dawn.png", "祠堂 · 春晨", "晨", "晨光入祠，檐角染金"),
         ("昼夜_sea_summer_clear_dusk.png", "大海 · 夏暮", "暮", "海上落日，灯塔映霞"),
         ("昼夜_river_spring_rain_night.png", "河流 · 春雨夜", "雨", "夜雨绵绵，雾锁河面"),
         ("昼夜_sky_summer_clear_night.png", "天空 · 夏夜", "夜", "星垂云海，浮岛悬灯")],
        4, 440, 261,
        "昼夜与四时/天候三者叠合：Seasons 定当季基调 → DayNight 叠时辰 → Weather 叠天候；雨隘（起始常夜雨）不受昼夜影响")