# -*- coding: utf-8 -*-
"""产品03 PDF 与 4 张商品图：纯 PIL 绘制（不依赖浏览器）。
输入：F:\\Daodao\\赚钱\\产品03_初中数学期末专项30题B卷\\_选题3.json
输出：同目录 初中数学期末专项30题B卷.pdf 与 图\\图1..4.png"""
import os, io, json, re
from PIL import Image, ImageDraw, ImageFont

OUT = r'F:\Daodao\赚钱\产品03_初中数学期末专项30题B卷'
IMG = os.path.join(OUT, '图'); os.makedirs(IMG, exist_ok=True)
items = json.load(io.open(os.path.join(OUT, '_选题3.json'), encoding='utf-8'))
# 微软雅黑缺下标数字字形（会显示成 □），统一替换成普通数字
SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉₋', '0123456789-')
for _it in items:
    for _k in ('problem', 'answer', 'solution', 'trap', 'check', 'kp'):
        if isinstance(_it.get(_k), str): _it[_k] = _it[_k].translate(SUB)

W, H = 1240, 1754
M = 96
F = r'C:\Windows\Fonts\msyh.ttc'; FB = r'C:\Windows\Fonts\msyhbd.ttc'
def font(sz, bold=False): return ImageFont.truetype(FB if bold else F, sz)

NAVY = (20, 58, 102); INK = (28, 28, 28); GREY = (110, 118, 128); RED = (163, 51, 51)
AMBER = (122, 75, 0); CREAM = (255, 248, 230); PALE = (246, 248, 251); LINE = (205, 212, 222)

def dtext(it):
    d = it.get('domain', '')
    return d.split('｜')[0].strip() if '｜' in d else d.strip()

def wrap(text, fnt, maxw):
    lines, cur = [], ''
    for ch in text:
        if ch == '\n':
            lines.append(cur); cur = ''; continue
        if fnt.getlength(cur + ch) > maxw and cur:
            if ch in '，。、；：？！）】》」”’%…·':
                lines.append(cur + ch); cur = ''
            else:
                lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def draw_lines(d, x, y, lines, fnt, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill); y += lh
    return y

# ============================ PDF 页面 ============================
pages = []
def new_page():
    im = Image.new('RGB', (W, H), (255, 255, 255)); return im, ImageDraw.Draw(im)
def flush(im):
    pages.append(im)

# ---- 封面 ----
im, d = new_page()
for yy in range(H):
    t = yy / H
    d.line([(0, yy), (W, yy)], fill=(int(15 + (22 - 15) * t), int(53 + (75 - 53) * t), int(96 + (134 - 96) * t)))
d.text((140, 330), '道 · 数学教研', font=font(34), fill=(188, 211, 238))
d.text((140, 470), '初中数学', font=font(112, True), fill=(255, 255, 255))
d.text((140, 610), '期末专项 30 题', font=font(112, True), fill=(255, 255, 255))
d.text((140, 800), 'B 卷', font=font(120, True), fill=(255, 200, 61))
d.text((430, 862), '另 30 道精选 · 一题一考点', font=font(40), fill=(215, 229, 247))
d.text((140, 1010), '附详细解答步骤 · 易错点 · 参数复算校验', font=font(38), fill=(230, 239, 250))
d.text((140, 1080), '文末附「易错点速查表」，考前 10 分钟过一遍', font=font(38), fill=(230, 239, 250))
bx = 140
for lab, bg, fg in [('电子版 PDF', (255, 200, 61), (28, 43, 64)), ('可打印 · A4', (255, 255, 255), (255, 255, 255)), ('30 道 · 全部附解析', (255, 255, 255), (255, 255, 255))]:
    tw = font(34, True if bg == (255, 200, 61) else False).getlength(lab)
    hl = bg == (255, 200, 61)
    if hl:
        d.rounded_rectangle([bx, 1200, bx + tw + 64, 1272], radius=36, fill=bg)
        d.text((bx + 32, 1218), lab, font=font(34, True), fill=(28, 43, 64))
    else:
        d.rounded_rectangle([bx, 1200, bx + tw + 64, 1272], radius=36, fill=None, outline=(255, 255, 255), width=2)
        d.text((bx + 32, 1218), lab, font=font(34), fill=(255, 255, 255))
    bx += tw + 64 + 22
d.text((140, 1610), '初一～初三通用 · 期末复习 / 每日一练', font=font(30), fill=(201, 219, 240))
d.text((900, 1610), '第 3 辑 · 2026-12', font=font(30), fill=(201, 219, 240))
flush(im)

# ---- 正文：题目 / 解析 / 附录 连续流式排版 ----
f_h2 = font(44, True); f_small = font(28); f_body = font(33); f_kp = font(28, True); f_no = font(30, True)
f_step = font(31); f_trap = font(30); f_chk = font(25); f_th = font(29, True); f_td = font(28)
LH = 52

class Flow:
    def __init__(self, heading):
        self.im, self.d = new_page(); self.y = M
        self.d.text((M - 30, M - 40), heading, font=f_h2, fill=NAVY)
        self.y = M + 44
        self.d.line([(M - 30, M + 26), (M - 30 + 100, M + 26)], fill=NAVY, width=6)
    def need(self, h):
        if self.y + h > H - M:
            flush(self.im); self.im, self.d = new_page(); self.y = M
    def done(self):
        flush(self.im)

def para(fl, text, fnt, fill, lh=None, indent=0, maxw=None):
    lh = lh or LH; maxw = maxw or (W - 2 * M - indent)
    ls = wrap(text, fnt, maxw)
    fl.need(len(ls) * lh + 6)
    fl.y = draw_lines(fl.d, M + indent, fl.y, ls, fnt, fill, lh)
    return fl.y

# 使用说明 + 题目
fl = Flow('使用说明')
note = '本卷 30 题全部选自日常教研题库，与《高频考点 30 练》《60 练合集》不重复。建议限时 60 分钟闭卷完成，再对照答案；解析末尾的「易错点」就是丢分点，最后可用文末的「易错点速查表」再过一遍。全部题目均经参数独立复算校验。'
ls = wrap(note, f_small, W - 2 * M - 40)
nh = len(ls) * 46 + 36
fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + nh], radius=12, fill=CREAM)
draw_lines(fl.d, M + 20, fl.y + 16, ls, f_small, (90, 90, 90), 46)
fl.y += nh + 30
fl.d.text((M - 30, fl.y + 6), '题目', font=f_h2, fill=NAVY)
fl.y += 78
for i, it in enumerate(items, 1):
    head = '第 %d 题   %s · %s' % (i, dtext(it), it['kp'])
    plines = wrap(it['problem'], f_body, W - 2 * M - 40)
    blk = 46 + 18 + len(plines) * LH + 22
    fl.need(blk)
    fl.d.text((M, fl.y), head, font=f_no, fill=NAVY); fl.y += 44
    fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + len(plines) * LH + 20], radius=10, fill=PALE)
    draw_lines(fl.d, M + 20, fl.y + 10, plines, f_body, INK, LH)
    fl.y += len(plines) * LH + 20 + 26
fl.done()

# 答案与解析
fl = Flow('答案与解析')
fl.y += 10
for i, it in enumerate(items, 1):
    # 预估块高
    steps = [re.sub(r'^\d+[.、]\s*', '', x.strip()) for x in it['solution'].splitlines() if x.strip()]
    slines = []
    for k, st in enumerate(steps, 1):
        slines.append((k, wrap(st, f_step, W - 2 * M - 60)))
    tlines = wrap('易错点：' + it['trap'], f_trap, W - 2 * M - 40)
    clines = wrap('校验：' + it['check'], f_chk, W - 2 * M - 40)
    h = 44 + 44 + sum(len(x[1]) for x in slines) * 46 + 14 + len(tlines) * 44 + 20 + len(clines) * 38 + 30
    fl.need(h)
    fl.d.text((M, fl.y), '第 %d 题   %s' % (i, it['kp']), font=f_no, fill=NAVY)
    ans_w = f_no.getlength('第 %d 题   %s' % (i, it['kp']))
    fl.d.text((M + ans_w + 18, fl.y), '答案：' + it['answer'], font=f_no, fill=RED)
    fl.y += 46
    for k, ls2 in slines:
        fl.d.text((M + 6, fl.y), '%d.' % k, font=f_step, fill=GREY)
        fl.y = draw_lines(fl.d, M + 50, fl.y, ls2, f_step, (36, 48, 64), 46)
    fl.y += 4
    th = len(tlines) * 44 + 14
    fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + th], radius=8, fill=(255, 245, 223))
    draw_lines(fl.d, M + 16, fl.y + 7, tlines, f_trap, AMBER, 44)
    fl.y += th + 8
    fl.y = draw_lines(fl.d, M + 4, fl.y, clines, f_chk, GREY, 38) + 4
    fl.d.line([(M, fl.y), (W - M, fl.y)], fill=LINE, width=2)
    fl.y += 24
fl.done()

# 附录：易错点速查表
fl = Flow('附录 · 易错点速查表')
fl.y += 8
col_x = [M, M + 70, M + 420]
fl.d.rectangle([M, fl.y, W - M, fl.y + 54], fill=NAVY)
for x, t in zip(col_x, ['#', '考点', '最容易错在哪']):
    fl.d.text((x + 12, fl.y + 10), t, font=f_th, fill=(255, 255, 255))
fl.y += 54
for i, it in enumerate(items, 1):
    kp_l = wrap(it['kp'], f_td, 320)
    tr_l = wrap(it['trap'], f_td, W - M - col_x[2] - 20)
    rh = max(len(kp_l), len(tr_l)) * 40 + 16
    fl.need(rh)
    fl.d.text((col_x[0] + 12, fl.y + 8), '%02d' % i, font=font(28, True), fill=NAVY)
    draw_lines(fl.d, col_x[1] + 12, fl.y + 8, kp_l, f_td, INK, 40)
    draw_lines(fl.d, col_x[2] + 12, fl.y + 8, tr_l, f_td, AMBER, 40)
    fl.d.line([(M, fl.y + rh), (W - M, fl.y + rh)], fill=LINE, width=1)
    fl.y += rh
fl.done()

pdf_path = os.path.join(OUT, '初中数学期末专项30题B卷.pdf')
pages[0].save(pdf_path, 'PDF', save_all=True, append_images=pages[1:], resolution=150.0)
print('PDF_OK pages=%d bytes=%d' % (len(pages), os.path.getsize(pdf_path)))

# ============================ 4 张 1080 商品图 ============================
S = 1080
def grad(w, h, c1=(15, 53, 96), c2=(22, 75, 134)):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for yy in range(h):
        t = yy / h
        d.line([(0, yy), (w, yy)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return im

# 图1 封面
im = grad(S, S); d = ImageDraw.Draw(im)
d.text((72, 74), '道 · 数学教研', font=font(30), fill=(188, 211, 238))
d.text((72, 150), '初中数学', font=font(116, True), fill=(255, 255, 255))
d.text((72, 282), '期末专项', font=font(116, True), fill=(255, 255, 255))
d.text((64, 392), '30', font=font(200, True), fill=(255, 200, 61))
d.text((320, 520), '题 · B 卷 · 另 30 道精选', font=font(40), fill=(215, 229, 247))
d.text((72, 650), '一题一考点 · 附详细解答与易错点', font=font(38), fill=(230, 239, 250))
d.text((72, 710), '文末附「易错点速查表」，考前 10 分钟过一遍', font=font(38), fill=(230, 239, 250))
bx = 72
for lab, hl in [('电子版 PDF', True), ('可打印', False), ('30 道 · 全部附解析', False)]:
    f2 = font(34, hl); tw = f2.getlength(lab)
    d.rounded_rectangle([bx, 790, bx + tw + 60, 860], radius=35, fill=(255, 200, 61) if hl else (50, 92, 142))
    d.text((bx + 30, 806), lab, font=f2, fill=(28, 43, 64) if hl else (235, 243, 252))
    bx += tw + 60 + 18
d.text((72, 960), '初一～初三通用 · 期末复习', font=font(30), fill=(201, 219, 240))
d.text((790, 960), '第 3 辑 · 2026-12', font=font(30), fill=(201, 219, 240))
im.save(os.path.join(IMG, '图1_封面.png'))

# 白底卡片模板（图2/3/4）
def card_page(title, draw_fn):
    im = Image.new('RGB', (S, S), (244, 247, 251)); d = ImageDraw.Draw(im)
    d.rectangle([62, 70, 74, 140], fill=NAVY)
    d.text((92, 78), title, font=font(44, True), fill=NAVY)
    draw_fn(d)
    d.text((72, 1012), '道 · 数学教研', font=font(26), fill=(139, 155, 176))
    d.text((850, 1012), '2026-12', font=font(26), fill=(139, 155, 176))
    return im

def box(d, x0, y0, x1, y1, fill=(255, 255, 255), outline=None):
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=fill, outline=outline, width=2)

# 图2 题目页（3 题）
def f2(d):
    y = 170
    for i, it in enumerate(items[:3], 1):
        pl = wrap(it['problem'], font(31), 900)[:3]
        h = 66 + len(pl) * 48 + 12
        box(d, 62, y, S - 62, y + h)
        d.text((88, y + 14), '第 %d 题 · %s' % (i, it['kp']), font=font(28, True), fill=NAVY)
        draw_lines(d, 88, y + 60, pl, font(31), (36, 44, 54), 48)
        y += h + 22
im2 = card_page('题目预览（节选 3 题）', f2); im2.save(os.path.join(IMG, '图2_题目页.png'))

# 图3 考点清单
def f3(d):
    x, y = 62, 172
    for it in items[:24]:
        lab = it['kp']; f2_ = font(28); tw = f2_.getlength(lab)
        if x + tw + 44 > S - 62: x = 62; y += 74
        box(d, x, y, x + tw + 44, y + 58, fill=(255, 255, 255), outline=(201, 217, 236))
        d.text((x + 22, y + 11), lab, font=f2_, fill=NAVY)
        x += tw + 44 + 14
    d.text((62, y + 90), '… 完整 30 题见讲义', font=font(30), fill=(80, 96, 111))
im3 = card_page('本卷覆盖 %d 个考点' % len(set(it['kp'] for it in items)), f3); im3.save(os.path.join(IMG, '图3_考点清单.png'))

# 图4 解析页（第 1 题）
def f4(d):
    it = items[0]
    box(d, 62, 170, S - 62, 940)
    d.text((90, 190), it['kp'], font=font(32, True), fill=NAVY)
    d.text((90, 240), '答案：' + it['answer'], font=font(34, True), fill=RED)
    y = 300
    steps = [re.sub(r'^\d+[.、]\s*', '', x.strip()) for x in it['solution'].splitlines() if x.strip()][:5]
    for k, st in enumerate(steps, 1):
        ls = wrap('%d. %s' % (k, st), font(29), 870)
        y = draw_lines(d, 90, y, ls, font(29), (36, 48, 64), 44)
        y += 4
    tl = wrap('易错点：' + it['trap'], font(29), 860)
    th = len(tl) * 42 + 18
    d.rounded_rectangle([88, y + 8, S - 88, y + 8 + th], radius=10, fill=(255, 245, 223))
    draw_lines(d, 104, y + 16, tl, font(29), AMBER, 42)
    y += th + 26
    cl = wrap('校验：' + it['check'], font(25), 860)
    draw_lines(d, 90, y, cl, font(25), GREY, 38)
im4 = card_page('解析预览（含易错点）', f4); im4.save(os.path.join(IMG, '图4_解析页.png'))
print('IMGS_OK', [os.path.getsize(os.path.join(IMG, n)) for n in ['图1_封面.png', '图2_题目页.png', '图3_考点清单.png', '图4_解析页.png']])