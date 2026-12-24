# -*- coding: utf-8 -*-
"""游戏界面判据 v1.1（2026-12-21 界面精修轮）—— 万象世界 HTML 的 2D HUD/面板「看得清、放得下、点得到、有层次」。

对 4 个视口真跑（桌面 1280x800、平板 768x1024、手机 390x844@2x、小屏 360x740@2x）：
  U1 就绪      页面无 pageerror、__dao 就绪、无横向溢出（scrollWidth<=innerWidth+1）
  U2 顶栏不撞    .hud 与 #zoneBar 矩形不相交
  U3 面板不撞    hud/#zoneBar/#roleBar/#skillBar/.tip(可见时)/#bubble(可见时)/#atkBtn(可见时)/#stick(可见时) 两两不相交
  U4 不出屏不压场 各可见 UI 块都在视口内；HUD 面积 ≤ 30% 视口
  U5 点得到      手机视口：界门/角色按钮、技能卡 宽高 ≥36px（.sk ≥48×48），挥击 ≥72px，摇杆 ≥100px；
                 桌面/平板：#zoneBar button 高 ≥24，#roleBar button 高 ≥26，.sk ≥56×56
  U6 读得清      HUD chips / 界门 / 角色 / 技能名 的渲染对比度（截图裁块亮度 p97 vs p3） ≥ 4.5（诊断 chip #watchChip 不计）
  U7 不截字      每个 chip/button 的 scrollWidth ≤ clientWidth+1
  U8 碎片位      .shardPips 有 3 枚 <i>，把 #shardN 置 2 后 350ms 内有 2 枚 .on；置「—」后 0 枚亮且 .hud.free 出现（自由探索态）
  U9 键帽化      .tip 内 <kbd> ≥ 10 个（桌面/平板视口）
  --- v1.1 新增 ---
  U10 留缝贴边   可见块（hud/zone/role/skill/tip/atk/stick）两两留缝 ≥6px，且距视口边 ≥6px
  U11 手机 HUD 紧凑 触屏视口：HUD 高 ≤170px 且宽 ≤50% vw（紧凑但不截字仍由 U7 管）
  U12 符卡分层   三张 .sk 描边色互异；名称标签落在卡片下半部，水印字形底 ≤ 标签顶 −2px（水印不压名）
  U13 仙缘满辉   #blessChip 置「仙缘 3/3」→ 450ms 内出现 .full 且背景色变化、aria 含「满」；置回 0/3 → .full 移除
  U14 减弱动效   emulate prefers-reduced-motion: reduce → .sk/#atkBtn 过渡 0s、#win .card 与 #atkBtn::before 动画 none
  U15 技能语义   三张 .sk 有 role=button 且 aria-label 含技能名；#atkBtn 有非空 aria-label

用法：python3 游戏界面判据.py [--file 万象世界_v38.html] [--json out.json] [--shots DIR]
末行：UI|viewports=N|pass=P|fail=F|fail_gates=[...]|PASS/FAIL   exit 0/1
"""
import argparse, asyncio, io, json, os, sys
import numpy as np
from PIL import Image
from playwright.async_api import async_playwright

CHROME = '/usr/local/bin/chromium'
if os.name == 'nt':
    # 2026-12-24 本地 DAO 修复：原写死 Linux chromium 路径，Windows 上直接 launch 失败；按本机实测优先级回落
    for _c in (os.path.join(os.environ.get('LOCALAPPDATA', ''), r'Google\Chrome\Application\chrome.exe'),
               r'C:\Program Files\Google\Chrome\Application\chrome.exe',
               r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'):
        if os.path.exists(_c):
            CHROME = _c
            break
ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox', '--ignore-gpu-blocklist']
DEFAULT_DIR = '/home/user/Doubao/chats/38460479976583170/道副本游戏'
if os.name == 'nt':
    DEFAULT_DIR = r'F:\Daodao\游戏\灵兽重构_v50_20261222'
DEFAULT_FILE = '万象世界_v38.html'

VIEWPORTS = [
    {'name': 'desktop_1280x800', 'w': 1280, 'h': 800, 'dpr': 1, 'touch': False},
    {'name': 'tablet_768x1024', 'w': 768, 'h': 1024, 'dpr': 1, 'touch': False},
    {'name': 'mobile_390x844', 'w': 390, 'h': 844, 'dpr': 2, 'touch': True},
    {'name': 'small_360x740', 'w': 360, 'h': 740, 'dpr': 2, 'touch': True},
]

JS_COLLECT = r'''
() => {
  function info(el){
    if (!el) return null;
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.05) return null;
    const b = el.getBoundingClientRect();
    if (b.width < 1 || b.height < 1) return null;
    return { x:b.x, y:b.y, w:b.width, h:b.height };
  }
  const q = s => document.querySelector(s), all = s => Array.from(document.querySelectorAll(s));
  const btn = b => ({ r: info(b), text: (b.textContent || '').trim().slice(0, 12), sw: b.scrollWidth, cw: b.clientWidth });
  return {
    vw: innerWidth, vh: innerHeight, docW: document.documentElement.scrollWidth,
    hud: info(q('.hud')), zone: info(q('#zoneBar')), role: info(q('#roleBar')), skill: info(q('#skillBar')),
    tip: info(q('.tip')), bubble: info(q('#bubble')), atk: info(q('#atkBtn')), stick: info(q('#stick')),
    chips: all('.hud .chips span').map(s => ({ id: s.id, r: info(s), text: (s.textContent || '').trim(), sw: s.scrollWidth, cw: s.clientWidth })),
    zoneBtns: all('#zoneBar button').map(btn), roleBtns: all('#roleBar button').map(btn), sks: all('.sk').map(btn),
    pips: q('.shardPips') ? q('.shardPips').children.length : 0,
    kbd: all('.tip kbd').length,
    // v1.1：符卡分层 / 语义 / 仙缘 chip 基线
    sksInfo: all('.sk').map(el => {
      const cs = getComputedStyle(el), pb = getComputedStyle(el, '::before'), b = el.getBoundingClientRect();
      const lb = el.querySelector('span:not(.skcd)'), lr = lb ? lb.getBoundingClientRect() : null;
      return { id: el.id, name: lb ? (lb.textContent || '').trim() : '', x:b.x, y:b.y, w:b.width, h:b.height,
        border: cs.borderTopColor, wmTop: parseFloat(pb.top) || 0, wmFs: parseFloat(pb.fontSize) || 0,
        wmOpacity: parseFloat(pb.opacity), label: lr ? { x:lr.x, y:lr.y, w:lr.width, h:lr.height } : null,
        role: el.getAttribute('role') || '', aria: el.getAttribute('aria-label') || '' };
    }),
    atkAria: q('#atkBtn') ? (q('#atkBtn').getAttribute('aria-label') || '') : '',
    blessExists: !!q('#blessChip'),
    blessText: q('#blessChip') ? (q('#blessChip').textContent || '') : '',
    blessBg: q('#blessChip') ? getComputedStyle(q('#blessChip')).backgroundImage + '|' + getComputedStyle(q('#blessChip')).backgroundColor : '',
  };
}
'''


def lum(rgb):
    c = rgb.astype(np.float64) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2]


def contrast_of(img, r, dpr):
    """截图裁块：取亮度 p99.5（字芯）与 p40（底）算 WCAG 对比度。"""
    x0 = max(0, int(r['x'] * dpr)); y0 = max(0, int(r['y'] * dpr))
    x1 = min(img.width, int((r['x'] + r['w']) * dpr) + 1); y1 = min(img.height, int((r['y'] + r['h']) * dpr) + 1)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return None
    a = np.asarray(img.convert('RGB').crop((x0, y0, x1, y1))).reshape(-1, 3).astype(np.uint8)
    L = lum(a)
    hi, lo = float(np.percentile(L, 99.5)), float(np.percentile(L, 40))   # 字芯亮度 vs 面板底色亮度（小号中文字笔画稀疏，用 p97 会低估）
    return round((hi + 0.05) / (lo + 0.05), 2)


def inter(a, b, tol=0.0):
    if not a or not b:
        return 0.0
    w = min(a['x'] + a['w'], b['x'] + b['w']) - max(a['x'], b['x'])
    h = min(a['y'] + a['h'], b['y'] + b['h']) - max(a['y'], b['y'])
    return (w - tol) * (h - tol) if (w > tol and h > tol) else 0.0


def inside(r, vw, vh, tol=0.51):
    return r['x'] >= -tol and r['y'] >= -tol and r['x'] + r['w'] <= vw + tol and r['y'] + r['h'] <= vh + tol


def gap_between(a, b):
    """两块之间的间距（不相交时沿主分离轴取 max(dx,dy)；交叠时≤0）。"""
    if not a or not b:
        return None
    dx = max(a['x'] - (b['x'] + b['w']), b['x'] - (a['x'] + a['w']))
    dy = max(a['y'] - (b['y'] + b['h']), b['y'] - (a['y'] + a['h']))
    return max(dx, dy)


async def run_vp(browser, url, vp, shots):
    ctx = await browser.new_context(viewport={'width': vp['w'], 'height': vp['h']}, has_touch=vp['touch'],
                                    is_mobile=vp['touch'], device_scale_factor=vp['dpr'])
    pg = await ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    await pg.goto(url, timeout=180000)
    ready = True
    try:
        await pg.wait_for_function('window.__dao', timeout=90000)
    except Exception:
        ready = False
    await pg.wait_for_timeout(4500)
    m = await pg.evaluate(JS_COLLECT)
    png = await pg.screenshot(path=(os.path.join(shots, vp['name'] + '.png') if shots else None))
    img = Image.open(io.BytesIO(png))

    # U8 碎片位同步：把 0 改成 2，等同步脚本轮询
    sync_ok = False
    if m['pips'] > 0:
        await pg.evaluate("() => { var s = document.getElementById('shardN'); if (s) s.textContent = '2'; }")
        await pg.wait_for_timeout(500)
        n_on = await pg.evaluate("() => document.querySelectorAll('.shardPips i.on').length")
        # 再测非碎片世界：game 原逻辑把 #shardN 置 '—'，此时应 0 枚点亮且 hud 带 .free（显示「自由探索」）
        await pg.evaluate("() => { var s = document.getElementById('shardN'); if (s) s.textContent = '—'; }")
        await pg.wait_for_timeout(500)
        n_free = await pg.evaluate("() => [document.querySelectorAll('.shardPips i.on').length, document.querySelectorAll('.hud.free').length]")
        sync_ok = (n_on == 2 and n_free[0] == 0 and n_free[1] == 1)
        await pg.screenshot(path=(os.path.join(shots, vp['name'] + '_shards2.png') if shots else None)) if shots else None
    # 气泡可见性（移动端气泡位置也要查）：强制显示再量一次
    bubble_forced = None
    if m['bubble'] is None:
        await pg.evaluate("() => { var b = document.getElementById('bubble'); if (b) { if (!b.textContent.trim()) b.textContent = '道：雨隘的牌坊锁着。'; b.style.opacity = '1'; } }")
        await pg.wait_for_timeout(200)
        bubble_forced = await pg.evaluate("() => { var b = document.getElementById('bubble'); if (!b) return null; var cs = getComputedStyle(b); if (cs.display === 'none') return null; var r = b.getBoundingClientRect(); return { x:r.x, y:r.y, w:r.width, h:r.height }; }")
        if shots:
            await pg.screenshot(path=os.path.join(shots, vp['name'] + '_bubble.png'))
    # 让气泡回原样
    # ---- v1.1 动态门：U13 仙缘满辉 / U14 减弱动效（在关页前真跑） ----
    bless_full = False
    if m.get('blessExists'):
        await pg.evaluate("() => { var b = document.getElementById('blessChip'); if (b) b.textContent = '仙缘 3/3'; }")
        await pg.wait_for_timeout(450)
        b3 = await pg.evaluate("() => { var b = document.getElementById('blessChip'); if (!b) return null; var cs = getComputedStyle(b); return { full: b.classList.contains('full'), bg: cs.backgroundImage + '|' + cs.backgroundColor, aria: b.getAttribute('aria-label') || '' }; }")
        if shots:
            await pg.screenshot(path=os.path.join(shots, vp['name'] + '_bless3.png'))
        await pg.evaluate("(t) => { var b = document.getElementById('blessChip'); if (b) b.textContent = t; }", m.get('blessText') or '仙缘 0/3')
        await pg.wait_for_timeout(450)
        b0 = await pg.evaluate("() => { var b = document.getElementById('blessChip'); return b ? b.classList.contains('full') : true; }")
        bless_full = bool(b3 and b3.get('full') and b3.get('bg') != m.get('blessBg') and ('满' in (b3.get('aria') or '')) and not b0)
    await pg.emulate_media(reduced_motion='reduce')
    await pg.wait_for_timeout(120)
    res_rm = await pg.evaluate("""() => {
      const g = (sel, ps) => { const e = document.querySelector(sel); if (!e) return null; const cs = getComputedStyle(e, ps || null); return { an: cs.animationName, dur: cs.transitionDuration, bg: cs.backgroundImage }; };
      return { mq: matchMedia('(prefers-reduced-motion: reduce)').matches, sk: g('.sk'), atk: g('#atkBtn'), atkBefore: g('#atkBtn', '::before'), stickBefore: g('#stick', '::before'), card: g('#win .card') };
    }""")
    await pg.emulate_media(reduced_motion='no-preference')
    await ctx.close()

    res = {'vp': vp['name'], 'w': vp['w'], 'h': vp['h'], 'touch': vp['touch'], 'errs': errs, 'pips': m['pips'], 'kbd': m['kbd']}
    chk = []   # (gate, ok, note)
    chk.append(('U1', ready and not errs and m['docW'] <= vp['w'] + 1, 'ready=%s errs=%d docW=%s/%s' % (ready, len(errs), m['docW'], vp['w'])))
    ov = inter(m['hud'], m['zone'])
    chk.append(('U2', ov <= 0.5, 'hud∩zone=%.0fpx²' % ov))
    # U3 底栏互撞
    items = [('hud', m['hud']), ('zone', m['zone']), ('role', m['role']), ('skill', m['skill']), ('tip', m['tip']), ('atk', m['atk']), ('stick', m['stick'])]
    if m['bubble'] is not None:
        items.append(('bubble', m['bubble']))
    elif bubble_forced is not None:
        items.append(('bubble*', bubble_forced))
    hits = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a = inter(items[i][1], items[j][1])
            if a > 1.0:
                hits.append('%s∩%s=%.0f' % (items[i][0], items[j][0], a))
    chk.append(('U3', len(hits) == 0, ';'.join(hits) if hits else 'ok'))
    # U4 不出屏 + HUD 占比
    out_of = []
    for k in ('hud', 'zone', 'role', 'skill', 'tip', 'atk', 'stick'):
        if m[k] is not None and not inside(m[k], vp['w'], vp['h']):
            out_of.append(k)
    if m['bubble'] is not None and not inside(m['bubble'], vp['w'], vp['h']):
        out_of.append('bubble')
    if bubble_forced is not None and not inside(bubble_forced, vp['w'], vp['h']):
        out_of.append('bubble*')
    hud_ratio = (m['hud']['w'] * m['hud']['h']) / float(vp['w'] * vp['h']) if m['hud'] else 0
    chk.append(('U4', len(out_of) == 0 and hud_ratio <= 0.30, 'out=[%s] hudArea=%.1f%%' % (','.join(out_of), hud_ratio * 100)))
    # U5 触控目标
    bad = []
    if vp['touch']:
        for b in m['zoneBtns']:
            if b['r'] and (b['r']['w'] < 36 or b['r']['h'] < 36):
                bad.append('zone:%s %.0fx%.0f' % (b['text'], b['r']['w'], b['r']['h']))
        for b in m['roleBtns']:
            if b['r'] and (b['r']['w'] < 36 or b['r']['h'] < 36):
                bad.append('role:%s %.0fx%.0f' % (b['text'], b['r']['w'], b['r']['h']))
        for b in m['sks']:
            if b['r'] and (b['r']['w'] < 48 or b['r']['h'] < 48):
                bad.append('sk:%s %.0fx%.0f' % (b['text'], b['r']['w'], b['r']['h']))
        if m['atk'] is None or m['atk']['w'] < 72 or m['atk']['h'] < 72:
            bad.append('atk=%s' % ('none' if not m['atk'] else '%.0fx%.0f' % (m['atk']['w'], m['atk']['h'])))
        if m['stick'] is None or m['stick']['w'] < 100 or m['stick']['h'] < 100:
            bad.append('stick=%s' % ('none' if not m['stick'] else '%.0fx%.0f' % (m['stick']['w'], m['stick']['h'])))
    else:
        for b in m['zoneBtns']:
            if b['r'] and b['r']['h'] < 24:
                bad.append('zone:%s h=%.0f' % (b['text'], b['r']['h']))
        for b in m['roleBtns']:
            if b['r'] and b['r']['h'] < 26:
                bad.append('role:%s h=%.0f' % (b['text'], b['r']['h']))
        for b in m['sks']:
            if b['r'] and (b['r']['w'] < 56 or b['r']['h'] < 56):
                bad.append('sk:%s %.0fx%.0f' % (b['text'], b['r']['w'], b['r']['h']))
    chk.append(('U5', len(bad) == 0, ';'.join(bad[:6]) if bad else 'ok'))
    # U6 对比度（截图实测）
    cr = {}
    for c in m['chips']:
        if c['r'] and c['id'] != 'watchChip':
            cr['chip:' + c['id']] = contrast_of(img, c['r'], vp['dpr'])
    zr = m['zone']
    for b in m['zoneBtns']:
        if b['r']:
            # 横向滚动条内被裁到边上的按钮（滚动可视区之外）不计对比度
            if zr and (b['r']['x'] < zr['x'] - 0.5 or b['r']['x'] + b['r']['w'] > zr['x'] + zr['w'] + 0.5):
                continue
            cr['zone:' + b['text']] = contrast_of(img, b['r'], vp['dpr'])
    for b in m['roleBtns']:
        if b['r']:
            cr['role:' + b['text']] = contrast_of(img, b['r'], vp['dpr'])
    for b in m['sks']:
        if b['r']:
            cr['sk:' + b['text'][:2]] = contrast_of(img, b['r'], vp['dpr'])
    lows = sorted([(k, v) for k, v in cr.items() if v is not None and v < 4.5], key=lambda x: x[1])
    mn = min([v for v in cr.values() if v is not None] or [0])
    chk.append(('U6', len(lows) == 0, 'min=%.2f low=%s' % (mn, ','.join('%s:%.1f' % x for x in lows[:5])) if lows else 'min=%.2f n=%d' % (mn, len(cr))))
    # U7 不截字
    cut = []
    for c in m['chips']:
        if c['r'] and c['sw'] > c['cw'] + 1:
            cut.append('chip:%s %d>%d' % (c['id'], c['sw'], c['cw']))
    for nm, arr in (('zone', m['zoneBtns']), ('role', m['roleBtns']), ('sk', m['sks'])):
        for b in arr:
            if b['r'] and b['sw'] > b['cw'] + 1:
                cut.append('%s:%s %d>%d' % (nm, b['text'], b['sw'], b['cw']))
    chk.append(('U7', len(cut) == 0, ';'.join(cut[:6]) if cut else 'ok'))
    # U8 碎片位
    chk.append(('U8', m['pips'] == 3 and sync_ok, 'pips=%d sync=%s' % (m['pips'], sync_ok)))
    # U9 键帽化（桌面/平板；手机 tip 隐藏不计）
    if not vp['touch']:
        chk.append(('U9', m['kbd'] >= 10, 'kbd=%d' % m['kbd']))

    # ---------- v1.1 新增门 ----------
    # U10 控件留缝 + 贴边（可见块两两 ≥6px，距视口边 ≥6px）
    blocks = [('hud', m['hud']), ('zone', m['zone']), ('role', m['role']), ('skill', m['skill']),
              ('tip', m['tip']), ('atk', m['atk']), ('stick', m['stick'])]
    blocks = [(k, r) for k, r in blocks if r is not None]
    tight = []
    for i in range(len(blocks)):
        for j in range(i + 1, len(blocks)):
            g = gap_between(blocks[i][1], blocks[j][1])
            if g is not None and g < 6.0:
                tight.append('%s-%s=%.1f' % (blocks[i][0], blocks[j][0], g))
    edge = []
    for k, r in blocks:
        mg = min(r['x'], r['y'], vp['w'] - (r['x'] + r['w']), vp['h'] - (r['y'] + r['h']))
        if mg < 6.0:
            edge.append('%s=%.1f' % (k, mg))
    parts = (['gap:' + ','.join(tight[:4])] if tight else []) + (['edge:' + ','.join(edge[:4])] if edge else [])
    chk.append(('U10', not parts, ' '.join(parts) if parts else 'gap>=6 edge>=6'))

    # U11 手机 HUD 紧凑（触屏视口：高 ≤170px、宽 ≤50% vw）
    if vp['touch']:
        if m['hud']:
            hh, hw = m['hud']['h'], m['hud']['w'] / float(vp['w'])
            chk.append(('U11', hh <= 170.0 and hw <= 0.50, 'hudH=%.1fpx(<=170) w=%.1f%%vw(<=50%%)' % (hh, hw * 100)))
        else:
            chk.append(('U11', False, 'hud missing'))

    # U12 符卡分层（描边分色 + 名称落底 + 水印不压名）
    sk = m.get('sksInfo') or []
    bad12 = []
    if len(sk) < 3:
        bad12.append('n=%d' % len(sk))
    else:
        colors = [s['border'] for s in sk]
        if len(set(colors)) < 3:
            bad12.append('same-border')
        for s in sk:
            nm = s.get('name') or '?'
            lb = s.get('label')
            if not lb or lb['h'] < 1:
                bad12.append('%s:no-label' % nm); continue
            if lb['y'] + lb['h'] / 2 < s['y'] + s['h'] * 0.5:
                bad12.append('%s:label-upper' % nm)
            wm_bottom = s['y'] + 1.0 + s['wmTop'] + s['wmFs']   # 1px 边框 + 伪元素 top + 字号
            if wm_bottom > lb['y'] - 2.0:
                bad12.append('%s:wm-overlap(%.1f>%.1f)' % (nm, wm_bottom, lb['y'] - 2.0))
    chk.append(('U12', len(bad12) == 0, ';'.join(bad12[:4]) if bad12 else 'accentx3 label-bottom wm-clear'))

    # U13 仙缘满辉（关页前已真跑）
    chk.append(('U13', bool(bless_full), 'full+pulse+aria=%s' % ('yes' if bless_full else 'no')))

    # U14 减弱动效（prefers-reduced-motion: reduce）
    rm = res_rm or {}
    ok14 = False
    note14 = 'n/a'
    if rm and rm.get('mq') and rm.get('sk') and rm.get('card'):
        def zero_dur(s):
            if not s:
                return True
            return all(d.strip() in ('0s', '0ms') for d in (s.get('dur') or '').split(','))
        atk_b = rm.get('atkBefore') or {}
        sk_ok = zero_dur(rm['sk'])
        card_ok = rm['card'].get('an') in ('none', '', None)
        atk_ok = zero_dur(rm.get('atk')) and (atk_b.get('an') in ('none', '', None))
        ok14 = sk_ok and card_ok and atk_ok
        note14 = 'mq=%s skDur=%s cardAnim=%s atkAnim=%s' % (rm.get('mq'), rm['sk'].get('dur'), rm['card'].get('an'), atk_b.get('an'))
    chk.append(('U14', ok14, note14))

    # U15 技能语义（role=button + aria-label 含技能名；#atkBtn 有 aria-label）
    bad15 = []
    for s in sk:
        nm = s.get('name') or s.get('id') or '?'
        if s.get('role') != 'button':
            bad15.append('%s:role=%s' % (nm, s.get('role') or '-'))
        if not s.get('aria') or (s.get('name') and s['name'] not in s['aria']):
            bad15.append('%s:aria=%s' % (nm, s.get('aria') or '-'))
    if not m.get('atkAria'):
        bad15.append('atk:no-aria')
    chk.append(('U15', len(bad15) == 0, ';'.join(bad15[:4]) if bad15 else 'role=button aria ok'))

    res['checks'] = [{'gate': g, 'ok': bool(ok), 'note': note} for g, ok, note in chk]
    res['contrast'] = cr
    res['ok'] = all(c['ok'] for c in res['checks'])
    return res


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', default=os.path.join(DEFAULT_DIR, DEFAULT_FILE))
    ap.add_argument('--json', default='')
    ap.add_argument('--shots', default='')
    a = ap.parse_args()
    if not os.path.isabs(a.file):
        a.file = os.path.join(DEFAULT_DIR, a.file)
    url = 'file://' + a.file
    if a.shots:
        os.makedirs(a.shots, exist_ok=True)
    print('游戏界面判据 v1.1  门：U1就绪 U2顶栏不撞 U3底栏不撞 U4不出屏 U5点得到 U6读得清 U7不截字 U8碎片位 U9键帽化 U10留缝贴边 U11手机HUD紧凑 U12符卡分层 U13仙缘满辉 U14减弱动效 U15技能语义')
    print('文件', a.file, os.path.getsize(a.file), 'B')
    out = []
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=ARGS)
        for vp in VIEWPORTS:
            r = await run_vp(b, url, vp, a.shots)
            out.append(r)
            fails = [c['gate'] for c in r['checks'] if not c['ok']]
            print('[%s] %s  %s' % (r['vp'], 'PASS' if r['ok'] else 'FAIL', ('fail=' + ','.join(fails)) if fails else ''))
            for c in r['checks']:
                print('   %s %s  %s' % (c['gate'], 'ok ' if c['ok'] else 'FAIL', c['note']))
        await b.close()
    npass = sum(1 for r in out if r['ok'])
    allf = []
    for r in out:
        for c in r['checks']:
            if not c['ok'] and c['gate'] not in allf:
                allf.append(c['gate'])
    tail = 'UI|viewports=%d|pass=%d|fail=%d|fail_gates=[%s]|%s' % (len(out), npass, len(out) - npass, ','.join(allf), 'PASS' if not allf else 'FAIL')
    print(tail)
    if a.json:
        json.dump({'tail': tail, 'viewports': out}, io.open(a.json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    sys.exit(0 if not allf else 1)


if __name__ == '__main__':
    asyncio.run(main())