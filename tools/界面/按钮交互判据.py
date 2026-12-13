# -*- coding: utf-8 -*-
"""按钮交互判据 v1.0 | 2026-12-13
对 assets\\dao.html 的按钮做 5 条可量化检查：
  J1 按下反馈：按钮规则里有 :active 且带 transform / translateY
  J2 键盘可见焦点：有 :focus-visible 且给 outline（不许 outline:none 了事）
  J3 禁用态：有 :disabled 且给 opacity ≤0.6
  J4 文字对比度：按钮底色 + 文字色按 WCAG 算 ≥4.5:1（小字 14px 必须 4.5）
  J5 圆角收敛：按钮圆角取值种类 ≤2（不许一颗方一颗圆）
输出末行：BTN|n=5|pass=x|fail=y|PASS/FAIL
"""
import os, re, sys

HTML = r'F:\Daodao\src\_apk\assets\dao.html'


def lum(hexs):
    h = hexs.lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

    def f(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


BASE = '#0d1020'


def solid(txt):
    """把 #hex / rgb() / rgba() / linear-gradient 取第一层，半透明按 BASE 混合成实色。"""
    if not txt:
        return None
    t = txt.strip()
    g = re.match(r'linear-gradient\((.*)\)', t)
    if g:
        inner = g.group(1)
        m = re.search(r'(rgba?\([^)]*\)|#[0-9a-fA-F]{3,6})', inner)
        if not m:
            return None
        t = m.group(1)
    if t.startswith('#'):
        return t
    m = re.match(r'rgba?\(([^)]*)\)', t)
    if not m:
        return None
    parts = [x.strip() for x in m.group(1).split(',')]
    if len(parts) < 3:
        return None
    r, gg, b = [int(float(x)) for x in parts[:3]]
    a = float(parts[3]) if len(parts) > 3 else 1.0
    br, bg_, bb = int(BASE[1:3], 16), int(BASE[3:5], 16), int(BASE[5:7], 16)
    r = int(r * a + br * (1 - a)); gg = int(gg * a + bg_ * (1 - a)); b = int(b * a + bb * (1 - a))
    return '#%02x%02x%02x' % (r, gg, b)


def contrast(a, b):
    la, lb = lum(a), lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def main():
    src = open(HTML, encoding='utf-8').read()
    css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', src, re.S))
    rows = []

    # J1 按下反馈
    act = re.findall(r'([^{}]*button[^{}]*):active\s*\{([^}]*)\}', css)
    ok1 = any(('transform' in body or 'translateY' in body) for _, body in act)
    rows.append(('J1', '按下 :active 有位移/缩放', ok1, ':active 规则 %d 条，带 transform 的 %d 条'
                 % (len(act), sum(1 for _, b in act if 'transform' in b or 'translateY' in b))))

    # J2 焦点
    fv = re.findall(r'([^{}]*button[^{}]*):focus-visible\s*\{([^}]*)\}', css)
    ok2 = any(('outline' in body and 'outline: none' not in body and 'outline:none' not in body)
              for _, body in fv)
    rows.append(('J2', '键盘焦点 :focus-visible 有 outline', ok2, '规则 %d 条' % len(fv)))

    # J3 禁用
    dis = re.findall(r'([^{}]*button[^{}]*):disabled\s*\{([^}]*)\}', css)
    ops = [float(m.group(1)) for _, b in dis for m in [re.search(r'opacity\s*:\s*([\d.]+)', b)] if m]
    ok3 = bool(ops) and max(ops) <= 0.6
    rows.append(('J3', '禁用 :disabled opacity ≤0.6', ok3, '规则 %d 条，最低 %.2f' % (len(dis), min(ops) if ops else 0)))

    # J4 对比度：扫含 background:#xxx 与 color:#xxx 的按钮规则
    pairs, worst = [], None
    merged = {}
    for m in re.finditer(r'([^{}]*button[^{}]*)\{([^}]*)\}', css):
        sel = m.group(1).strip()
        merged[sel] = merged.get(sel, '') + ';' + m.group(2)
    for sel, body in merged.items():
        bg = re.search(r'background(?:-color)?\s*:\s*(rgba?\([^)]*\)|#[0-9a-fA-F]{3,6}|linear-gradient\([^)]*\))', body)
        fg = re.search(r'(?<![-a-z])color\s*:\s*(rgba?\([^)]*\)|#[0-9a-fA-F]{3,6})', body)
        if bg and fg:
            b1, b2 = solid(bg.group(1)), solid(fg.group(1))
            if not b1 or not b2:
                continue
            c = contrast(b2, b1)
            pairs.append((sel[-40:], bg.group(1), fg.group(1), c))
            if worst is None or c < worst[3]:
                worst = pairs[-1]
    ok4 = bool(pairs) and worst[3] >= 4.5
    rows.append(('J4', '按钮文字对比度 ≥4.5', ok4,
                 ('最差 %.2f（%s %s on %s，%d 组）' % (worst[3], worst[0], worst[2], worst[1], len(pairs))) if worst else '未找到底色+文字色成对的按钮规则'))

    # J5 圆角收敛
    radii = set()
    for m in re.finditer(r'([^{}]*button[^{}]*)\{([^}]*)\}', css):
        r = re.search(r'border-radius\s*:\s*([^;]+)', m.group(2))
        if r:
            radii.add(r.group(1).strip())
    ok5 = len(radii) <= 2
    rows.append(('J5', '按钮圆角 ≤2 种', ok5, '%d 种 %s' % (len(radii), sorted(radii))))

    p = sum(1 for r in rows if r[2])
    f = len(rows) - p
    for code, name, ok, detail in rows:
        print(('PASS ' if ok else 'FAIL ') + '%s %s | %s' % (code, name, detail))
    print('BTN|n=%d|pass=%d|fail=%d|%s' % (len(rows), p, f, 'PASS' if f == 0 else 'FAIL'))
    return 0 if f == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
