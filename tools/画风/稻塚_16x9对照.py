# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-25 | 稻塚 16:9 场景轮：生成前后对照图 + 主视/马灯焦点/近景地面带三联自审图
"""稻塚 16:9 场景轮拼图：不改原图，只排版。

输出：
  view\\view_稻塚_16x9_基准.jpg          1600×900 审图预览
  view\\对照_稻塚_前3x2_vs_后16x9.jpg   3:2 定色稿 vs 16:9 基准图
  after\\稻塚_16x9_三视细节.jpg         全幅 + 马灯焦点 1:1 + 近景稻草 1:1
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = r'F:\Daodao'
WD = os.path.join(ROOT, r'形象\场景\稻塚_16x9_20261225')
BEFORE = os.path.join(WD, r'before\稻塚_定色稿_3x2.png')
AFTER = os.path.join(WD, r'after\稻塚_16x9_基准_v1.png')
VIEW = os.path.join(WD, 'view')
FONT = r'C:\Windows\Fonts\msyh.ttc'
FONT_B = r'C:\Windows\Fonts\msyhbd.ttc'


def font(sz, bold=False):
    p = FONT_B if bold and os.path.exists(FONT_B) else FONT
    return ImageFont.truetype(p, sz) if os.path.exists(p) else ImageFont.load_default()


def fit_h(im, h):
    r = h / im.height
    return im.resize((max(1, int(im.width * r)), h), Image.LANCZOS)


def view_preview():
    im = Image.open(AFTER).convert('RGB').resize((1600, 900), Image.LANCZOS)
    p = os.path.join(VIEW, 'view_稻塚_16x9_基准.jpg')
    im.save(p, quality=93)
    print('VIEW|' + p)


def compare():
    b = fit_h(Image.open(BEFORE).convert('RGB'), 720)
    a = fit_h(Image.open(AFTER).convert('RGB'), 720)
    W = 30 + b.width + 24 + a.width + 30
    H = 720 + 120
    canvas = Image.new('RGB', (W, H), (22, 20, 26))
    d = ImageDraw.Draw(canvas)
    canvas.paste(b, (30, 96))
    canvas.paste(a, (30 + b.width + 24, 96))
    d.text((30, 26), '稻塚 · 前：3:2 定色稿 1881×1254', font=font(28, True), fill=(238, 226, 204))
    d.text((30 + b.width + 24, 26), '后：16:9 游戏基准图 2730×1536 ｜ S1–S8 8/8 PASS', font=font(28, True), fill=(238, 226, 204))
    d.text((30, 62), '秋日黄昏色盘 ｜ 暖 66% / 冷 10% ｜ 与定色稿 cos=0.991 ｜ 暖高亮 0.72%（田埂马灯为唯一焦点）',
           font=font(20), fill=(178, 168, 150))
    p = os.path.join(VIEW, '对照_稻塚_前3x2_vs_后16x9.jpg')
    canvas.save(p, quality=90)
    print('COMPARE|%s|%dx%d' % (p, W, H))


def detail_sheet():
    a = Image.open(AFTER).convert('RGB')
    W, H = a.size
    main = a.resize((1600, 900), Image.LANCZOS)
    cx, cy = int(0.519 * W), int(0.489 * H)
    cw, ch = 640, 480
    x0 = max(0, min(W - cw, cx - cw // 2)); y0 = max(0, min(H - ch, cy - ch // 2))
    lamp = a.crop((x0, y0, x0 + cw, y0 + ch))
    yb = int(0.80 * H)
    straw = a.crop((int(0.10 * W), yb, int(0.10 * W) + cw, yb + ch))
    bottom = 960 + ch + 54
    sheet = Image.new('RGB', (1600, bottom), (22, 20, 26))
    d = ImageDraw.Draw(sheet)
    sheet.paste(main, (0, 0))
    d.text((16, 912), '全幅 2730×1536 ｜ 16:9 ｜ 马灯暖高亮 0.72%，质心 (0.519, 0.489)', font=font(24), fill=(230, 220, 202))
    sheet.paste(lamp, (16, 960))
    sheet.paste(straw, (16 + cw + 32, 960))
    d.text((16, 960 + ch + 12), '① 马灯焦点 1:1（位于中轴田埂）', font=font(22, True), fill=(255, 224, 150))
    d.text((16 + cw + 32, 960 + ch + 12), '② 近景稻草 / 土塚背阴 1:1', font=font(22, True), fill=(255, 224, 150))
    p = os.path.join(WD, 'after', '稻塚_16x9_三视细节.jpg')
    sheet.save(p, quality=92)
    print('DETAIL|%s|%dx%d' % (p, sheet.width, sheet.height))


def main():
    os.makedirs(VIEW, exist_ok=True)
    view_preview(); compare(); detail_sheet()
    return 0


if __name__ == '__main__':
    sys.exit(main())