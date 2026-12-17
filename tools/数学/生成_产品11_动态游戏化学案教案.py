# -*- coding: utf-8 -*-
"""产品11（广东高职高考数学 · 动态化游戏化学案 + 教师教案）：
两本 PDF（学生学案、教师教案，纯 PIL 绘制）+ 4 张 1080 商品图。
数据来自 学案11_高职高考动态游戏化.json"""
import os, io, json, re
from PIL import Image, ImageDraw, ImageFont

BASE = r'F:\Daodao\tools\数学'
ROOT = r'F:\Daodao\赚钱'
OUT = os.path.join(ROOT, '产品11_广东高职高考数学_动态化游戏化学案教案')
SUB = str.maketrans({'₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4', '₅': '5', '₆': '6',
                     '₇': '7', '₈': '8', '₉': '9', 'ₙ': 'n', '↔': '<->', '⇒': '→',
                     '∁': 'C', '⟨': '〈', '⟩': '〉'})

W, H = 1240, 1754
M = 96
F = r'C:\Windows\Fonts\msyh.ttc'; FB = r'C:\Windows\Fonts\msyhbd.ttc'
def font(sz, bold=False): return ImageFont.truetype(FB if bold else F, sz)
NAVY = (20, 58, 102); INK = (28, 28, 28); GREY = (110, 118, 128); RED = (163, 51, 51)
AMBER = (122, 75, 0); CREAM = (255, 248, 230); PALE = (246, 248, 251); LINE = (205, 212, 222)
GOLD = (255, 200, 61); GREEN = (31, 122, 92); PURPLE = (94, 53, 140)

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

class Flow:
    def __init__(self, pages, heading=None, new=True, f_h2=None):
        self.pages = pages; self.f_h2 = f_h2 or font(44, True)
        if new:
            self.im, self.d = self._new(); self.y = M
            if heading: self._head(heading)
        else:
            self.im = self.d = None; self.y = M
    def _new(self):
        im = Image.new('RGB', (W, H), (255, 255, 255)); return im, ImageDraw.Draw(im)
    def _head(self, heading):
        self.d.text((M - 30, M - 40), heading, font=self.f_h2, fill=NAVY)
        self.y = M + 50
        self.d.line([(M - 30, M + 26), (M - 30 + 100, M + 26)], fill=NAVY, width=6)
        self.d.line([(M - 30 + 110, M + 26), (W - M, M + 26)], fill=LINE, width=2)
    def need(self, h):
        if self.y + h > H - M:
            self.pages.append(self.im)
            self.im, self.d = self._new(); self.y = M + 10
            self.d.line([(M - 30, M - 6), (M - 30 + 100, M - 6)], fill=NAVY, width=6)
            self.d.line([(M - 30 + 110, M - 6), (W - M, M - 6)], fill=LINE, width=2)
            self.y = M + 24
    def done(self):
        self.pages.append(self.im)

def para(fl, text, fnt, fill, lh, indent=0, maxw=None):
    maxw = maxw or (W - 2 * M - indent)
    ls = wrap(text, fnt, maxw); fl.need(len(ls) * lh + 6)
    fl.y = draw_lines(fl.d, M + indent, fl.y, ls, fnt, fill, lh); return fl.y

def clean(items):
    def tx(s): return s.translate(SUB)
    for it in items:
        for k in ('name', 'topic', 'goal', 'key', 'tip'):
            it[k] = tx(it[k])
        it['dyn'] = [tx(s) for s in it['dyn']]
        it['fill'] = [[tx(a), tx(b)] for a, b in it['fill']]
        it['tasks'] = [[tx(a), tx(b), tx(c)] for a, b, c in it['tasks']]
        it['teach'] = [[tx(a), tx(b), tx(c)] for a, b, c in it['teach']]
        if 'drill' in it: it['drill'] = [tx(s) for s in it['drill']]
    return items

LV_COLOR = {'青铜': (146, 94, 44), '白银': (95, 110, 128), 'BOSS': (163, 51, 51)}

# ======================================================================
#  学生版学案
# ======================================================================
def build_student(items):
    pages = []
    # ---------- 封面 ----------
    im = grad(W, H); d = ImageDraw.Draw(im)
    d.text((140, 270), '道 · 数学教研', font=font(34), fill=(188, 211, 238))
    d.text((140, 400), '高职高考数学', font=font(112, True), fill=(255, 255, 255))
    d.text((140, 540), '动态化游戏化学案', font=font(100, True), fill=(255, 255, 255))
    d.text((140, 720), '十关闯关 · 学生版', font=font(86, True), fill=GOLD)
    d.text((140, 900), '广东“3+证书”考试 · 考纲九大板块 · 十关', font=font(36), fill=(215, 229, 247))
    d.text((140, 966), '每一关：动态化解释 → 学案填一填 → 青铜/白银/BOSS 闯关', font=font(34), fill=(230, 239, 250))
    d.text((140, 1032), '书末附答案与提示 · 配《动态演示.html》可拖动观看', font=font(34), fill=(230, 239, 250))
    bx = 140
    for lab in ['电子版 PDF', '可打印 · A4', '10 关 · 含答案']:
        w2 = font(34, True).getlength(lab)
        if lab.startswith('电子'):
            d.rounded_rectangle([bx, 1150, bx + w2 + 64, 1222], radius=36, fill=GOLD)
            d.text((bx + 32, 1168), lab, font=font(34, True), fill=(28, 43, 64))
        else:
            d.rounded_rectangle([bx, 1150, bx + w2 + 64, 1222], radius=36, outline=(255, 255, 255), width=2)
            d.text((bx + 32, 1168), lab, font=font(34), fill=(255, 255, 255))
        bx += w2 + 64 + 22
    d.text((140, 1590), '广东“3+证书”· 中职生升学复习 · 学案', font=font(30), fill=(201, 219, 240))
    d.text((930, 1590), '第 11 辑 · 2026-12', font=font(30), fill=(201, 219, 240))
    pages.append(im)

    # ---------- 使用说明 · 关卡地图 ----------
    fl = Flow(pages, '使用说明 · 关卡地图')
    f_small = font(28); f_sec = font(34, True); f_body = font(30)
    note = ('这本学案把广东“3+证书”数学考纲的九大板块拆成十关，每关三步走：① 看「动态化解释」——把知识点拆成 4 帧“动画画面”，脑子里让它动起来；② 做「学案 · 填一填」——把关键结论自己写一遍；③ 打「游戏化闯关」——青铜（基础）、白银（进阶）、BOSS（压轴）三档，每档 1 星，满星 3 星。做完三档可在打卡框打勾，写清用时。答案与提示在书末，建议先独立闯关再对答案；配套《动态演示.html》可在手机或电脑上拖动观看每个知识点的动画演示（用浏览器打开即可，无需联网）。')
    ls = wrap(note, f_small, W - 2 * M - 40)
    nh = len(ls) * 46 + 36
    fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + nh], radius=12, fill=CREAM)
    draw_lines(fl.d, M + 20, fl.y + 16, ls, f_small, (90, 90, 90), 46)
    fl.y += nh + 24
    fl.d.rectangle([M, fl.y, W - M, fl.y + 50], fill=NAVY)
    for x, t in zip([M + 12, M + 150, M + 470, M + 900], ['关', '关卡名', '考点（考纲）', '星级']):
        fl.d.text((x, fl.y + 8), t, font=font(28, True), fill=(255, 255, 255))
    fl.y += 50
    for i, it in enumerate(items, 1):
        fl.need(52)
        if i % 2 == 0:
            fl.d.rectangle([M, fl.y, W - M, fl.y + 48], fill=(244, 247, 251))
        fl.d.text((M + 14, fl.y + 8), '%02d' % i, font=font(28, True), fill=NAVY)
        fl.d.text((M + 150, fl.y + 8), '%s · %s' % (it['no'], it['name']), font=font(28), fill=INK)
        fl.d.text((M + 470, fl.y + 8), it['topic'], font=font(28), fill=INK)
        fl.d.text((M + 900, fl.y + 8), '☆ ☆ ☆', font=font(28), fill=AMBER)
        fl.y += 48
    fl.done()

    # ---------- 每关学案 ----------
    f_no = font(32, True); f_frame = font(26, True); f_q = font(30)
    for i, it in enumerate(items, 1):
        fl = Flow(pages, '%s · %s' % (it['no'], it['name']))
        # 目标条
        gl = wrap('通关目标：' + it['goal'], font(28), W - 2 * M - 40)
        gh = len(gl) * 42 + 20
        fl.need(gh + 10)
        fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + gh], radius=10, fill=(233, 241, 252))
        draw_lines(fl.d, M + 18, fl.y + 8, gl, font(28), NAVY, 42)
        fl.y += gh + 14
        # 动态化解释
        fl.d.text((M, fl.y), '【动态化解释】', font=font(34, True), fill=NAVY); fl.y += 50
        for k, step in enumerate(it['dyn'], 1):
            ls = wrap(step, font(29), W - 2 * M - 140)
            bh = len(ls) * 44 + 22
            fl.need(bh + 10)
            fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + bh], radius=12, fill=PALE, outline=(215, 223, 234), width=2)
            fl.d.rounded_rectangle([M + 14, fl.y + 12, M + 112, fl.y + 48], radius=8, fill=NAVY)
            fl.d.text((M + 26, fl.y + 16), '第%d帧' % k, font=f_frame, fill=(255, 255, 255))
            draw_lines(fl.d, M + 126, fl.y + 10, ls, font(29), INK, 44)
            fl.y += bh + 10
        # 口诀
        kl = wrap('口诀：' + it['key'], font(29), W - 2 * M - 40)
        kh = len(kl) * 44 + 18
        fl.need(kh + 10)
        fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + kh], radius=10, fill=(255, 245, 223), outline=(240, 214, 160), width=2)
        draw_lines(fl.d, M + 18, fl.y + 8, kl, font(29), AMBER, 44)
        fl.y += kh + 22
        # 学案 · 填一填
        fl.d.text((M, fl.y), '【学案 · 填一填】', font=font(34, True), fill=NAVY); fl.y += 50
        for k, (q, _a) in enumerate(it['fill'], 1):
            ls = wrap('%d. %s' % (k, q), f_q, W - 2 * M - 20)
            fl.need(len(ls) * 46 + 64)
            fl.y = draw_lines(fl.d, M, fl.y, ls, f_q, INK, 46) + 6
            fl.d.line([(M + 40, fl.y + 34), (W - M - 10, fl.y + 34)], fill=LINE, width=2)
            fl.y += 52
        fl.y += 6
        # 闯关任务
        fl.d.text((M, fl.y), '【游戏化闯关】', font=font(34, True), fill=NAVY); fl.y += 50
        for lv, q, _a in it['tasks']:
            ls = wrap(q, f_q, W - 2 * M - 150)
            bh = len(ls) * 46 + 26
            fl.need(bh + 70)
            col = LV_COLOR.get(lv, NAVY)
            fl.d.rounded_rectangle([M, fl.y + 2, M + 108, fl.y + 42], radius=10, fill=col)
            fl.d.text((M + (108 - font(26, True).getlength(lv)) / 2, fl.y + 6), lv, font=font(26, True), fill=(255, 255, 255))
            fl.y = draw_lines(fl.d, M + 124, fl.y, ls, f_q, INK, 46) + 8
            fl.d.text((M + 10, fl.y), '答：', font=font(28), fill=GREY)
            fl.d.line([(M + 64, fl.y + 34), (W - M - 10, fl.y + 34)], fill=LINE, width=2)
            fl.y += 50
        # 打卡
        fl.need(60)
        fl.d.text((M, fl.y), '通关打卡：  □青铜　□白银　□BOSS　　用时：________　　获得：☆ ☆ ☆', font=font(28, True), fill=GREEN)
        fl.y += 40
        fl.d.line([(M, fl.y), (W - M, fl.y)], fill=LINE, width=2)
        fl.y += 24
        fl.done()

    # ---------- 答案与提示 ----------
    fl = Flow(pages, '答案与提示')
    for i, it in enumerate(items, 1):
        fl.need(260)
        fl.d.text((M, fl.y), '%s · %s（%s）' % (it['no'], it['name'], it['topic']), font=font(32, True), fill=NAVY)
        fl.y += 46
        fa = '　'.join('%d. %s' % (k, a) for k, (_q, a) in enumerate(it['fill'], 1))
        fl.y = para(fl, '填一填：' + fa, font(28), (36, 48, 64), 42)
        for lv, _q, a in it['tasks']:
            fl.y = para(fl, '%s：%s' % (lv, a), font(28), LV_COLOR.get(lv, INK), 42)
        fl.y = para(fl, '提示：' + it['tip'], font(26), AMBER, 40)
        fl.y += 14
        fl.d.line([(M, fl.y), (W - M, fl.y)], fill=LINE, width=1)
        fl.y += 18
    fl.done()

    pdf = os.path.join(OUT, '高职高考数学动态化游戏化学案（学生版）.pdf')
    pages[0].save(pdf, 'PDF', save_all=True, append_images=pages[1:], resolution=150.0)
    print('STUDENT_OK pages=%d bytes=%d' % (len(pages), os.path.getsize(pdf)))
    return pages

# ======================================================================
#  教师版教案
# ======================================================================
def build_teacher(items):
    pages = []
    im = grad(W, H, (30, 22, 64), (60, 36, 110)); d = ImageDraw.Draw(im)
    d.text((140, 270), '道 · 数学教研', font=font(34), fill=(212, 208, 240))
    d.text((140, 400), '高职高考数学', font=font(112, True), fill=(255, 255, 255))
    d.text((140, 540), '动态化游戏化教案', font=font(100, True), fill=(255, 255, 255))
    d.text((140, 720), '十关闯关 · 教师版', font=font(86, True), fill=GOLD)
    d.text((140, 900), '广东“3+证书”考试 · 考纲九大板块 · 十关 · 每关 45 分钟', font=font(34), fill=(222, 218, 246))
    d.text((140, 966), '每关：通关目标 · 45 分钟流程表 · 游戏规则 · 易错提醒 · 答案速查', font=font(33), fill=(232, 229, 250))
    bx = 140
    for lab in ['电子版 PDF', '可打印 · A4', '10 关 · 45 分钟/关']:
        w2 = font(34, True).getlength(lab)
        if lab.startswith('电子'):
            d.rounded_rectangle([bx, 1150, bx + w2 + 64, 1222], radius=36, fill=GOLD)
            d.text((bx + 32, 1168), lab, font=font(34, True), fill=(28, 43, 64))
        else:
            d.rounded_rectangle([bx, 1150, bx + w2 + 64, 1222], radius=36, outline=(255, 255, 255), width=2)
            d.text((bx + 32, 1168), lab, font=font(34), fill=(255, 255, 255))
        bx += w2 + 64 + 22
    d.text((140, 1590), '广东“3+证书”· 中职生升学复习 · 教案', font=font(30), fill=(212, 208, 240))
    d.text((930, 1590), '第 11 辑 · 2026-12', font=font(30), fill=(212, 208, 240))
    pages.append(im)

    # ---------- 游戏规则 · 使用说明 ----------
    fl = Flow(pages, '游戏规则 · 教师使用说明')
    f_small = font(28)
    rules = [
        '一、关卡结构：十关对应考纲九大板块（直线与圆、圆锥曲线各占一关）。每关 45 分钟，学生用《学案（学生版）》同步闯关，教师用本册组织课堂。',
        '二、三档闯关：每关 3 题——青铜（基础，人人能过）、白银（进阶，需动笔）、BOSS（压轴，需综合）。每档 1 星，每关满星 3 星，十关满星 30 星。',
        '三、复活卡（提示卡）：每关每人 2 张，卡壳时可向教师领取“方向提示”（不给答案）。用掉 1 张，该档只能得半星；建议鼓励学生先想再要。',
        '四、组队与计时：4 人一组，青铜独立完成（3 分钟），白银组内互查（6 分钟），BOSS 小组讨论后派代表板演（5 分钟）。每档限时，超时不得星。',
        '五、动态化解释环节：教师打开配套《动态演示.html》（浏览器双击即可，离线可用），拖动滑块边演示边提问；也可以让学生上台拖动并口述“为什么”。',
        '六、评价与小结：每关结束统计小组星数上墙（积分榜）；满星同学担任下一关“小老师”。易错提醒写在黑板右侧，下课前 2 分钟齐读口诀。',
    ]
    for r in rules:
        fl.y = para(fl, r, f_small, (40, 48, 60), 46) + 10
    fl.done()

    # ---------- 每关教案（每关一页，自动分页兜底） ----------
    f_th = font(27, True); f_td = font(26)
    for i, it in enumerate(items, 1):
        fl = Flow(pages, '%s · %s（%s）' % (it['no'], it['name'], it['topic']))
        # 目标
        gl = wrap('通关目标：' + it['goal'], font(27), W - 2 * M - 36)
        gh = len(gl) * 40 + 18
        fl.need(gh)
        fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + gh], radius=10, fill=(233, 241, 252))
        draw_lines(fl.d, M + 16, fl.y + 8, gl, font(27), NAVY, 40)
        fl.y += gh + 14
        # 45 分钟流程表
        fl.d.text((M, fl.y), '45 分钟流程', font=font(32, True), fill=NAVY); fl.y += 46
        cx = [M, M + 180, M + 285, W - M]
        fl.d.rectangle([M, fl.y, W - M, fl.y + 42], fill=NAVY)
        for x, t in zip([cx[0] + 10, cx[1] + 10, cx[2] + 10], ['环节', '时长', '教师活动']):
            fl.d.text((x, fl.y + 6), t, font=f_th, fill=(255, 255, 255))
        fl.y += 42
        for k, (seg, dur, act) in enumerate(it['teach']):
            ls = wrap(act, f_td, cx[3] - cx[2] - 20)
            rh = len(ls) * 38 + 16
            fl.need(rh)
            if k % 2 == 1:
                fl.d.rectangle([M, fl.y, W - M, fl.y + rh], fill=(244, 247, 251))
            fl.d.text((cx[0] + 10, fl.y + 8), seg, font=f_td, fill=INK)
            fl.d.text((cx[1] + 10, fl.y + 8), dur, font=f_td, fill=NAVY)
            draw_lines(fl.d, cx[2] + 10, fl.y + 8, ls, f_td, (40, 48, 60), 38)
            fl.d.line([(M, fl.y + rh), (W - M, fl.y + rh)], fill=LINE, width=1)
            fl.y += rh
        fl.y += 14
        # 动态演示提示
        demo = '动态演示（《动态演示.html》第 %d 关）：%s' % (i, it['dyn'][0])
        fl.y = para(fl, demo, font(26), (60, 72, 90), 40)
        # 易错提醒
        tl = wrap('易错提醒：' + it['tip'], font(27), W - 2 * M - 36)
        th = len(tl) * 40 + 18
        fl.need(th + 8)
        fl.d.rounded_rectangle([M, fl.y, W - M, fl.y + th], radius=10, fill=(255, 245, 223), outline=(240, 214, 160), width=2)
        draw_lines(fl.d, M + 16, fl.y + 8, tl, font(27), AMBER, 40)
        fl.y += th + 16
        # 答案速查
        fl.d.text((M, fl.y), '答案速查', font=font(32, True), fill=NAVY); fl.y += 44
        fa = '　'.join('%d. %s' % (k, a) for k, (_q, a) in enumerate(it['fill'], 1))
        fl.y = para(fl, '填一填：' + fa, font(26), (36, 48, 64), 40)
        for lv, _q, a in it['tasks']:
            fl.y = para(fl, '%s：%s' % (lv, a), font(26), LV_COLOR.get(lv, INK), 40)
        if 'drill' in it:
            fl.y = para(fl, '板书/复盘步骤：' + ' → '.join(it['drill']), font(24), GREY, 36)
        fl.done()

    pdf = os.path.join(OUT, '高职高考数学动态化游戏化教案（教师版）.pdf')
    pages[0].save(pdf, 'PDF', save_all=True, append_images=pages[1:], resolution=150.0)
    print('TEACHER_OK pages=%d bytes=%d' % (len(pages), os.path.getsize(pdf)))
    return pages

# ======================================================================
#  1080 商品图
# ======================================================================
def box(d, x0, y0, x1, y1, fill=(255, 255, 255), outline=None, radius=16):
    d.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=fill, outline=outline, width=2)

def build_imgs(items, student_pages, teacher_pages):
    IMG = os.path.join(OUT, '图'); os.makedirs(IMG, exist_ok=True)
    S = 1080
    # 图1 封面（方）
    im = grad(S, S); d = ImageDraw.Draw(im)
    d.text((72, 70), '道 · 数学教研', font=font(30), fill=(188, 211, 238))
    d.text((72, 140), '高职高考数学', font=font(104, True), fill=(255, 255, 255))
    d.text((72, 268), '动态化游戏化', font=font(96, True), fill=(255, 255, 255))
    d.text((66, 380), '学案 + 教案', font=font(124, True), fill=GOLD)
    d.text((72, 584), '广东“3+证书”· 考纲九大板块 · 十关闯关', font=font(34), fill=(215, 229, 247))
    d.text((72, 640), '学生学案 + 教师教案 + 动态演示（网页可拖动）', font=font(31), fill=(230, 239, 250))
    d.text((72, 696), '每关：动态化解释 4 帧 → 学案填一填 → 青铜/白银/BOSS', font=font(28), fill=(230, 239, 250))
    bx = 72
    for lab in ['电子版', 'PDF+HTML', '10 关 · 含答案']:
        f2 = font(30, lab == '电子版'); tw = f2.getlength(lab)
        d.rounded_rectangle([bx, 776, bx + tw + 52, 842], radius=32, fill=GOLD if lab == '电子版' else (50, 92, 142))
        d.text((bx + 26, 792), lab, font=f2, fill=(28, 43, 64) if lab == '电子版' else (235, 243, 252))
        bx += tw + 52 + 16
    d.text((72, 930), '广东“3+证书”· 中职生升学复习', font=font(27), fill=(201, 219, 240))
    d.text((830, 930), '第 11 辑 · 2026-12', font=font(27), fill=(201, 219, 240))
    d.text((72, 990), '10 关 × 3 档闯关 · 学案/教案双册', font=font(27), fill=(170, 195, 228))
    im.save(os.path.join(IMG, '图1_封面.png'))

    def card_page(title, draw_fn):
        im = Image.new('RGB', (S, S), (244, 247, 251)); d = ImageDraw.Draw(im)
        d.rectangle([62, 70, 74, 140], fill=NAVY)
        d.text((92, 78), title, font=font(42, True), fill=NAVY)
        draw_fn(d)
        d.text((72, 1012), '道 · 数学教研', font=font(26), fill=(139, 155, 176))
        d.text((850, 1012), '2026-12', font=font(26), fill=(139, 155, 176))
        return im

    it = items[0]
    # 图2 学案内页：第 1 关 动态化解释 + 填一填
    def f2(d):
        y = 158
        box(d, 62, y, S - 62, y + 62, fill=(233, 241, 252))
        d.text((84, y + 12), '%s · %s（%s）' % (it['no'], it['name'], it['topic']), font=font(28, True), fill=NAVY)
        y += 78
        d.text((62, y), '【动态化解释】', font=font(30, True), fill=NAVY); y += 46
        for k, step in enumerate(it['dyn'][:3], 1):
            ls = wrap(step, font(24), 830)
            bh = len(ls) * 36 + 18
            box(d, 62, y, S - 62, y + bh, fill=(255, 255, 255), outline=(215, 223, 234))
            d.rounded_rectangle([76, y + 9, 160, y + 41], radius=6, fill=NAVY)
            d.text((86, y + 12), '第%d帧' % k, font=font(21, True), fill=(255, 255, 255))
            draw_lines(d, 174, y + 8, ls, font(24), (36, 44, 54), 36)
            y += bh + 8
        y += 6
        d.text((62, y), '【学案 · 填一填】', font=font(30, True), fill=NAVY); y += 44
        for k, (q, _a) in enumerate(it['fill'], 1):
            ls = wrap('%d. %s' % (k, q), font(24), 930)[:2]
            draw_lines(d, 62, y, ls, font(24), (36, 44, 54), 36); y += len(ls) * 36 + 8
            d.line([(100, y), (S - 80, y)], fill=LINE, width=2); y += 18
    card_page('学案内页：动态化解释 4 帧', f2).save(os.path.join(IMG, '图2_学案内页.png'))

    # 图3 闯关任务（学生版）
    def f3(d):
        y = 160
        d.text((62, y), '%s · %s — 游戏化闯关' % (it['no'], it['name']), font=font(32, True), fill=NAVY); y += 56
        for lv, q, _a in it['tasks']:
            ls = wrap(q, font(26), 840)
            bh = len(ls) * 40 + 70
            box(d, 62, y, S - 62, y + bh)
            col = LV_COLOR.get(lv, NAVY)
            d.rounded_rectangle([80, y + 14, 196, y + 54], radius=8, fill=col)
            d.text((80 + (116 - font(24, True).getlength(lv)) / 2, y + 18), lv, font=font(24, True), fill=(255, 255, 255))
            d.text((216, y + 18), '★ 1 颗星', font=font(24, True), fill=AMBER)
            draw_lines(d, 84, y + 68, ls, font(26), (36, 44, 54), 40)
            d.text((84, y + bh - 40), '答：', font=font(24), fill=GREY)
            d.line([(132, y + bh - 14), (S - 90, y + bh - 14)], fill=LINE, width=2)
            y += bh + 14
        d.text((62, 930), '通关打卡：□青铜 □白银 □BOSS　用时：______　☆ ☆ ☆', font=font(26, True), fill=GREEN)
    card_page('游戏化闯关：青铜 / 白银 / BOSS', f3).save(os.path.join(IMG, '图3_闯关任务.png'))

    # 图4 教师版教案（45 分钟流程）
    def f4(d):
        y = 160
        d.text((62, y), '教师版 · %s · 45 分钟流程' % it['name'], font=font(32, True), fill=NAVY); y += 56
        cx = [62, 62 + 190, 62 + 300, S - 62]
        d.rectangle([62, y, S - 62, y + 48], fill=NAVY)
        for x, t in zip([cx[0] + 10, cx[1] + 10, cx[2] + 10], ['环节', '时长', '教师活动']):
            d.text((x, y + 8), t, font=font(26, True), fill=(255, 255, 255))
        y += 48
        for k, (seg, dur, act) in enumerate(it['teach']):
            ls = wrap(act, font(23), cx[3] - cx[2] - 24)
            rh = len(ls) * 34 + 16
            if k % 2 == 1: d.rectangle([62, y, S - 62, y + rh], fill=(255, 255, 255))
            d.text((cx[0] + 10, y + 8), seg, font=font(23), fill=INK)
            d.text((cx[1] + 10, y + 8), dur, font=font(23), fill=NAVY)
            draw_lines(d, cx[2] + 10, y + 8, ls, font(23), (40, 48, 60), 34)
            d.line([(62, y + rh), (S - 62, y + rh)], fill=LINE, width=1)
            y += rh
        y += 18
        tl = wrap('易错提醒：' + it['tip'], font(24), 920)
        th = len(tl) * 36 + 18
        d.rounded_rectangle([62, y, S - 62, y + th], radius=10, fill=(255, 245, 223))
        draw_lines(d, 80, y + 8, tl, font(24), AMBER, 36)
        y += th + 20
        d.text((62, y), '规则：每档 1 星 · 每关 3 星 · 复活卡 2 张', font=font(24, True), fill=GREEN)
    card_page('教师版教案：45 分钟流程', f4).save(os.path.join(IMG, '图4_教师教案.png'))
    print('IMGS_OK', [os.path.getsize(os.path.join(IMG, n)) for n in ['图1_封面.png', '图2_学案内页.png', '图3_闯关任务.png', '图4_教师教案.png']])

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    items = json.load(io.open(os.path.join(BASE, '学案11_高职高考动态游戏化.json'), encoding='utf-8'))
    assert len(items) == 10, len(items)
    items = clean(items)
    sp = build_student(items)
    tp = build_teacher(items)
    build_imgs(items, sp, tp)