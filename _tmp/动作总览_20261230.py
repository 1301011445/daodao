# -*- coding: utf-8 -*-
"""把道 --dump 自渲染的动作帧拼成一张动作总览图（浅底 + 标注）"""
import os
from PIL import Image, ImageDraw, ImageFont

F = r'F:\Daodao'
FONT = r'C:\Windows\Fonts\msyh.ttc'
f_big = ImageFont.truetype(FONT, 26)
f_mid = ImageFont.truetype(FONT, 20)

CELL = (230, 190)
COLS = 8
PAD = 10
HEAD = 44            # 小节标题高度

rows = [
    ('银发剑客（sp8）· 站 / 说话', ['selfcheck.png', 'selfcheck_talk.png']),
    ('银发剑客（sp8）· 走路 8 帧', ['selfcheck_walk8_%d.png' % i for i in range(8)]),
    ('银发剑客（sp8）· 跳（3 帧）', ['selfcheck_hop_%d.png' % i for i in range(3)]),
    ('其他形象示例 · 挥手(棕发少年) / 坐 / 睡 / 转身(兔耳少女)', ['selfcheck_wave.png', 'selfcheck_sit.png', 'selfcheck_sleep.png', 'selfcheck_turn_2.png']),
    ('骑乘 · 淡青长裙少女 + 白马：上马 / 骑乘 / 骑马走', ['selfcheck_ride_0.png', 'selfcheck_ride_3.png', 'selfcheck_ridewalk_0.png', 'selfcheck_ridewalk_2.png', 'selfcheck_ridewalk_4.png', 'selfcheck_ridewalk_6.png']),
]

W = COLS * (CELL[0] + PAD) + PAD
H = PAD
for title, items in rows:
    n = len(items)
    H += HEAD + CELL[1] + PAD
img = Image.new('RGB', (W, H), (250, 247, 240))
d = ImageDraw.Draw(img)

def put_cell(x, y, path, label):
    if os.path.exists(path):
        im = Image.open(path).convert('RGBA')
        im.thumbnail((CELL[0], CELL[1]), Image.LANCZOS)
        bg = Image.new('RGBA', (CELL[0], CELL[1]), (250, 247, 240, 255))
        ox = (CELL[0] - im.size[0]) // 2
        oy = (CELL[1] - im.size[1]) // 2
        bg.alpha_composite(im, (ox, oy))
        img.paste(bg.convert('RGB'), (x, y))
    d.rectangle([x, y, x + CELL[0], y + CELL[1]], outline=(214, 206, 190))
    d.text((x + 6, y + CELL[1] - 24), label, fill=(60, 60, 70), font=f_mid)

y = PAD
for title, items in rows:
    d.text((PAD, y + 6), title, fill=(30, 40, 60), font=f_big)
    y += HEAD
    for i, fn in enumerate(items):
        x = PAD + i * (CELL[0] + PAD)
        label = os.path.splitext(fn)[0].replace('selfcheck', '').replace('_', ' ').strip() or '站'
        put_cell(x, y, os.path.join(F, fn), label)
    y += CELL[1] + PAD

out = os.path.join(F, '_tmp', '道_动作总览_20261230.png')
img.save(out)
print('saved', out, img.size)
