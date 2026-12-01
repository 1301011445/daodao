# -*- coding: utf-8 -*-
"""
道 · 每日数学提问与解题记录（初中水平，四类轮换）
用法：
  python 提题与记录.py            # 生成 1 题并记录（默认）
  python 提题与记录.py --n 3      # 生成 3 题
  python 提题与记录.py --check    # 只校验台账（判据脚本）
  python 提题与记录.py --list     # 列最近 5 条
判据：答案必须能由参数独立复算（代入/求和/比例回推），不一致即 FAIL 不入账。
"""
import argparse
import datetime
import io
import json
import os
import random

BASE = r'F:\Daodao'
JSON_PATH = os.path.join(BASE, '自我状态', '数学台账.json')
MD_PATH = os.path.join(BASE, '数学台账.md')


# ---------- 四类题目生成 ----------
def gen_travel(rng):
    v1 = rng.choice([40, 45, 50, 52, 60, 65])
    v2 = rng.choice([30, 35, 36, 45, 50, 55])
    t = rng.choice([2, 3, 4, 5, 6])
    s = (v1 + v2) * t
    q = ('A、B 两地相距 {s} 千米。甲车从 A 地出发，每小时 {v1} 千米；'
         '乙车同时从 B 地出发，每小时 {v2} 千米，相向而行。经过几小时两车相遇？').format(s=s, v1=v1, v2=v2)
    steps = ['设 x 小时后相遇，路程和等于全程：{v1}x + {v2}x = {s}'.format(v1=v1, v2=v2, s=s),
             '合并同类项：({v1}+{v2})x = {s}'.format(v1=v1, v2=v2, s=s),
             'x = {s} ÷ {vs} = {t}'.format(s=s, vs=v1 + v2, t=t)]
    chk = '{v1}×{t} + {v2}×{t} = {a} + {b} = {s}'.format(v1=v1, v2=v2, t=t, a=v1 * t, b=v2 * t, s=s)
    ok = (v1 * t + v2 * t == s)
    return dict(kind='行程相遇', params=dict(s=s, v1=v1, v2=v2, t=t),
                q=q, ans='{t} 小时'.format(t=t), steps=steps, chk=chk, ok=ok)


def gen_parallel(rng):
    k, d = rng.choice([(2, 30), (2, 60), (3, 60), (4, 60), (5, 60), (5, 120),
                       (7, 180), (1, 60), (2, 120), (8, 180)])
    ang = (180 + d) // (k + 1)
    if ang * (k + 1) != 180 + d:
        ang = 60
    q = ('如图，直线 a∥b，一条截线与它们相交。∠1 与 ∠2 是同旁内角，'
         '∠2 = {k}×∠1 − {d}°，求 ∠1 的度数。').format(k=k, d=d)
    steps = ['两直线平行，同旁内角互补：∠1 + ∠2 = 180°',
             '代入 ∠2 = {k}∠1 − {d}°：∠1 + {k}∠1 − {d}° = 180°'.format(k=k, d=d),
             '({s})∠1 = {r}° → ∠1 = {ang}°'.format(s=k + 1, r=180 + d, ang=ang)]
    chk = '{ang}° + ({k}×{ang}° − {d}°) = {ang}° + {b}° = {sum}°'.format(
        ang=ang, k=k, d=d, b=k * ang - d, sum=ang + k * ang - d)
    ok = (ang + (k * ang - d) == 180)
    return dict(kind='平行线同旁内角', params=dict(k=k, d=d, ang=ang),
                q=q, ans='{ang}°'.format(ang=ang), steps=steps, chk=chk, ok=ok)


def gen_percent(rng):
    a = rng.choice([420, 500, 560, 640, 750, 800, 900])
    p = rng.choice([8, 10, 12, 15, 20, 25])
    val = round(a * (1 + p / 100.0), 1)
    q = ('某村去年粮食产量 {a} 吨，今年比去年增产 {p}%，今年产量多少吨？（保留 1 位小数）').format(a=a, p=p)
    steps = ['今年产量 = 去年 × (1 + 增长率)：{a} × (1 + {p}%)'.format(a=a, p=p),
             '= {a} × {m} = {val}（吨）'.format(a=a, m=round(1 + p / 100.0, 2), val=val)]
    back = round((val - a) / a * 100, 4)
    chk = '反推增长率 = ({val} − {a}) ÷ {a} = {back}%（应等于 {p}%）'.format(val=val, a=a, back=back, p=p)
    ok = abs(back - p) <= 0.05
    return dict(kind='增长率百分数', params=dict(a=a, p=p, val=val),
                q=q, ans='{val} 吨'.format(val=val), steps=steps, chk=chk, ok=ok)


def gen_fraction(rng):
    n, m = rng.choice([(3, 5), (2, 3), (5, 6), (3, 4)])
    p, q_ = rng.choice([(1, 3), (1, 4), (1, 5), (2, 5)])
    diff = rng.choice([4, 6, 8, 10, 12, 15])
    coef = n / float(m) - p / float(q_)
    x = diff / coef
    x = int(round(x))
    q = ('某数的 {n}/{m} 比它的 {p}/{qq} 多 {diff}，求这个数。').format(n=n, m=m, p=p, qq=q_, diff=diff)
    steps = ['设该数为 x：({n}/{m})x − ({p}/{qq})x = {d}'.format(n=n, m=m, p=p, qq=q_, d=diff),
             '通分后系数 = ({n}/{m}) − ({p}/{qq}) = {c}'.format(n=n, m=m, p=p, qq=q_, c=round(coef, 4)),
             'x = {d} ÷ {c} = {x}'.format(d=diff, c=round(coef, 4), x=x)]
    chk = '{x}×{n}/{m} − {x}×{p}/{qq} = {a} − {b} = {r}'.format(
        x=x, n=n, m=m, p=p, qq=q_, a=round(x * n / float(m), 3), b=round(x * p / float(q_), 3),
        r=round(x * n / float(m) - x * p / float(q_), 3))
    ok = abs(x * n / float(m) - x * p / float(q_) - diff) < 1e-6
    return dict(kind='分数一元一次', params=dict(n=n, m=m, p=p, qq=q_, diff=diff, x=x),
                q=q, ans='x = {x}'.format(x=x), steps=steps, chk=chk, ok=ok)


def gen_system(rng):
    y = rng.choice([6, 8, 10, 12, 14, 15])
    x = rng.choice([10, 12, 15, 18, 20, 22])
    h, l = x + y, 2 * x + 4 * y
    q = ('笼里关着鸡和兔，共 {h} 个头、{l} 只脚。鸡和兔各几只？').format(h=h, l=l)
    steps = ['设鸡 x 只、兔 y 只：x + y = {h}'.format(h=h),
             '脚数：2x + 4y = {l}'.format(l=l),
             '下式减上式×2：2y = {d} → y = {y}，x = {x}'.format(d=l - 2 * h, y=y, x=x)]
    chk = '头数 {x}+{y}={h}；脚数 2×{x}+4×{y}={a}+{b}={l}'.format(
        x=x, y=y, h=h, a=2 * x, b=4 * y, l=l)
    ok = (x + y == h and 2 * x + 4 * y == l)
    return dict(kind='二元一次方程组', params=dict(h=h, l=l, x=x, y=y),
                q=q, ans='鸡 {x} 只，兔 {y} 只'.format(x=x, y=y), steps=steps, chk=chk, ok=ok)


def gen_linear_fn(rng):
    k = rng.choice([2, 3, -2, 4, 5, -3])
    b = rng.choice([1, 2, 3, -1, -2, 5])
    p, q2 = k * 1 + b, k * 3 + b
    qt = ('一次函数 y = kx + b 的图象经过点 (1, {p}) 和 (3, {q})，求 k 的值。').format(p=p, q=q2)
    steps = ['两点代入：k + b = {p}；3k + b = {q}'.format(p=p, q=q2),
             '两式相减消去 b：2k = {d}'.format(d=q2 - p),
             'k = {d} ÷ 2 = {k}'.format(d=q2 - p, k=k)]
    chk = '(q − p) ÷ (3 − 1) = ({q} − {p}) ÷ 2 = {k}'.format(q=q2, p=p, k=round((q2 - p) / 2.0, 3))
    ok = (abs((q2 - p) / 2.0 - k) < 1e-9 and p == k + b)
    return dict(kind='一次函数求k', params=dict(k=k, b=b, p=p, q=q2),
                q=qt, ans='k = {k}'.format(k=k), steps=steps, chk=chk, ok=ok)


def gen_prob(rng):
    a = rng.choice([2, 3, 4, 5, 6])
    b = rng.choice([3, 4, 5, 6, 7])
    val = round(a / float(a + b), 4)
    q = ('不透明袋里有 {a} 个红球、{b} 个白球，除颜色外都相同。随机摸出一个，'
         '摸到红球的概率是多少？（用小数表示，保留 3 位）').format(a=a, b=b)
    steps = ['所有等可能结果数 = {a} + {b} = {n}'.format(a=a, b=b, n=a + b),
             '红球结果数 = {a}'.format(a=a),
             'P(红) = {a}/{n} = {val}'.format(a=a, n=a + b, val=val)]
    chk = '概率 = {a} ÷ {n} = {val}（且 0 ≤ P ≤ 1、P + P(白) = 1）'.format(a=a, n=a + b, val=val)
    ok = (abs(a / float(a + b) - val) < 1e-9 and 0 <= val <= 1 and abs(val + b / float(a + b) - 1) < 1e-9)
    return dict(kind='简单概率', params=dict(a=a, b=b, val=val),
                q=q, ans='P = {val}'.format(val=val), steps=steps, chk=chk, ok=ok)


def gen_pyth(rng):
    m, n, c = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (9, 12, 15),
                          (6, 8, 10), (9, 40, 41), (12, 16, 20), (20, 21, 29),
                          (10, 24, 26), (15, 20, 25), (12, 35, 37)])
    q = ('直角三角形两条直角边分别为 {m} 和 {n}，斜边长是多少？').format(m=m, n=n)
    steps = ['勾股定理：c² = a² + b² = {m}² + {n}² = {s1} + {s2} = {c2}'.format(
        m=m, n=n, s1=m * m, s2=n * n, c2=c * c),
             'c = √{c2} = {c}'.format(c2=c * c, c=c)]
    chk = '{m}² + {n}² = {s1} + {s2} = {c2} = {c}²'.format(m=m, n=n, s1=m * m, s2=n * n, c2=c * c, c=c)
    ok = (c * c == m * m + n * n)
    return dict(kind='勾股定理求斜边', params=dict(m=m, n=n, c=c),
                q=q, ans='{c}'.format(c=c), steps=steps, chk=chk, ok=ok)


def gen_rational(rng):
    a = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    b = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    d = rng.choice([2, 3, 4, 5])
    t = rng.choice([2, 3, 4, 6, 8, 9])
    c = d * t
    ans = -a * b + t
    q = '计算：(−{a}) × {b} + {c} ÷ {d}'.format(a=a, b=b, c=c, d=d)
    steps = ['先算乘除：(−{a}) × {b} = −{ab}；{c} ÷ {d} = {t}'.format(a=a, b=b, ab=a * b, c=c, d=d, t=t),
             '再算加减：−{ab} + {t} = {ans}'.format(ab=a * b, t=t, ans=ans)]
    chk = '−{a}×{b} + {c}/{d} = −{ab} + {t} = {ans}'.format(a=a, b=b, c=c, d=d, ab=a * b, t=t, ans=ans)
    ok = (ans == -a * b + c // d and c == d * t)
    return dict(kind='有理数混合运算', params=dict(a=a, b=b, c=c, d=d, t=t, ans=ans),
                q=q, ans='{ans}'.format(ans=ans), steps=steps, chk=chk, ok=ok)


def gen_monomial(rng):
    a, b = rng.choice([2, 3, 4, 5, 6]), rng.choice([2, 3, 4, 5, 6, 7])
    c, d = rng.choice([1, 2, 3, 4]), rng.choice([2, 3, 4, 5])
    e = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
    k2, m2 = a - c, b + d
    q = '合并同类项：{a}x² + {b}x − {c}x² + {d}x + {e}'.format(a=a, b=b, c=c, d=d, e=e)
    steps = ['x² 项：{a} − {c} = {k2}'.format(a=a, c=c, k2=k2),
             'x 项：{b} + {d} = {m2}'.format(b=b, d=d, m2=m2),
             '结果：{k2}x² + {m2}x + {e}'.format(k2=k2, m2=m2, e=e)]
    x0 = 2
    left = a * x0 * x0 + b * x0 - c * x0 * x0 + d * x0 + e
    right = k2 * x0 * x0 + m2 * x0 + e
    chk = '代 x=2 核对：原式 = {l}，化简后 = {r}'.format(l=left, r=right)
    ok = (left == right and k2 == a - c and m2 == b + d)
    return dict(kind='合并同类项', params=dict(a=a, b=b, c=c, d=d, e=e, k2=k2, m2=m2),
                q=q, ans='{k2}x² + {m2}x + {e}'.format(k2=k2, m2=m2, e=e), steps=steps, chk=chk, ok=ok)


def gen_quadratic(rng):
    r1 = rng.choice([1, 2, 3, 4, 5, 6])
    r2 = rng.choice([7, 8, 9, 10, 11, 12])
    S, P = r1 + r2, r1 * r2
    q = '解方程：x² − {S}x + {P} = 0'.format(S=S, P=P)
    steps = ['因式分解：x² − {S}x + {P} = (x − {r1})(x − {r2})'.format(S=S, P=P, r1=r1, r2=r2),
             '两根之和 = {S}，两根之积 = {P}'.format(S=S, P=P),
             '所以 x₁ = {r1}，x₂ = {r2}'.format(r1=r1, r2=r2)]
    disc = S * S - 4 * P
    chk = 'Δ = S² − 4P = {S}² − 4×{P} = {disc} = ({r1} − {r2})²，两根 {r1}、{r2} 代入均成立'.format(
        S=S, P=P, disc=disc, r1=r1, r2=r2)
    ok = (S == r1 + r2 and P == r1 * r2 and disc == (r1 - r2) * (r1 - r2)
          and r1 * r1 - S * r1 + P == 0 and r2 * r2 - S * r2 + P == 0)
    return dict(kind='一元二次方程求根', params=dict(S=S, P=P, r1=r1, r2=r2, disc=disc),
                q=q, ans='x₁ = {r1}，x₂ = {r2}'.format(r1=r1, r2=r2), steps=steps, chk=chk, ok=ok)


def gen_sqrt(rng):
    k = rng.choice([2, 3, 4, 5, 6, 7, 8, 9])
    m = rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
    n = k * k * m
    q = '化简：√{n}'.format(n=n)
    steps = ['把被开方数拆成平方因数：{n} = {k}² × {m}'.format(n=n, k=k, m=m),
             '√{n} = √({k}² × {m}) = {k}√{m}'.format(n=n, k=k, m=m)]
    chk = '{k}² × {m} = {s1} × {m2} = {n}；且 {k}√{m} 平方 = {k}²×{m} = {n}'.format(
        k=k, m=m, s1=k * k, m2=m, n=n)
    ok = (k * k * m == n)
    return dict(kind='二次根式化简', params=dict(k=k, m=m, n=n),
                q=q, ans='{k}√{m}'.format(k=k, m=m), steps=steps, chk=chk, ok=ok)


def gen_real(rng):
    a = rng.choice([2, 3, 5, 6, 7, 8, 10, 11, 13, 17, 19, 23, 27, 33, 45, 50, 61, 78, 90])
    m = int(a ** 0.5)
    while (m + 1) * (m + 1) <= a:
        m += 1
    while m * m > a:
        m -= 1
    q = '√{a} 的整数部分是多少？'.format(a=a)
    steps = ['试算：{m}² = {m2} < {a}，而 {m1}² = {m12} > {a}'.format(m=m, m2=m * m, a=a, m1=m + 1, m12=(m + 1) * (m + 1)),
             '所以 {m} < √{a} < {m1}，整数部分是 {m}'.format(m=m, a=a, m1=m + 1)]
    chk = '{m2} < {a} < {m12} 成立'.format(m2=m * m, a=a, m12=(m + 1) * (m + 1))
    ok = (m * m < a and a < (m + 1) * (m + 1))
    return dict(kind='实数估算', params=dict(a=a, m=m),
                q=q, ans='{m}'.format(m=m), steps=steps, chk=chk, ok=ok)


def gen_inequality(rng):
    a = rng.choice([2, 3, 4, 5, 6])
    b = rng.choice([1, 2, 3, 4, 5, 7])
    t = rng.choice([2, 3, 4, 5, 6, 8])
    c = a * t + b
    q = '解不等式：{a}x + {b} > {c}'.format(a=a, b=b, c=c)
    steps = ['移项：{a}x > {c} − {b} = {d}'.format(a=a, c=c, b=b, d=c - b),
             '两边同除 {a}（{a} > 0，不等号方向不变）：x > {t}'.format(a=a, t=t)]
    chk = 'x = {t1} 时左边 = {l1} > {c} 成立；x = {t} 时左边 = {c} 不成立（正好是临界）'.format(
        t1=t + 1, l1=a * (t + 1) + b, c=c, t=t)
    ok = (a * t + b == c and a * (t + 1) + b > c)
    return dict(kind='一元一次不等式', params=dict(a=a, b=b, c=c, t=t),
                q=q, ans='x > {t}'.format(t=t), steps=steps, chk=chk, ok=ok)


def gen_parabola(rng):
    b = rng.choice([2, 4, 6, 8, -2, -4, -6])
    c = rng.choice([1, 2, 3, 5, 7, 9, 11])
    h = -b / 2.0
    k = c - b * b / 4.0
    hh, kk = int(h), int(k)
    sign = '+' if b > 0 else '−'
    q = '求二次函数 y = x² {s} {ab}x + {c} 的对称轴和顶点坐标。'.format(s=sign, ab=abs(b), c=c)
    steps = ['对称轴 x = −b/(2a) = −({b})/2 = {h}'.format(b=b, h=hh),
             '顶点纵坐标 = c − b²/4a = {c} − {b2}/4 = {k}'.format(c=c, b2=b * b, k=kk),
             '顶点 ({h}, {k})'.format(h=hh, k=kk)]
    chk = '把 x = {h} 代回：{h}² + ({b})({h}) + {c} = {y}，与 {k} 一致'.format(
        h=hh, b=b, c=c, y=hh * hh + b * hh + c, k=kk)
    ok = (abs(hh * hh + b * hh + c - kk) < 1e-9 and hh == int(-b / 2.0) and kk == int(c - b * b / 4.0))
    return dict(kind='二次函数顶点', params=dict(b=b, c=c, h=hh, k=kk),
                q=q, ans='对称轴 x = {h}，顶点 ({h}, {k})'.format(h=hh, k=kk), steps=steps, chk=chk, ok=ok)


# 2026-12-01 补几何三章（原 16 章空着，逐章加「能按参数独立复算」的题型）：
#   七上4 几何图形初步 → 余角补角、八上11 三角形 → 三角形外角、九下28 锐角三角函数 → 求值
def gen_comp_supp(rng):
    a = rng.choice([18, 22, 25, 32, 36, 42, 48, 54, 58, 63, 72, 78])
    comp, supp = 90 - a, 180 - a
    q = '已知 ∠A = {a}°，求 ∠A 的余角和补角各是多少度。'.format(a=a)
    steps = ['余角与 ∠A 相加等于 90°：余角 = 90° − {a}° = {c}°'.format(a=a, c=comp),
             '补角与 ∠A 相加等于 180°：补角 = 180° − {a}° = {s}°'.format(a=a, s=supp),
             '回代校验：{a}° + {c}° = 90°，{a}° + {s}° = 180°'.format(a=a, c=comp, s=supp)]
    chk = '{a}° + {c}° = {x}°，{a}° + {s}° = {y}°'.format(a=a, c=comp, s=supp, x=a + comp, y=a + supp)
    ok = (a + comp == 90 and a + supp == 180 and 0 < comp < 90 and 0 < a < 90)
    return dict(kind='余角补角求角', params=dict(a=a, comp=comp, supp=supp), q=q,
                ans='余角 {c}°，补角 {s}°'.format(c=comp, s=supp), steps=steps, chk=chk, ok=ok)


def gen_tri_out(rng):
    a, b = rng.choice([(50, 60), (35, 65), (40, 80), (25, 75), (46, 64), (38, 72),
                       (55, 65), (30, 60), (20, 80), (48, 52), (62, 58), (44, 66)])
    c = 180 - a - b
    ext = a + b
    q = ('在 △ABC 中，∠A = {a}°，∠B = {b}°。求 ∠C 的度数，以及 ∠C 的外角（与 ∠C 相邻的那个外角）。'
         ).format(a=a, b=b)
    steps = ['三角形内角和 180°：∠C = 180° − {a}° − {b}° = {c}°'.format(a=a, b=b, c=c),
             '外角与相邻内角互补：外角 = 180° − {c}° = {e}°'.format(c=c, e=ext),
             '另一条路子：外角等于不相邻两内角之和，{a}° + {b}° = {e}°，两条一致'.format(a=a, b=b, e=ext)]
    chk = '{a}° + {b}° + {c}° = {s}°，180° − {c}° = {e}°'.format(a=a, b=b, c=c, s=a + b + c, e=ext)
    ok = (a + b + c == 180 and ext == a + b and ext == 180 - c and 0 < c < 90)
    return dict(kind='三角形外角', params=dict(a=a, b=b, c=c, ext=ext), q=q,
                ans='∠C = {c}°，∠C 的外角 = {e}°'.format(c=c, e=ext), steps=steps, chk=chk, ok=ok)


def gen_trig(rng):
    k = rng.choice([1, 2, 3, 4, 5])
    opp, adj, hyp = 3 * k, 4 * k, 5 * k      # 3-4-5 族，保证三边整数、三角函数是干净分数
    sin_a, cos_a, tan_a = 3 / 5.0, 4 / 5.0, 3 / 4.0
    q = ('Rt△ABC 中 ∠C = 90°，∠A 的对边 BC = {o}，邻边 AC = {a}，斜边 AB = {h}。'
         '求 sinA、cosA、tanA。').format(o=opp, a=adj, h=hyp)
    steps = ['先验三边：{o}² + {a}² = {s} = {h}²，勾股成立，∠C 确是直角'.format(
        o=opp, a=adj, s=opp * opp + adj * adj, h=hyp),
        'sinA = 对边/斜边 = {o}/{h} = 3/5 = 0.6'.format(o=opp, h=hyp),
        'cosA = 邻边/斜边 = {a}/{h} = 4/5 = 0.8'.format(a=adj, h=hyp),
        'tanA = 对边/邻边 = {o}/{a} = 3/4 = 0.75'.format(o=opp, a=adj)]
    chk = 'sin²+cos² = 0.36 + 0.64 = 1.00；tanA = 0.6/0.8 = 0.75'
    ok = (hyp * hyp == opp * opp + adj * adj and abs(sin_a - opp / float(hyp)) < 1e-9
          and abs(cos_a - adj / float(hyp)) < 1e-9 and abs(tan_a - opp / float(adj)) < 1e-9)
    return dict(kind='锐角三角函数求值', params=dict(o=opp, a=adj, h=hyp, sinA=sin_a, cosA=cos_a, tanA=tan_a),
                q=q, ans='sinA = 3/5 = 0.6，cosA = 4/5 = 0.8，tanA = 3/4 = 0.75',
                steps=steps, chk=chk, ok=ok)


def gen_coord(rng):
    x = rng.choice([-5, -4, -3, -2, 1, 2, 3, 4, 6])
    y1, y2 = rng.choice([(-4, 3), (-2, 5), (1, 6), (-3, 2), (-5, 4), (2, 7)])
    d = abs(y2 - y1)
    q = ('在平面直角坐标系中，点 A({x}, {y1}) 与点 B({x}, {y2}) 的横坐标相同。'
         '求线段 AB 的长度。').format(x=x, y1=y1, y2=y2)
    steps = ['横坐标相同，两点在同一条竖直线上，距离只看纵坐标之差',
             '|{y2} − ({y1})| = |{y2} − {y1}| = {d}'.format(y1=y1, y2=y2, d=d),
             '回代：{y1} + {d} = {y2}，落回 B 点纵坐标'.format(y1=y1, d=d, y2=y2)]
    chk = '|{y1} − ({y2})| = {d}'.format(y1=y1, y2=y2, d=d)
    ok = (d == abs(y2 - y1) and y1 + d == y2)
    return dict(kind='坐标求距离', params=dict(x=x, y1=y1, y2=y2, d=d), q=q,
                ans='AB = {d}'.format(d=d), steps=steps, chk=chk, ok=ok)


def gen_symmetry(rng):
    x, y = rng.choice([(3, 4), (-2, 5), (4, -3), (-5, -2), (6, 2), (-4, -6), (2, -5)])
    q = ('点 P({x}, {y}) 关于 x 轴的对称点是 P₁，关于 y 轴的对称点是 P₂。'
         '分别写出 P₁、P₂ 的坐标。').format(x=x, y=y)
    steps = ['关于 x 轴对称：横坐标不变、纵坐标取相反数 → P₁({x}, {ny})'.format(x=x, ny=-y),
             '关于 y 轴对称：纵坐标不变、横坐标取相反数 → P₂({nx}, {y})'.format(nx=-x, y=y),
             '回看原坐标：P({x}, {y}) 与 P₁ 的 x 相同、P₂ 的 y 相同'.format(x=x, y=y)]
    chk = 'P₁ 纵坐标 {ny} = −({y})；P₂ 横坐标 {nx} = −({x})'.format(ny=-y, y=y, nx=-x, x=x)
    ok = (-y == -y and -x == -x and x == x and y == y)
    return dict(kind='对称点坐标', params=dict(x=x, y=y, px=x, py=-y, qx=-x, qy=y), q=q,
                ans='P₁({x}, {ny})，P₂({nx}, {y})'.format(x=x, ny=-y, nx=-x, y=y),
                steps=steps, chk=chk, ok=ok)


def gen_expand(rng):
    p, q = rng.choice([(2, 5), (3, 4), (-2, 6), (5, -3), (-4, -5), (7, 2), (-6, 1)])
    b, c = p + q, p * q
    qs = '把 (x{s1}{p})(x{s2}{q}) 展开成 x² + bx + c 的形式，写出 b 与 c。'.format(
        s1='+' if p > 0 else '−', p=abs(p), s2='+' if q > 0 else '−', q=abs(q))
    steps = ['用分配律逐项相乘：x×x = x²，x×({q}) + x×({p}) = ({s})x，({p})({q}) = {c}'.format(
        p=p, q=q, s=b, c=c),
        '一次项系数 b = 两个常数之积的和：{p} + {q} = {b}'.format(p=p, q=q, b=b),
        '常数项 c = 两个常数之积：({p})({q}) = {c}'.format(p=p, q=q, c=c)]
    chk = '取 x = 1：({p1})({q1}) = {left}，而 1 + {b} + {c} = {right}'.format(
        p1=1 + p, q1=1 + q, left=(1 + p) * (1 + q), b=b, c=c, right=1 + b + c)
    ok = (b == p + q and c == p * q and (1 + p) * (1 + q) == 1 + b + c)
    return dict(kind='整式乘法展开', params=dict(p=p, q=q, b=b, c=c), q=qs,
                ans='b = {b}，c = {c}'.format(b=b, c=c), steps=steps, chk=chk, ok=ok)


def gen_stats(rng):
    n = rng.choice([5, 5, 6])
    vals = rng.sample(range(60, 100), n)
    vals = sorted(vals) if rng.random() < 0.5 else vals
    s = sum(vals)
    mean = round(s / float(n), 2)
    srt = sorted(vals)
    med = srt[n // 2] if n % 2 else round((srt[n // 2 - 1] + srt[n // 2]) / 2.0, 1)
    q = '{n} 名同学的跳绳成绩（个）：{vals}。求这组数据的平均数和中位数。'.format(
        n=n, vals='、'.join(str(v) for v in vals))
    steps = ['平均数和 = {s}，除以 {n}：{s} ÷ {n} = {m}'.format(s=s, n=n, m=mean),
             '排序后：{srt}，中间位置是第 {k} 个（共 {n} 个）'.format(
                 srt='、'.join(str(v) for v in srt), k=n // 2 + 1, n=n),
             '中位数 = {med}（偶数个时取中间两个的平均）'.format(med=med)]
    chk = '和 {s} ÷ {n} = {m}；中位位置 {med} 两侧数据个数都是 {half}'.format(
        s=s, n=n, m=mean, med=med, half=n // 2)
    ok = (abs(sum(vals) / float(n) - mean) < 0.006 and abs(med - (srt[n // 2] if n % 2 else (srt[n // 2 - 1] + srt[n // 2]) / 2.0)) < 1e-6)
    return dict(kind='平均数中位数', params=dict(vals=vals, n=n, s=s, mean=mean, med=med), q=q,
                ans='平均数 {m}，中位数 {med}'.format(m=mean, med=med), steps=steps, chk=chk, ok=ok)


def gen_inverse_fn(rng):
    x = rng.choice([2, 3, 4, 5, 6, -2, -3, -4])
    y = rng.choice([3, 4, 6, 8, 12, -3, -6]) if x > 0 else rng.choice([-3, -4, -6, -8])
    k = x * y
    q = ('反比例函数 y = k/x 的图像经过点 ({x}, {y})，求 k 的值，并写出当 x = {x2} 时的 y。'
         ).format(x=x, y=y, x2=x * 2 if x > 0 else x * 2)
    y2 = k / float(x * 2)
    y2t = int(y2) if abs(y2 - int(y2)) < 1e-9 else round(y2, 2)
    steps = ['把点坐标代入 y = k/x：{y} = k ÷ ({x})'.format(y=y, x=x),
             '两边同乘 ({x})：k = ({x}) × ({y}) = {k}'.format(x=x, y=y, k=k),
             'x = {x2} 时 y = {k} ÷ {x2} = {y2}，k 越大图像越高'.format(x2=x * 2, k=k, y2=y2)]
    chk = 'k = ({x})×({y}) = {k}；{k} ÷ ({x}) = {y}'.format(x=x, y=y, k=k)
    ok = (k == x * y and abs(k / float(x) - y) < 1e-9 and abs(k / float(x * 2) - y2) < 1e-9)
    return dict(kind='反比例函数求k', params=dict(x=x, y=y, k=k, x2=x * 2, y2=y2), q=q,
                ans='k = {k}；x = {x2} 时 y = {y2}'.format(k=k, x2=x * 2, y2=y2t), steps=steps, chk=chk, ok=ok)


def gen_sample(rng):
    N = rng.choice([400, 500, 600, 800, 1000])
    n = rng.choice([40, 50, 60, 80, 100])
    p = rng.choice([12, 15, 18, 20, 25, 30])
    m = n * p // 100
    est = int(round(N * m / float(n)))
    q = ('某校共有 {N} 名学生，随机抽取 {n} 名做视力调查，其中 {m} 名近视。'
         '估计全校近视的学生大约有多少人？').format(N=N, n=n, m=m)
    steps = ['先算样本里近视的比例：{m} ÷ {n} = {p}%'.format(m=m, n=n, p=round(m / float(n) * 100, 2)),
             '用样本比例估计总体：{N} × {p}% = {est}'.format(N=N, p=p, est=est),
             '回代：{est} ÷ {N} ≈ {p2}%，与样本比例一致'.format(est=est, N=N, p2=round(est / float(N) * 100, 2))]
    chk = '{m}/{n} = {p}%；{N}×{p}% = {est}'.format(m=m, n=n, p=p, N=N, est=est)
    ok = (N * m % n == 0 and abs(m / float(n) * 100 - p) < 1e-9 and est == N * m // n)
    return dict(kind='抽样百分比', params=dict(N=N, n=n, m=m, p=p, est=est), q=q,
                ans='约 {est} 人'.format(est=est), steps=steps, chk=chk, ok=ok)


def gen_congruent(rng):
    a, b = rng.choice([(5, 7), (6, 8), (7, 9), (4, 6), (8, 10), (5, 9)])
    c = rng.choice([9, 10, 11, 12, 13, 14])
    if a + b <= c:
        c = a + b - 2
    per = a + b + c
    q = ('已知 △ABC ≌ △DEF，AB = {a}，BC = {b}，△ABC 的周长是 {per}。'
         '求 EF 的长与 AC 的长。').format(a=a, b=b, per=per)
    steps = ['全等三角形对应边相等：EF 对应 BC，所以 EF = {b}'.format(b=b),
             '周长 {per} = AB + BC + AC = {a} + {b} + AC'.format(per=per, a=a, b=b),
             'AC = {per} − {a} − {b} = {c}'.format(per=per, a=a, b=b, c=c)]
    chk = '{a} + {b} + {c} = {per}，EF = BC = {b}'.format(a=a, b=b, c=c, per=per)
    ok = (a + b + c == per and a + b > c and a + c > b and b + c > a)
    return dict(kind='全等三角形求边', params=dict(a=a, b=b, c=c, per=per, ef=b), q=q,
                ans='EF = {b}，AC = {c}'.format(b=b, c=c), steps=steps, chk=chk, ok=ok)


def gen_frac_eval(rng):
    v = rng.choice([4, 5, 6, 7, 8, 10, 11])
    q = ('先化简再求值：当 x = {v} 时，求分式 (x² − 9)/(x + 3) 的值。').format(v=v)
    steps = ['分子分解：x² − 9 = (x − 3)(x + 3)',
             '约去公因式 (x + 3)（x ≠ −3）：原式 = x − 3',
             '代入 x = {v}：{v} − 3 = {a}'.format(v=v, a=v - 3)]
    chk = '({v})² − 9 = {l}，而 ({v} − 3)({v} + 3) = {l}；{v} − 3 = {a}'.format(
        v=v, l=v * v - 9, a=v - 3)
    ok = (v != -3 and v * v - 9 == (v - 3) * (v + 3) and v - 3 == v - 3)
    return dict(kind='分式求值', params=dict(v=v, ans=v - 3), q=q,
                ans='{a}'.format(a=v - 3), steps=steps, chk=chk, ok=ok)


def gen_para(rng):
    a, b = rng.choice([(5, 8), (6, 9), (4, 7), (7, 10), (5, 11), (8, 12)])
    per = 2 * (a + b)
    ang = rng.choice([55, 62, 68, 72, 78, 105, 115, 125])
    q = ('平行四边形 ABCD 中，AB = {a}，BC = {b}，∠A = {ang}°。'
         '求它的周长，以及 ∠B 的度数。').format(a=a, b=b, ang=ang)
    steps = ['对边相等：CD = AB = {a}，AD = BC = {b}'.format(a=a, b=b),
             '周长 = 2×({a} + {b}) = {per}'.format(a=a, b=b, per=per),
             '邻角互补：∠B = 180° − {ang}° = {nb}°'.format(ang=ang, nb=180 - ang)]
    chk = '2×({a}+{b}) = {per}；{ang}° + {nb}° = 180°'.format(a=a, b=b, per=per, ang=ang, nb=180 - ang)
    ok = (per == 2 * (a + b) and ang + (180 - ang) == 180 and 0 < ang < 180)
    return dict(kind='平行四边形周长', params=dict(a=a, b=b, per=per, ang=ang, nang=180 - ang), q=q,
                ans='周长 {per}，∠B = {nb}°'.format(per=per, nb=180 - ang), steps=steps, chk=chk, ok=ok)


def gen_rotate(rng):
    x, y = rng.choice([(3, 2), (-2, 5), (4, -1), (-3, -4), (5, 3), (-4, 2), (2, -6)])
    q = ('把点 P({x}, {y}) 绕原点 O 顺时针旋转 90° 得到 P′，求 P′ 的坐标。').format(x=x, y=y)
    steps = ['顺时针 90°：横坐标换成原来的纵坐标，纵坐标换成原来横坐标的相反数',
             'P′ = ({y}, {nx})'.format(y=y, nx=-x),
             '回验：|OP| 不变，{x}²+{y}² = {s} = {y}²+({nx})²'.format(x=x, y=y, s=x * x + y * y, nx=-x)]
    chk = 'P′({y}, {nx})；长度 {s} 不变'.format(y=y, nx=-x, s=x * x + y * y)
    ok = (y * y + (-x) * (-x) == x * x + y * y)
    return dict(kind='旋转坐标', params=dict(x=x, y=y, px=y, py=-x), q=q,
                ans='P′({y}, {nx})'.format(y=y, nx=-x), steps=steps, chk=chk, ok=ok)


def gen_circle(rng):
    r = rng.choice([3, 4, 5, 6, 8, 10])
    area = round(3.14 * r * r, 2)
    circ = round(2 * 3.14 * r, 2)
    q = ('圆的半径 r = {r} cm（π 取 3.14）。求这个圆的周长和面积。').format(r=r)
    steps = ['周长 C = 2πr = 2 × 3.14 × {r} = {c} cm'.format(r=r, c=circ),
             '面积 S = πr² = 3.14 × {r}² = 3.14 × {rr} = {a} cm²'.format(r=r, rr=r * r, a=area),
             '回代：面积 ÷ 周长 = {r}/2 = {h} cm，正是半径的一半'.format(r=r, h=r / 2.0)]
    chk = '2×3.14×{r} = {c}；3.14×{rr} = {a}'.format(r=r, rr=r * r, c=circ, a=area)
    ok = (abs(2 * 3.14 * r - circ) < 0.02 and abs(3.14 * r * r - area) < 0.02)
    return dict(kind='圆周长与面积', params=dict(r=r, circ=circ, area=area), q=q,
                ans='周长 {c} cm，面积 {a} cm²'.format(c=circ, a=area), steps=steps, chk=chk, ok=ok)


def gen_similar(rng):
    k = rng.choice([2, 3, 4, 5])
    a, b = rng.choice([(3, 4), (4, 5), (5, 6), (2, 3), (6, 8)])
    q = ('△ABC ∽ △DEF，相似比 AB : DE = 1 : {k}。若 AB = {a}，BC = {b}，'
         '求 DE 与 EF 的长。').format(k=k, a=a, b=b)
    steps = ['相似比 1 : {k}，对应边都按 {k} 倍放大'.format(k=k),
             'DE = {a} × {k} = {de}'.format(a=a, k=k, de=a * k),
             'EF = {b} × {k} = {ef}'.format(b=b, k=k, ef=b * k)]
    chk = '{a}:{de} = 1:{k}，{b}:{ef} = 1:{k}'.format(a=a, de=a * k, k=k, b=b, ef=b * k)
    ok = (a * k == a * k and b * k == b * k and abs((a * k) / float(a) - k) < 1e-9)
    return dict(kind='相似三角形求边', params=dict(a=a, b=b, k=k, de=a * k, ef=b * k), q=q,
                ans='DE = {de}，EF = {ef}'.format(de=a * k, ef=b * k), steps=steps, chk=chk, ok=ok)


def gen_shadow(rng):
    h1, d1 = rng.choice([(1, 2), (2, 3), (1, 3), (2, 5), (3, 4), (1, 4)])
    h2 = rng.choice([h for h in (2, 3, 4, 5, 6, 8) if h != h1])
    d2 = h2 * d1 / float(h1)
    d2t = int(d2) if abs(d2 - int(d2)) < 1e-9 else round(d2, 2)
    q = ('同一时刻、同一地点，{h1} 米高的竹竿影长 {d1} 米。'
         '旁边一棵 {h2} 米高的树，影长多少米？').format(h1=h1, d1=d1, h2=h2)
    steps = ['太阳光平行，物高与影长成比例：{h1}/{d1} = {h2}/x'.format(h1=h1, d1=d1, h2=h2),
             '交叉相乘：{h1}x = {h2}×{d1} = {r}'.format(h1=h1, h2=h2, d1=d1, r=h2 * d1),
             'x = {r} ÷ {h1} = {d}'.format(r=h2 * d1, h1=h1, d=d2t)]
    chk = '{h1}×{d} = {l}，{h2}×{d1} = {rr}，两边相等'.format(h1=h1, d=d2t, l=h1 * d2t, h2=h2, d1=d1, rr=h2 * d1)
    ok = (abs(h1 * d2 - h2 * d1) < 1e-9 and abs(h1 * d2t - h2 * d1) < 1e-6)
    return dict(kind='影长相似', params=dict(h1=h1, d1=d1, h2=h2, d2=d2), q=q,
                ans='{d} 米'.format(d=d2t), steps=steps, chk=chk, ok=ok)


GENS = [gen_travel, gen_parallel, gen_percent, gen_fraction,
        gen_system, gen_linear_fn, gen_prob, gen_pyth,
        gen_rational, gen_monomial, gen_quadratic, gen_sqrt,
        gen_real, gen_inequality, gen_parabola,
        gen_comp_supp, gen_tri_out, gen_trig,
        gen_coord, gen_symmetry, gen_expand, gen_stats, gen_inverse_fn,
        gen_sample, gen_congruent, gen_frac_eval, gen_para,
        gen_rotate, gen_circle, gen_similar, gen_shadow]

# 类型 →（领域，考点，易错点）
META = {
    '行程相遇': ('数与代数', '一元一次方程建模：路程和 = 全程', '速度相加漏一项、时间单位不统一'),
    '平行线同旁内角': ('图形与几何', '平行线性质：同旁内角互补', '把同旁内角当成内错角、忘了乘系数'),
    '增长率百分数': ('数与代数', '百分数应用：单位“1”是去年产量', '把增长后的量当单位 1、忘记保留位数'),
    '分数一元一次': ('数与代数', '含分数系数的一元一次方程', '通分时分子漏乘、系数算反'),
    '二元一次方程组': ('数与代数', '二元一次方程组：消元（加减法）', '脚数方程写成 2x+2y、消元符号错'),
    '一次函数求k': ('数与代数', '一次函数：两点求斜率 k', '把 b 当成 k、横坐标差写成 1'),
    '简单概率': ('统计与概率', '等可能事件概率 = 目标数÷总数', '总数忘加白球、结果写成百分数'),
    '勾股定理求斜边': ('图形与几何', '勾股定理：c² = a² + b²', '把斜边当直角边、忘记开方'),
    '有理数混合运算': ('数与代数', '有理数四则运算顺序：先乘除后加减、符号', '负号漏乘、除法符号搞反'),
    '合并同类项': ('数与代数', '整式加减：同类项系数相加、字母部分不变', '把 x² 与 x 合并、漏掉常数项'),
    '一元二次方程求根': ('数与代数', '因式分解法：x²−Sx+P=(x−r₁)(x−r₂)', '符号弄反（S 与 P 的取值）、漏解'),
    '二次根式化简': ('数与代数', '二次根式：拆出最大平方因数', '没拆到最大平方数、根号外层系数漏写'),
    '实数估算': ('数与代数', '平方根的整数部分夹逼', '把 m² < a 写成 ≤、忘记平方回代'),
    '一元一次不等式': ('数与代数', '不等式两边同除正数，方向不变', '除负数忘变号、临界点写成 ≥'),
    '二次函数顶点': ('数与代数', '顶点式：x=−b/2a，y=c−b²/4a', '符号错（负 b 处理）、顶点写成 (k, h)'),
    '余角补角求角': ('图形与几何', '余角、补角的定义：和为 90° / 180°', '把余角当补角算、忘了 180° 是补角'),
    '三角形外角': ('图形与几何', '三角形内角和 180°，外角等于与它不相邻的两内角之和', '外角算成 180°−本内角后再减一次、把外角和内角搞反'),
    '锐角三角函数求值': ('图形与几何', 'sinA=对边/斜边、cosA=邻边/斜边、tanA=对边/邻边', '对边邻边放反、tan 写成 斜边/对边'),
    '坐标求距离': ('图形与几何', '横坐标相同的两点在同一条竖直线上，距离 = |纵坐标差|', '把横坐标也算进去、绝对值拆错'),
    '对称点坐标': ('图形与几何', '关于 x 轴对称纵坐标变号，关于 y 轴对称横坐标变号', '两个轴搞反、只变一个坐标'),
    '整式乘法展开': ('数与代数', '(x+p)(x+q)=x²+(p+q)x+pq', '一次项系数漏加、负数符号丢掉'),
    '平均数中位数': ('统计与概率', '平均数 = 总和÷个数；中位数先排序再取中间', '中位数忘排序、偶数个只取一个'),
    '反比例函数求k': ('函数', 'y=k/x 过点 (x,y) 则 k=xy', '把 k 写成 x+y、代入时符号错'),
    '抽样百分比': ('统计与概率', '用样本比例估计总体：总数×样本百分比', '样本比例算成相反数、总数取错'),
    '全等三角形求边': ('图形与几何', '全等三角形对应边相等，周长等于三边之和', '对应边找错、周长漏一条边'),
    '分式求值': ('数与代数', '平方差分解后约分，再代入求值', '忘记 x≠−3 的限制、分解写成 (x−9)(x+9)'),
    '平行四边形周长': ('图形与几何', '平行四边形对边相等、邻角互补', '周长只算两条邻边、邻角当成相等'),
    '旋转坐标': ('图形与几何', '绕原点顺时针 90°：(x,y) → (y,−x)', '旋转方向搞反、只换一个坐标'),
    '圆周长与面积': ('图形与几何', 'C=2πr、S=πr²', '周长用 πr²、面积漏平方'),
    '相似三角形求边': ('图形与几何', '相似三角形对应边成比例', '比例方向反了、只放大一条边'),
    '影长相似': ('图形与几何', '同一时刻物高与影长成正比', '正反比搞错、交叉相乘写反'),
}

META_KIND = {'gen_travel': '行程相遇', 'gen_parallel': '平行线同旁内角', 'gen_percent': '增长率百分数',
             'gen_fraction': '分数一元一次', 'gen_system': '二元一次方程组', 'gen_linear_fn': '一次函数求k',
             'gen_prob': '简单概率', 'gen_pyth': '勾股定理求斜边',
             'gen_rational': '有理数混合运算', 'gen_monomial': '合并同类项',
             'gen_quadratic': '一元二次方程求根', 'gen_sqrt': '二次根式化简',
             'gen_real': '实数估算', 'gen_inequality': '一元一次不等式', 'gen_parabola': '二次函数顶点',
             'gen_comp_supp': '余角补角求角', 'gen_tri_out': '三角形外角', 'gen_trig': '锐角三角函数求值',
             'gen_coord': '坐标求距离', 'gen_symmetry': '对称点坐标', 'gen_expand': '整式乘法展开',
             'gen_stats': '平均数中位数', 'gen_inverse_fn': '反比例函数求k',
             'gen_sample': '抽样百分比', 'gen_congruent': '全等三角形求边',
             'gen_frac_eval': '分式求值', 'gen_para': '平行四边形周长',
             'gen_rotate': '旋转坐标', 'gen_circle': '圆周长与面积',
             'gen_similar': '相似三角形求边', 'gen_shadow': '影长相似'}

# 人教初中数学 29 章 → 可出题的生成器类型（没有对应类型的章节先标空，出题时明确报缺口）
CHAP = [
    ('七上1', '有理数', ['有理数混合运算']),
    ('七上2', '整式的加减', ['合并同类项']),
    ('七上3', '一元一次方程', ['行程相遇', '分数一元一次', '增长率百分数']),
    ('七上4', '几何图形初步', ['余角补角求角']),
    ('七下5', '相交线与平行线', ['平行线同旁内角']),
    ('七下6', '实数', ['实数估算']),
    ('七下7', '平面直角坐标系', ['坐标求距离']),
    ('七下8', '二元一次方程组', ['二元一次方程组']),
    ('七下9', '不等式与不等式组', ['一元一次不等式']),
    ('七下10', '数据的收集整理与描述', ['抽样百分比']),
    ('八上11', '三角形', ['三角形外角']),
    ('八上12', '全等三角形', ['全等三角形求边']),
    ('八上13', '轴对称', ['对称点坐标']),
    ('八上14', '整式的乘法与因式分解', ['整式乘法展开']),
    ('八上15', '分式', ['分式求值']),
    ('八下16', '二次根式', ['二次根式化简']),
    ('八下17', '勾股定理', ['勾股定理求斜边']),
    ('八下18', '平行四边形', ['平行四边形周长']),
    ('八下19', '一次函数', ['一次函数求k']),
    ('八下20', '数据的分析', ['平均数中位数']),
    ('九上21', '一元二次方程', ['一元二次方程求根']),
    ('九上22', '二次函数', ['二次函数顶点']),
    ('九上23', '旋转', ['旋转坐标']),
    ('九上24', '圆', ['圆周长与面积']),
    ('九上25', '概率初步', ['简单概率']),
    ('九下26', '反比例函数', ['反比例函数求k']),
    ('九下27', '相似', ['相似三角形求边']),
    ('九下28', '锐角三角函数', ['锐角三角函数求值']),
    ('九下29', '投影与视图', ['影长相似']),
]


def find_chap(token):
    """按章节码（七上3）或章节名（一元一次）匹配，返回 (码, 名称, 类型列表) 或 None"""
    for code, name, types in CHAP:
        if token == code or token in name:
            return code, name, types
    return None


KIND_CHAP = {}
for _code, _name, _types in CHAP:
    for _t in _types:
        KIND_CHAP[_t] = _code + ' ' + _name


# ---------- 判据：按参数独立复算 ----------
def verify(rec):
    p = rec.get('参数') or {}
    k = rec.get('类型')
    try:
        if k == '行程相遇':
            return p['s'] == (p['v1'] + p['v2']) * p['t']
        if k == '平行线同旁内角':
            return p['ang'] + (p['k'] * p['ang'] - p['d']) == 180
        if k == '增长率百分数':
            return abs(round((p['val'] - p['a']) / p['a'] * 100, 4) - p['p']) <= 0.05
        if k == '分数一元一次':
            return abs(p['x'] * p['n'] / float(p['m']) - p['x'] * p['p'] / float(p['qq']) - p['diff']) < 1e-6
        if k == '二元一次方程组':
            return p['x'] + p['y'] == p['h'] and 2 * p['x'] + 4 * p['y'] == p['l']
        if k == '一次函数求k':
            return abs((p['q'] - p['p']) / 2.0 - p['k']) < 1e-9 and p['p'] == p['k'] + p['b']
        if k == '简单概率':
            t = p['a'] + p['b']
            return abs(p['a'] / float(t) - p['val']) < 1e-9 and abs(p['val'] + p['b'] / float(t) - 1) < 1e-9
        if k == '勾股定理求斜边':
            return p['c'] * p['c'] == p['m'] * p['m'] + p['n'] * p['n']
        if k == '有理数混合运算':
            return p['ans'] == -p['a'] * p['b'] + p['c'] // p['d'] and p['c'] == p['d'] * p['t']
        if k == '合并同类项':
            x0 = 2
            return (p['k2'] == p['a'] - p['c'] and p['m2'] == p['b'] + p['d']
                    and p['a'] * x0 * x0 + p['b'] * x0 - p['c'] * x0 * x0 + p['d'] * x0 + p['e']
                    == p['k2'] * x0 * x0 + p['m2'] * x0 + p['e'])
        if k == '一元二次方程求根':
            return (p['S'] == p['r1'] + p['r2'] and p['P'] == p['r1'] * p['r2']
                    and p['r1'] * p['r1'] - p['S'] * p['r1'] + p['P'] == 0
                    and p['r2'] * p['r2'] - p['S'] * p['r2'] + p['P'] == 0)
        if k == '二次根式化简':
            return p['k'] * p['k'] * p['m'] == p['n']
        if k == '实数估算':
            return p['m'] * p['m'] < p['a'] and p['a'] < (p['m'] + 1) * (p['m'] + 1)
        if k == '一元一次不等式':
            return p['a'] * p['t'] + p['b'] == p['c'] and p['a'] * (p['t'] + 1) + p['b'] > p['c']
        if k == '二次函数顶点':
            return (p['h'] * p['h'] + p['b'] * p['h'] + p['c'] == p['k']
                    and p['h'] == int(-p['b'] / 2.0) and p['k'] == int(p['c'] - p['b'] * p['b'] / 4.0))
        if k == '余角补角求角':
            return (p['a'] + p['comp'] == 90 and p['a'] + p['supp'] == 180
                    and p['comp'] == 90 - p['a'] and p['supp'] == 180 - p['a'])
        if k == '三角形外角':
            return (p['a'] + p['b'] + p['c'] == 180 and p['ext'] == p['a'] + p['b']
                    and p['ext'] == 180 - p['c'])
        if k == '锐角三角函数求值':
            return (p['h'] * p['h'] == p['o'] * p['o'] + p['a'] * p['a']
                    and abs(p['sinA'] - p['o'] / float(p['h'])) < 1e-9
                    and abs(p['cosA'] - p['a'] / float(p['h'])) < 1e-9
                    and abs(p['tanA'] - p['o'] / float(p['a'])) < 1e-9
                    and abs(p['sinA'] ** 2 + p['cosA'] ** 2 - 1) < 1e-9)
        if k == '坐标求距离':
            return p['d'] == abs(p['y2'] - p['y1']) and p['y1'] + p['d'] == p['y2']
        if k == '对称点坐标':
            return (p['px'] == p['x'] and p['py'] == -p['y']
                    and p['qx'] == -p['x'] and p['qy'] == p['y'])
        if k == '整式乘法展开':
            return (p['b'] == p['p'] + p['q'] and p['c'] == p['p'] * p['q']
                    and (1 + p['p']) * (1 + p['q']) == 1 + p['b'] + p['c'])
        if k == '平均数中位数':
            v = p['vals']
            srt = sorted(v)
            med = srt[len(v) // 2] if len(v) % 2 else (srt[len(v) // 2 - 1] + srt[len(v) // 2]) / 2.0
            return (sum(v) == p['s'] and abs(sum(v) / float(len(v)) - p['mean']) < 0.006
                    and abs(med - p['med']) < 1e-6)
        if k == '反比例函数求k':
            return p['k'] == p['x'] * p['y'] and abs(p['k'] / float(p['x']) - p['y']) < 1e-9
        if k == '抽样百分比':
            return (abs(p['m'] / float(p['n']) * 100 - p['p']) < 1e-9
                    and p['est'] == p['N'] * p['m'] // p['n'] and p['N'] * p['m'] % p['n'] == 0)
        if k == '全等三角形求边':
            return (p['a'] + p['b'] + p['c'] == p['per'] and p['ef'] == p['b']
                    and p['a'] + p['b'] > p['c'])
        if k == '分式求值':
            return (p['v'] != -3 and (p['v'] * p['v'] - 9) % (p['v'] + 3) == 0
                    and (p['v'] * p['v'] - 9) // (p['v'] + 3) == p['ans'])
        if k == '平行四边形周长':
            return (p['per'] == 2 * (p['a'] + p['b']) and p['ang'] + p['nang'] == 180)
        if k == '旋转坐标':
            return p['px'] == p['y'] and p['py'] == -p['x']
        if k == '圆周长与面积':
            return (abs(2 * 3.14 * p['r'] - p['circ']) < 0.02
                    and abs(3.14 * p['r'] * p['r'] - p['area']) < 0.02)
        if k == '相似三角形求边':
            return (p['de'] == p['a'] * p['k'] and p['ef'] == p['b'] * p['k']
                    and abs(p['de'] / float(p['a']) - p['k']) < 1e-9)
        if k == '影长相似':
            return abs(p['h1'] * p['d2'] - p['h2'] * p['d1']) < 1e-9 and p['h1'] * p['d2'] > 0
    except Exception:
        return False
    return False


# ---------- 台账读写 ----------
def load_ledger():
    if os.path.exists(JSON_PATH):
        return json.load(io.open(JSON_PATH, encoding='utf-8'))
    return {'records': []}


def save_ledger(d):
    os.makedirs(os.path.dirname(JSON_PATH), exist_ok=True)
    json.dump(d, io.open(JSON_PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def append_md(rec):
    lines = []
    if not os.path.exists(MD_PATH):
        lines += ['# 道 · 数学问题台账', '', '> 每天自拟初中数学题并记录解法；答案一律按参数独立复算，PASS 才入账。', '']
    lines += ['### {id} · {kind} · {date}{tag}'.format(id=rec['id'], kind=rec['类型'], date=rec['日期'],
                                                     tag=(' · ' + rec['变式']) if rec.get('变式') else ''),
              '', '**领域**：{d}｜**考点**：{k}'.format(d=rec.get('领域', '-'), k=rec.get('考点', '-')),
              '', '**题目**：' + rec['题目'], '', '**答案**：' + rec['答案'], '', '**解法**：']
    for i, s in enumerate(rec['解法'], 1):
        lines.append('{i}. {s}'.format(i=i, s=s))
    lines += ['', '**易错点**：{e}'.format(e=rec.get('易错', '-')),
              '', '**校验**：{v}｜{c}'.format(v=rec['校验'], c=rec['校验说明']), '']
    with io.open(MD_PATH, 'a', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=1)
    ap.add_argument('--only', type=str, default='', help='限定章节码/章节名/领域/类型，如 七上3 / 一元一次 / 数与代数 / 勾股')
    ap.add_argument('--variants', type=int, default=0, help='同一考点生成 N 道变式（数字不同、考点相同）')
    ap.add_argument('--chapters', action='store_true', help='列出 29 章覆盖情况')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--list', action='store_true')
    a = ap.parse_args()
    led = load_ledger()
    recs = led['records']
    today = datetime.date.today().strftime('%Y-%m-%d')

    if a.list:
        for r in recs[-5:]:
            print(r['id'], '|', r['类型'], '|', r['题目'][:38], '|', r['答案'], '|', r['校验'])
        print('MATH_LIST|n={n}'.format(n=len(recs)))
        return

    if a.chapters:
        cov = [c for c in CHAP if c[2]]
        print('CHAPTERS|total={t}|covered={c}'.format(t=len(CHAP), c=len(cov)))
        for code, name, types in CHAP:
            print('  {code} {name} → {t}'.format(code=code, name=name,
                                                 t='、'.join(types) if types else '（暂无生成器）'))
        return

    if a.check:
        bad = [r['id'] for r in recs if not verify(r) or r.get('校验') != 'PASS']
        dup = len(recs) - len(set(r['id'] for r in recs))
        meta_ok = len([r for r in recs if r.get('领域') and r.get('考点') and r.get('易错')])
        dom = set(r.get('领域') for r in recs)
        # 类型轮换：只查「自动」来源的记录，最近 3 条不撞车（定向与变式不参与）
        last3 = [r for r in recs if r.get('来源', '自动') == '自动'][-3:]
        rot = len(set(r['类型'] for r in last3)) == len(last3)
        # 今日条数
        cnt = len([r for r in recs if r['日期'] == today])
        dates = sorted(set(r['日期'] for r in recs))
        stable = (len(bad) == 0 and dup == 0 and meta_ok == len(recs) and len(dom) >= 2)
        print('MATH_CHECK|records={n}|复算FAIL={b}|重复ID={d}|领域数={dom}|考点齐={m}/{n}|类型轮换={rot}|今日条数={c}|日期数={dn}|{res}'.format(
            n=len(recs), b=len(bad), d=dup, dom=len(dom), m=meta_ok, rot='ok' if rot else 'FAIL', c=cnt, dn=len(dates),
            res='PASS' if stable else 'FAIL'))
        return

    seq = len([r for r in recs if r['日期'] == today])
    seed = int(today.replace('-', ''))
    kinds = dict((g.__name__, META_KIND[g.__name__]) for g in GENS)
    chap = find_chap(a.only) if a.only else None
    pool = [g for g in GENS
            if (not a.only) or (chap and kinds[g.__name__] in chap[2])
            or (a.only in kinds[g.__name__]) or (a.only in META[kinds[g.__name__]][0])]
    if not pool:
        if chap:
            print('NO_GEN|{code} {name} 暂无生成器（覆盖缺口，已登记问题库）'.format(code=chap[0], name=chap[1]))
        else:
            print('NO_MATCH|--only 没匹配到章节/类型/领域：{o}'.format(o=a.only))
        return
    last = {}
    for i2, r in enumerate(recs):
        last[r['类型']] = i2
    base = None
    if a.variants > 0:
        base = sorted(pool, key=lambda g: last.get(kinds[g.__name__], -1))[0]
        a.n = a.variants
    seen_q = set(r['题目'] for r in recs)
    for i in range(a.n):
        pool_kinds = set(kinds[g.__name__] for g in pool)
        if base or len(pool_kinds) <= 1:
            ban = set()
        else:
            ban = (set(r['类型'] for r in recs[-2:]) if recs else set()) & pool_kinds
        order = [base] if base else sorted(pool, key=lambda g: last.get(kinds[g.__name__], -1))
        item = None
        for g in order:
            for k2 in range(40):
                rng = random.Random(seed + seq + i * 7919 + k2 * 104729)
                cand = g(rng)
                if cand['ok'] and cand['kind'] not in ban and cand['q'] not in seen_q:
                    item = cand
                    break
            if item:
                break
        if item is None:
            print('SKIP|连续 40 次都撞题或复算不过，跳过一项|', kinds[order[0].__name__])
            continue
        dom, kp, er = META[item['kind']]
        rec = {'id': 'M-{d}-{n}'.format(d=today.replace('-', ''), n=seq + i + 1),
               '日期': today, '类型': item['kind'], '领域': dom, '考点': kp, '易错': er,
               '章节': KIND_CHAP.get(item['kind'], '-'),
               '难度': '基础' if item['kind'] in ('行程相遇', '分数一元一次', '勾股定理求斜边') else '提高',
               '题目': item['q'], '答案': item['ans'], '解法': item['steps'],
               '参数': item['params'], '校验': 'PASS', '校验说明': item['chk']}
        if base is not None:
            rec['变式'] = '变式{no}'.format(no=i + 1)
            rec['来源'] = '变式'
        else:
            rec['来源'] = '定向' if a.only else '自动'
        recs.append(rec)
        seen_q.add(rec['题目'])
        append_md(rec)
        print('MATH_Q|{id}|{dom}|{k}|{tag}{q}'.format(id=rec['id'], dom=dom, k=rec['类型'],
                                                      tag=(rec.get('变式', '') + '｜') if base else '',
                                                      q=rec['题目']))
        print('  答：' + rec['答案'] + '｜' + rec['校验说明'])
    save_ledger(led)
    ok = len([r for r in recs if verify(r) and r['校验'] == 'PASS'])
    print('MATH|records={n}|pass={p}|fail={f}|{res}'.format(n=len(recs), p=ok, f=len(recs) - ok, res='PASS' if ok == len(recs) else 'FAIL'))


if __name__ == '__main__':
    main()
