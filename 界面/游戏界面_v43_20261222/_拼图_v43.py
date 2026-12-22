# -*- coding: utf-8 -*-
# v4.3 实时生态 + 形象随生态 对照拼图
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
VIEW = os.path.join(HERE, "view")
OUT = os.path.join(HERE, "生态对照")
os.makedirs(OUT, exist_ok=True)
FB = r"C:\Windows\Fonts\msyhbd.ttc"; FR = r"C:\Windows\Fonts\msyh.ttc"
def F(p, s): return ImageFont.truetype(p, s)
BG = (12, 16, 26); CARD = (22, 28, 44); GOLD = (255, 214, 140); GREY = (168, 180, 196)
SC = {"晨": (255, 178, 130), "昼": (140, 200, 255), "暮": (244, 130, 92), "夜": (128, 138, 228),
      "晴": (246, 206, 110), "暖": (255, 176, 110), "烈": (255, 140, 80), "阴": (160, 172, 186), "风": (140, 214, 200), "雨": (120, 170, 230), "雪": (214, 232, 250)}

def collage(out_name, title, col1, col2, tiles, cols, tw, th, footer):
    gap = 14; pad = 24; head = 92; cap = 36; foot = 52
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
    d.text((pad, H - foot), footer, font=F(FR, 16), fill=GREY)
    path = os.path.join(OUT, out_name); im.save(path, optimize=True)
    print("SAVED", path, im.size, os.path.getsize(path))

collage("生态_形象随生态.png",
        "万象世界 v4.3 · 形象随生态",
        "随身四物：伞 / 围巾 / 草帽 / 提灯", "随现实天候 · 季节 · 温度 · 时辰自动增减",
        [("生态_country_winter_snow_day.png", "乡道 · 冬雪白昼 · 0℃", "雪", "朱红油纸伞 + 红围巾（冬/≤8℃）"),
         ("生态_country_summer_rain_day.png", "乡道 · 夏雨白昼 · 26℃", "雨", "青绿油纸伞（雨青雪朱），草帽收"),
         ("生态_lake_summer_sun_day.png", "湖畔 · 夏烈日 · 31℃", "烈", "草帽遮阳（夏·昼·晴暖烈日）"),
         ("生态_lake_winter_snow_dusk.png", "湖畔 · 冬雪暮 · -1℃", "暮", "朱红伞 + 围巾 + 提灯（点光源暖光）")],
        2, 640, 380,
        "EcoLook：雨雪撑伞、冬寒（冬天或实测≤8℃）围巾、夏日白昼草帽、暮夜提灯；雨隘常年夜雨也撑伞提灯。2D 立绘 / 3D 模型（V 切换）都跟人走，夜灯会轻摆")

collage("生态_实时生态万象.png",
        "万象世界 v4.3 · 实时生态 × 十三景",
        "现实钟点/日出日落/天气驱动", "点顶栏「梅州 · …」实时条或按 I 开关同步",
        [("生态_town_autumn_clear_night.png", "城镇 · 秋夜 · 12℃", "夜", "暮夜提灯，灯随人走照亮街面"),
         ("生态_city_summer_rain_dusk.png", "高楼 · 夏雨暮 · 24℃", "雨", "撑伞 + 提灯：雨丝里一盏暖灯"),
         ("生态_country_spring_clear_dawn.png", "乡道 · 春晨 · 6:30", "晨", "按真实日出定晨：日出 06:55"),
         ("生态_lake_summer_clear_night.png", "湖畔 · 夏夜 · 21:00", "夜", "星月 + 流萤 + 提灯"),
         ("生态_rain_winter_clear_night.png", "雨隘 · 冬夜 · 8℃", "雨", "常夜雨撑伞，提灯照牌坊"),
         ("生态_lake_spring_warm_day.png", "湖畔 · 春昼 · 12:00", "暖", "无配件干扰：原生态四时湖畔")],
        3, 440, 261,
        "Live：Open-Meteo 实况（天气码→晴/暖阳/烈日/阴/风/雨/雪，风力加大→云走草摆更快，实测≤1℃的雨转雪）+ NOAA 本地算日出日落；离线自动退本地估算，不卡游戏")