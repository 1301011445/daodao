# -*- coding: utf-8 -*-
"""产品05（初三·中考专题分类30题）与产品06（高三·高考专题分类30题）：
PDF（纯 PIL 绘制）+ 4 张 1080 商品图。数据来自 专题_初三30题.json / 专题_高三30题.json。"""
import os, io, json, re
from PIL import Image, ImageDraw, ImageFont

BASE = r'F:\Daodao\tools\数学'
ROOT = r'F:\Daodao\赚钱'
SUB = str.maketrans({'₀':'0','₁':'1','₂':'2','₃':'3','₄':'4','₅':'5','₆':'6','₇':'7','₈':'8','₉':'9','₋':'-','⟨':'<','⟩':'>'})

CFG = {
 'p05': dict(
   json='专题_初三30题.json',
   out=os.path.join(ROOT, '产品05_初三数学中考专题分类30题'),
   pdf='初三数学中考专题分类30题.pdf',
   head='初三数学 · 中考专题分类 30 题',
   c1='初三数学', c2='中考专题分类', c3='30 题',
   sub='按北师大版九年级章节分类 · 六大专题 · 一题一考点',
   sub2='附详细解答步骤 · 易错点 · 参数复算校验',
   sub3='文末附「易错点速查表」，考前 10 分钟过一遍',
   tags=['电子版 PDF', '可打印 · A4', '30 道 · 全部附解析'],
   foot1='北师大版（梅州/广东）· 中考复习 / 专题布置', foot2='第 5 辑 · 2026-12',
   note='本卷 30 题按北师大版九年级章节分为六大专题（一元二次方程、二次函数、反比例函数、特殊平行四边形与图形的相似、圆、直角三角形的边角关系与概率），每个专题 5 题。适合初三总复习按专题布置作业：每天一个专题，做完对答案；解析末尾的「易错点」就是丢分点，最后可用文末的「易错点速查表」再过一遍。注：各版本知识点相通，括号内同时标注了对应章节。全部题目均经独立复算校验。',
   cover_note='北师大版 · 初三总复习',
 ),
 'p06': dict(
   json='专题_高三30题.json',
   out=os.path.join(ROOT, '产品06_高三数学高考专题分类30题'),
   pdf='高三数学高考专题分类30题.pdf',
   head='高三数学 · 高考专题分类 30 题',
   c1='高三数学', c2='高考专题分类', c3='30 题',
   sub='按人教A版（2019）章节分类 · 六大专题 · 一题一考点',
   sub2='附详细解答步骤 · 易错点 · 参数复算校验',
   sub3='文末附「易错点速查表」，考前 10 分钟过一遍',
   tags=['电子版 PDF', '可打印 · A4', '30 道 · 全部附解析'],
   foot1='人教A版（2019）· 高考一轮复习 / 专题布置', foot2='第 6 辑 · 2026-12',
   note='本卷 30 题按人教A版（2019）高中数学教材章节分为六大专题（函数与导数、三角函数与解三角形、数列、立体几何与空间向量、解析几何、概率与统计），每个专题 5 题。适合高三一轮复习按专题布置作业：每天一个专题，做完对答案；解析末尾的「易错点」就是丢分点，最后可用文末的「易错点速查表」再过一遍。全部题目均经独立复算校验。',
   cover_note='人教A版（2019）· 高考一轮复习',
 ),
}

W, H = 1240, 1754
M = 96
F = r'C:\Windows\Fonts\msyh.ttc'; FB = r'C:\Windows\Fonts\msyhbd.ttc'
def font(sz, bold=False): return ImageFont.truetype(FB if bold else F, sz)
NAVY = (20, 58, 102); INK = (28, 28, 28); GREY = (110, 118, 128); RED = (163, 51, 51)
AMBER = (122, 75, 0); CREAM = (255, 248, 230); PALE = (246, 248, 251); LINE = (205, 212, 222)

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
    d.text((140, 920), c['sub'], font=font(38), fill=(215, 229, 247))
    d.text((140, 990), c['sub2'], font=font(38), fill=(230, 239, 250))
    d.text((140, 1060), c['sub3'], font=font(38), fill=(230, 239, 250))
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

    # ============ 使用说明 + 专题目录 + 题目 ============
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
        vls = wrap('对应教材：' + its[0]['ver'], f_ver, W - 2 * M - 20)
        fl.y = draw_lines(fl.d, M + 6, fl.y, vls, f_ver, GREY, 38) + 4
        kps = '、'.join(it['kp'] for it in its)
        fl.y = para(fl, '考点：' + kps, f_ver, (70, 84, 100), 38, indent=6) + 16
    fl.done()

    fl = Flow('题目')
    cur_dom = None; idx = 0
    for i, it in enumerate(items, 1):
        if it['domain'] != cur_dom:
            cur_dom = it['domain']
            fl.need(130)
            if fl.y > M + 60: fl.y += 10
            fl.d.rectangle([M - 30, fl.y, M - 18, fl.y + 40], fill=NAVY)
            fl.d.text((M, fl.y), cur_dom, font=f_sec, fill=NAVY); fl.y += 50
            vl = wrap('对应教材：' + it['ver'], f_ver, W - 2 * M); fl.y = draw_lines(fl.d, M, fl.y, vl, f_ver, GREY, 38) + 8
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
        kp_w = f_no.getlength(it['kp'])
        # 答案另起一行，避免与考点名重叠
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
    col_x = [M, M + 70, M + 470]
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
    d.text((72, 600), c['sub'], font=font(34), fill=(215, 229, 247))
    d.text((72, 660), '一题一考点 · 附详细解答与易错点', font=font(36), fill=(230, 239, 250))
    d.text((72, 716), c['sub3'], font=font(34), fill=(230, 239, 250))
    bx = 72
    for lab in c['tags']:
        f2 = font(32, lab.startswith('电子')); tw = f2.getlength(lab)
        d.rounded_rectangle([bx, 790, bx + tw + 56, 858], radius=34, fill=(255, 200, 61) if lab.startswith('电子') else (50, 92, 142))
        d.text((bx + 28, 806), lab, font=f2, fill=(28, 43, 64) if lab.startswith('电子') else (235, 243, 252))
        bx += tw + 56 + 16
    d.text((72, 944), c['foot1'], font=font(27), fill=(201, 219, 240))
    d.text((830, 944), c['foot2'], font=font(27), fill=(201, 219, 240))
    d.text((72, 996), '6 大专题 × 5 题 · 按教材章节分类', font=font(27), fill=(170, 195, 228))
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
            pl = wrap(it['problem'], font(29), 910)[:4]
            h = 64 + len(pl) * 45 + 12
            box(d, 62, y, S - 62, y + h)
            d.text((88, y + 12), '%s · %s' % (it['domain'].split(' ')[0], it['kp']), font=font(27, True), fill=NAVY)
            draw_lines(d, 88, y + 56, pl, font(29), (36, 44, 54), 45)
            y += h + 20
    card_page('题目预览（节选 3 题）', f2).save(os.path.join(IMG, '图2_题目页.png'))

    def f3(d):
        x, y = 62, 168
        doms = []
        for it in items:
            if it['domain'] not in doms: doms.append(it['domain'])
        for k, dom in enumerate(doms, 1):
            n = sum(1 for it in items if it['domain'] == dom)
            lab = '%s（%d题）' % (dom, n); f2_ = font(30); tw = f2_.getlength(lab)
            if x + tw + 44 > S - 62: x = 62; y += 80
            box(d, x, y, x + tw + 44, y + 62, fill=(255, 255, 255), outline=(201, 217, 236))
            d.text((x + 22, y + 12), lab, font=f2_, fill=NAVY)
            x += tw + 44 + 14
        y += 110
        for dom in doms:
            its = [it for it in items if it['domain'] == dom]
            d.text((62, y), dom, font=font(29, True), fill=NAVY); y += 44
            d.text((62, y), its[0]['ver'], font=font(25), fill=(110, 118, 128)); y += 40
            kps = '、'.join(it['kp'] for it in its)
            ls = wrap('考点：' + kps, font(26), S - 140)
            y = draw_lines(d, 70, y, ls, font(26), (40, 52, 66), 38) + 12
            if y > 930: break
    card_page('专题分类一览', f3).save(os.path.join(IMG, '图3_专题清单.png'))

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
    build('p05'); build('p06')