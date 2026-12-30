# -*- coding: utf-8 -*-
"""把 14 个形象的 --dump 自渲染图拼成一张形象总览"""
import os
from PIL import Image, ImageDraw, ImageFont

F = r'F:\Daodao'
FONT = r'C:\Windows\Fonts\msyh.ttc'
f_big = ImageFont.truetype(FONT, 24)
f_small = ImageFont.truetype(FONT, 18)

WHO = ['橘猫少年', '白兔少女', '狐狸少女', '熊猫少女', '恐龙少女', '企鹅少年', '蓝发少女', '黑发少年',
       '银发剑客', '魔法师少女', '古风少女', '机械少年', '白衫少年', '青衫少女']

CELL = (250, 240)
COLS = 7
PAD = 12
TITLE = 52
W = COLS * (CELL[0] + PAD) + PAD
H = TITLE + 2 * (CELL[1] + PAD) + PAD
img = Image.new('RGB', (W, H), (250, 247, 240))
d = ImageDraw.Draw(img)
d.text((PAD, 12), '道 · 14 个形象（--dump 自渲染，编号 sp0–sp13）', fill=(30, 40, 60), font=f_big)

for i in range(14):
    r, c = divmod(i, COLS)
    x = PAD + c * (CELL[0] + PAD)
    y = TITLE + r * (CELL[1] + PAD)
    p = os.path.join(F, 'selfcheck_face_%d.png' % i)
    if os.path.exists(p):
        im = Image.open(p).convert('RGBA')
        im.thumbnail((CELL[0], CELL[1] - 30), Image.LANCZOS)
        bg = Image.new('RGBA', (CELL[0], CELL[1]), (250, 247, 240, 255))
        bg.alpha_composite(im, ((CELL[0] - im.size[0]) // 2, (CELL[1] - 30 - im.size[1]) // 2))
        img.paste(bg.convert('RGB'), (x, y))
    d.rectangle([x, y, x + CELL[0], y + CELL[1]], outline=(214, 206, 190))
    d.text((x + 8, y + CELL[1] - 28), 'sp%d  %s' % (i, WHO[i]), fill=(40, 44, 56), font=f_small)

out = os.path.join(F, '_tmp', '道_形象总览_20261230.png')
img.save(out)
print('saved', out, img.size)
