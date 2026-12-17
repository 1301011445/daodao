# -*- coding: utf-8 -*-
"""产品10（广东高职高考·“3+证书”数学 考纲专题分类30题）：
PDF（纯 PIL 绘制）+ 4 张 1080 商品图。数据来自 专题_高职高考30题.json。"""
import os, io, json, re
from PIL import Image, ImageDraw, ImageFont

BASE = r'F:\Daodao\tools\数学'
ROOT = r'F:\Daodao\赚钱'
# 微软雅黑缺字形：下标数字/ ₙ / ⁻ / ⁶ → 规整为可显示写法
SUB = str.maketrans({'₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6',
                     '₇': '7', '₈': '8', '₉': '9', 'ₙ': 'n', '⁻': '^-', '⁶': '^6',
                     '∁': 'C', '⇒': '→', '⟨': '〈', '⟩': '〉', '✓': '√'})

CFG = {
    'p10': dict(
        json='专题_高职高考30题.json',
        out=os.path.join(ROOT, '产品10_广东高职高考数学_考纲专题分类30题'),
        pdf='广东高职高考数学考纲专题分类30题.pdf',
        head='广东高职高考数学 · 考纲专题分类 30 题',
        c1='高职高考数学', c2='考纲专题分类', c3='30 题',
        sub='广东“3+证书”考试 · 考纲九大板块 · 十个专题 · 每专题 3 题',
        sub2='附详细解答步骤 · 易错点 · 参数复算校验',
        sub3='文末附「易错点速查表」，考前 10 分钟过一遍',
        tags=['电子版 PDF', '可打印 · A4', '30 道 · 全部附解析'],
        foot1='广东“3+证书”· 中职生升学复习 / 专题布置', foot2='第 10 辑 · 2026-12',
        gridline='10 大专题 × 3 题 · 按 2026 考纲分类',
        note='本卷依据广东省 2026 年普通高校招收中等职业学校毕业生统一考试（“3+证书”考试，俗称高职高考）数学科考试说明（考纲）整理：考纲共九大板块，本卷拆为十个专题（直线与圆、圆锥曲线各占一个专题），每个专题 3 题，共 30 题。考纲全卷满分 150 分、120 分钟：选择题 15 题×5 分=75 分，填空题 5 题×5 分=25 分，解答题 4 题共 50 分；容易题、中等题、难题分值比约 2:2:1。本卷以基础题和中档题为主，适合中职生一轮复习按专题布置：每天一个专题，做完对答案；解析末尾的「易错点」就是丢分点，最后可用文末「易错点速查表」再过一遍。全部题目均经独立复算校验。',
        cover_note='广东“3+证书”· 考纲专题',
    ),
}

W, H = 1240, 1754
M = 96
F = r'C:\Windows\Fonts\msyh.ttc'; FB = r'C:\Windows\Fonts\msyhbd.ttc'
def font(sz, bold=False): return ImageFont.truetype(FB if bold else F, sz)
NAVY = (20, 58, 102); INK = (28, 28, 28); GREY = (110, 118, 128); RED = (163, 51, 51)
AMBER = (122, 75, 0); CREAM = (255, 248, 230); PALE = (246, 248, 251); LINE = (205, 212, 222)

_TOK = re.compile(r'[A-Za-z0-9°²³√≤≥≠±·^_.,:;+\-*/()\[\]=<>|\\]+')
def _tokens(text):
    out = []; i = 0
    while i < len(text):
        ch = text[i]
        if ch == '\n': out.append('\n'); i += 1; continue
        m = _TOK.match(text, i)
        if m: out.append(m.group()); i = m.end()
        else: out.append(ch); i += 1
    return out

def wrap(text, fnt, maxw):
    # 按「词元」折行：数字/字母/运算符连在一起（如 cos120°、x² - 3x - 4）不拦腰截断
    lines, cur = [], ''
    for tok in _tokens(text):
        if tok == '\n':
            lines.append(cur); cur = ''; continue
        if fnt.getlength(cur + tok) > maxw and cur:
            if tok in '，。、；：？！）】》」”’%…·':
                lines.append(cur + tok); cur = ''
            else:
                lines.append(cur); cur = tok
        else:
            cur += tok
    if cur: lines.append(cur)
    return lines

def draw_lines(d, x, y, lines, fnt, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill); y += lh
    return y

def grad(w, h, c1=(15, 53, 96), c2=(22, 75, 134)):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for yy in range(h):
        t = yy / h
        d.line([(0, yy), (w, yy)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)))
    return im

def build(key):
    c = CFG[key]
    os.makedirs(c['out'], exist_ok=True)
    IMG = os.path.join(c['out'], '图'); os.makedirs(IMG, exist_ok=True)
    items = json.load(io.open(os.path.join(BASE, c['json']), encoding='utf-8'))
    assert len(items) == 30, len(items)
    for it in items:
        for k in ('problem', 'answer', 'solution', 'trap', 'check', 'kp', 'domain', 'ver'):
            it[k] = it[k].translate(SUB)
    pages = []
    def new_page():
        im = Image.new('RGB', (W, H), (255, 255, 255)); return im, ImageDraw.Draw(im)
    def flush(im): pages.append(im)

    # ============ 封面 ============
    im = grad(W, H); d = ImageDraw.Draw(im)
    d.text((140, 300), '道 · 数学教研', font=font(34), fill=(188, 211, 238))
    d.text((140, 430), c['c1'], font=font(112, True), fill=(255, 255, 255))
    d.text((140, 570), c['c2'], font=font(104, True), fill=(255, 255, 255))
    d.text((140, 740), c['c3'], font=font(120, True), fill=(255, 200, 61))
    d.text((140, 920), c['sub'], font=font(36), fill=(215, 229, 247))
    d.text((140, 990), c['sub2'], font=font(36), fill=(230, 239, 250))
    d.text((140, 1060), c['sub3'], font=font(36), fill=(230, 239, 250))
    bx = 140
    for lab in c['tags']:
        w2 = font(34, True).getlength(lab)
        if lab.startswith('电子'):
            d.rounded_rectangle([bx, 1180, bx + w2 + 64, 1252], radius=36, fill=(255, 200, 61))
            d.text((bx + 32, 1198), lab, font=font(34, True), fill=(28, 43, 64))
        else:
            d.rounded_rectangle([bx, 1180, bx + w2 + 64, 1252], radius=36, outline=(255, 255, 255), width=2)
            d.text((bx + 32, 1198), lab, font=font(34), fill=(255, 255, 255))
        bx += w2 + 64 + 22
    d.text((140, 1590), c['foot1'], font=font(30), fill=(201, 219, 240))
    d.text((930, 1590), c['foot2'], font=font(30), fill=(201, 219, 240))
    flush(im)

    f_h2 = font(44, True); f_small = font(28); f_body = font(33); f_no = font(30, True)
    f_step = font(31); f_trap = font(30); f_chk = font(25); f_th = font(29, True); f_td = font(28)
    f_sec = font(34, True); f_ver = font(26)
    LH = 52

    class Flow:
        def __init__(self, heading):
            self.im, self.d = new_page(); self.y = M
            self.d.text((M - 30, M - 40), heading, font=f_h2, fill=NAVY)
            self.y = M + 50
            self.d.line([(M - 30, M + 26), (M - 30 + 100, M + 26)], fill=NAVY, width=6)
            self.d.line([(M - 30 + 110, M + 26), (W - M, M + 26)], fill=LINE, width=2)
        def need(self, h):
            if self.y + h > H - M:
                flush(self.im); self.im, self.d = new_page(); self.y = M + 10
                self.d.line([(M - 30, M - 6), (M - 30 + 100, M - 6)], fill=NAVY, width=6)
                self.y = M + 24
        def done(self): flush(self.im)

    def para(fl, text, fnt, fill, lh, indent=0, maxw=None):
        maxw = maxw or (W - 2 * M - indent)
        ls = wrap(text, fnt, maxw); fl.need(len(ls) * lh + 6)
        fl.y = draw_lines(fl.d, M + indent, fl.y, ls, fnt, fill, lh); return fl.y

    # ============ 使用说明 + 专题目录 ============
    fl = Flow('使用说明 · 专题目录')
    ls = wrap(c['note'], f_small, W - 2 * M - 40)
    nh = len(ls) * 46 + 36
    fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + nh], radius=12, fill=CREAM)
    draw_lines(fl.d, M + 20, fl.y + 16, ls, f_small, (90, 90, 90), 46)
    fl.y += nh + 24
    seen = []
    for i, it in enumerate(items, 1):
        if it['domain'] not in seen: seen.append(it['domain'])
    for k, dom in enumerate(seen, 1):
        its = [it for it in items if it['domain'] == dom]
        fl.need(110)
        fl.d.text((M, fl.y), '%s  （%d 题）' % (dom, len(its)), font=f_sec, fill=NAVY); fl.y += 46
        vls = wrap('对应考纲：' + its[0]['ver'], f_ver, W - 2 * M - 20)
        fl.y = draw_lines(fl.d, M + 6, fl.y, vls, f_ver, GREY, 38) + 4
        kps = '、'.join(it['kp'] for it in its)
        fl.y = para(fl, '考点：' + kps, f_ver, (70, 84, 100), 38, indent=6) + 16
    fl.done()

    fl = Flow('题目')
    cur_dom = None
    for i, it in enumerate(items, 1):
        if it['domain'] != cur_dom:
            cur_dom = it['domain']
            fl.need(130)
            if fl.y > M + 60: fl.y += 10
            fl.d.rectangle([M - 30, fl.y, M - 18, fl.y + 40], fill=NAVY)
            fl.d.text((M, fl.y), cur_dom, font=f_sec, fill=NAVY); fl.y += 50
            vl = wrap('对应考纲：' + it['ver'], f_ver, W - 2 * M); fl.y = draw_lines(fl.d, M, fl.y, vl, f_ver, GREY, 38) + 8
        head = '第 %d 题   %s' % (i, it['kp'])
        plines = wrap(it['problem'], f_body, W - 2 * M - 40)
        blk = 46 + 18 + len(plines) * LH + 22 + 18
        fl.need(blk)
        fl.d.text((M, fl.y), head, font=f_no, fill=NAVY); fl.y += 44
        fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + len(plines) * LH + 20], radius=10, fill=PALE)
        draw_lines(fl.d, M + 20, fl.y + 10, plines, f_body, INK, LH)
        fl.y += len(plines) * LH + 20 + 24
    fl.done()

    # ============ 答案与解析 ============
    fl = Flow('答案与解析')
    fl.y += 4
    for i, it in enumerate(items, 1):
        steps = [re.sub(r'^\d+[.、]\s*', '', x.strip()) for x in it['solution'].splitlines() if x.strip()]
        slines = [(k, wrap(st, f_step, W - 2 * M - 60)) for k, st in enumerate(steps, 1)]
        tlines = wrap('易错点：' + it['trap'], f_trap, W - 2 * M - 40)
        clines = wrap('校验：' + it['check'], f_chk, W - 2 * M - 40)
        h = 44 + 44 + sum(len(x[1]) for x in slines) * 46 + 14 + len(tlines) * 44 + 20 + len(clines) * 38 + 34
        fl.need(h)
        fl.d.text((M, fl.y), '第 %d 题' % i, font=f_no, fill=NAVY)
        ans_w = f_no.getlength('第 %d 题' % i)
        fl.d.text((M + ans_w + 14, fl.y), it['kp'], font=f_no, fill=GREY)
        fl.y += 42
        fl.d.text((M, fl.y), '答案：' + it['answer'], font=f_no, fill=RED); fl.y += 44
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
        fl.y += 22
    fl.done()

    # ============ 附录 易错点速查表 ============
    fl = Flow('附录 · 易错点速查表')
    fl.y += 6
    col_x = [M, M + 70, M + 520]
    fl.d.rectangle([M, fl.y, W - M, fl.y + 54], fill=NAVY)
    for x, t in zip(col_x, ['#', '专题 · 考点', '最容易错在哪']):
        fl.d.text((x + 12, fl.y + 10), t, font=f_th, fill=(255, 255, 255))
    fl.y += 54
    for i, it in enumerate(items, 1):
        kp_l = wrap(it['domain'].split(' ')[0] + ' ' + it['kp'], f_td, col_x[2] - col_x[1] - 24)
        tr_l = wrap(it['trap'], f_td, W - M - col_x[2] - 20)
        rh = max(len(kp_l), len(tr_l)) * 40 + 16
        fl.need(rh)
        fl.d.text((col_x[0] + 12, fl.y + 8), '%02d' % i, font=font(28, True), fill=NAVY)
        draw_lines(fl.d, col_x[1] + 12, fl.y + 8, kp_l, f_td, INK, 40)
        draw_lines(fl.d, col_x[2] + 12, fl.y + 8, tr_l, f_td, AMBER, 40)
        fl.d.line([(M, fl.y + rh), (W - M, fl.y + rh)], fill=LINE, width=1)
        fl.y += rh
    fl.done()

    pdf_path = os.path.join(c['out'], c['pdf'])
    pages[0].save(pdf_path, 'PDF', save_all=True, append_images=pages[1:], resolution=150.0)
    print('PDF_OK', key, 'pages=%d bytes=%d' % (len(pages), os.path.getsize(pdf_path)))

    # ============================ 4 张 1080 商品图 ============================
    S = 1080
    im = grad(S, S); d = ImageDraw.Draw(im)
    d.text((72, 70), '道 · 数学教研', font=font(30), fill=(188, 211, 238))
    d.text((72, 140), c['c1'], font=font(108, True), fill=(255, 255, 255))
    d.text((72, 262), c['c2'], font=font(96, True), fill=(255, 255, 255))
    d.text((66, 376), c['c3'], font=font(150, True), fill=(255, 200, 61))
    d.text((72, 600), c['sub'], font=font(31), fill=(215, 229, 247))
    d.text((72, 660), '一题一考点 · 附详细解答与易错点', font=font(36), fill=(230, 239, 250))
    d.text((72, 716), c['sub3'], font=font(34), fill=(230, 239, 250))
    bx = 72
    for lab in c['tags']:
        f2 = font(32, lab.startswith('电子')); tw = f2.getlength(lab)
        d.rounded_rectangle([bx, 790, bx + tw + 56, 858], radius=34, fill=(255, 200, 61) if lab.startswith('电子') else (50, 92, 142))
        d.text((bx + 28, 806), lab, font=f2, fill=(28, 43, 64) if lab.startswith('电子') else (235, 243, 252))
        bx += tw + 56 + 16
    d.text((72, 944), c['foot1'], font=font(26), fill=(201, 219, 240))
    d.text((830, 944), c['foot2'], font=font(26), fill=(201, 219, 240))
    d.text((72, 996), c['gridline'], font=font(27), fill=(170, 195, 228))
    im.save(os.path.join(IMG, '图1_封面.png'))

    def card_page(title, draw_fn):
        im = Image.new('RGB', (S, S), (244, 247, 251)); d = ImageDraw.Draw(im)
        d.rectangle([62, 70, 74, 140], fill=NAVY)
        d.text((92, 78), title, font=font(42, True), fill=NAVY)
        draw_fn(d)
        d.text((72, 1012), '道 · 数学教研', font=font(26), fill=(139, 155, 176))
        d.text((850, 1012), '2026-12', font=font(26), fill=(139, 155, 176))
        return im
    def box(d, x0, y0, x1, y1, fill=(255, 255, 255), outline=None):
        d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=fill, outline=outline, width=2)

    def f2(d):
        y = 168
        for i, it in enumerate(items[:3], 1):
            pl = wrap(it['problem'], font(29), 910)[:5]
            h = 64 + len(pl) * 45 + 12
            box(d, 62, y, S - 62, y + h)
            d.text((88, y + 12), '%s · %s' % (it['domain'].split(' ')[0], it['kp']), font=font(27, True), fill=NAVY)
            draw_lines(d, 88, y + 56, pl, font(29), (36, 44, 54), 45)
            y += h + 20
    card_page('题目预览（节选 3 题）', f2).save(os.path.join(IMG, '图2_题目页.png'))

    def f3(d):
        doms = []
        for it in items:
            if it['domain'] not in doms: doms.append(it['domain'])
        cw, ch, gap = 462, 136, 14
        for k, dom in enumerate(doms):
            col = k % 2; row = k // 2
            x = 62 + col * (cw + 20); y = 160 + row * (ch + gap)
            box(d, x, y, x + cw, y + ch)
            d.text((x + 16, y + 10), dom, font=font(26, True), fill=NAVY)
            its = [it for it in items if it['domain'] == dom]
            kps = '、'.join(it['kp'] for it in its)
            ls = wrap(kps, font(21), cw - 32)[:2]
            draw_lines(d, x + 16, y + 48, ls, font(21), (60, 74, 90), 32)
            d.text((x + cw - 92, y + 10), '%d 题' % len(its), font=font(24, True), fill=(163, 51, 51))
    card_page('十个专题 · 考纲全覆盖', f3).save(os.path.join(IMG, '图3_专题清单.png'))

    def f4(d):
        it = items[0]
        box(d, 62, 168, S - 62, 945)
        d.text((90, 186), '%s · %s' % (it['domain'].split(' ')[0], it['kp']), font=font(30, True), fill=NAVY)
        d.text((90, 232), '答案：' + it['answer'], font=font(33, True), fill=RED)
        y = 292
        steps = [re.sub(r'^\d+[.、]\s*', '', x.strip()) for x in it['solution'].splitlines() if x.strip()][:5]
        for k, st in enumerate(steps, 1):
            ls = wrap('%d. %s' % (k, st), font(28), 880)
            y = draw_lines(d, 90, y, ls, font(28), (36, 48, 64), 43) + 3
        tl = wrap('易错点：' + it['trap'], font(28), 870)
        th = len(tl) * 41 + 18
        d.rounded_rectangle([88, y + 6, S - 88, y + 6 + th], radius=10, fill=(255, 245, 223))
        draw_lines(d, 104, y + 14, tl, font(28), AMBER, 41)
        y += th + 24
        cl = wrap('校验：' + it['check'], font(24), 870)
        draw_lines(d, 90, y, cl, font(24), GREY, 36)
    card_page('解析预览（含易错点）', f4).save(os.path.join(IMG, '图4_解析页.png'))
    print('IMGS_OK', key, [os.path.getsize(os.path.join(IMG, n)) for n in ['图1_封面.png', '图2_题目页.png', '图3_专题清单.png', '图4_解析页.png']])

if __name__ == '__main__':
    build('p10')