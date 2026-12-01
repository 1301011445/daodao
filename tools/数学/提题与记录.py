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
    k, d = rng.choice([(2, 30), (2, 60), (3, 60), (4, 60), (2, 100), (3, 120)])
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


GENS = [gen_travel, gen_parallel, gen_percent, gen_fraction]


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
    lines += ['### {id} · {kind} · {date}'.format(id=rec['id'], kind=rec['类型'], date=rec['日期']),
              '', '**题目**：' + rec['题目'], '', '**答案**：' + rec['答案'], '', '**解法**：']
    for i, s in enumerate(rec['解法'], 1):
        lines.append('{i}. {s}'.format(i=i, s=s))
    lines += ['', '**校验**：{v}｜{c}'.format(v=rec['校验'], c=rec['校验说明']), '']
    with io.open(MD_PATH, 'a', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=1)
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

    if a.check:
        bad = [r['id'] for r in recs if not verify(r) or r.get('校验') != 'PASS']
        dup = len(recs) - len(set(r['id'] for r in recs))
        # 类型轮换：最近 3 条不撞车
        last3 = recs[-3:]
        rot = len(set(r['类型'] for r in last3)) == len(last3)
        # 今日条数
        cnt = len([r for r in recs if r['日期'] == today])
        dates = sorted(set(r['日期'] for r in recs))
        stable = (len(bad) == 0 and dup == 0)
        print('MATH_CHECK|records={n}|复算FAIL={b}|重复ID={d}|类型轮换={rot}|今日条数={c}|日期数={dn}|{res}'.format(
            n=len(recs), b=len(bad), d=dup, rot='ok' if rot else 'FAIL', c=cnt, dn=len(dates),
            res='PASS' if stable else 'FAIL'))
        return

    seq = len([r for r in recs if r['日期'] == today])
    seed = int(today.replace('-', ''))
    for i in range(a.n):
        rng = random.Random(seed + seq + i * 7919)
        ban = set(r['类型'] for r in recs[-2:]) if recs else set()
        kinds = {'gen_travel': '行程相遇', 'gen_parallel': '平行线同旁内角',
                 'gen_percent': '增长率百分数', 'gen_fraction': '分数一元一次'}
        last = {}
        for i2, r in enumerate(recs):
            last[r['类型']] = i2
        order = sorted(GENS, key=lambda g: last.get(kinds[g.__name__], -1))
        item = None
        for g in order:
            cand = g(rng)
            if cand['ok'] and cand['kind'] not in ban:
                item = cand
                break
        if item is None:
            continue
        if not item['ok']:
            print('SKIP|答案复算不一致，不入账|', item['kind'], item['q'][:30])
            continue
        rec = {'id': 'M-{d}-{n}'.format(d=today.replace('-', ''), n=seq + i + 1),
               '日期': today, '类型': item['kind'],
               '难度': '基础' if item['kind'] in ('行程相遇', '分数一元一次') else '提高',
               '题目': item['q'], '答案': item['ans'], '解法': item['steps'],
               '参数': item['params'], '校验': 'PASS', '校验说明': item['chk']}
        recs.append(rec)
        append_md(rec)
        print('MATH_Q|{id}|{k}|{q}'.format(id=rec['id'], k=rec['kind'] if False else rec['类型'], q=rec['题目']))
        print('  答：' + rec['答案'] + '｜' + rec['校验说明'])
    save_ledger(led)
    ok = len([r for r in recs if verify(r) and r['校验'] == 'PASS'])
    print('MATH|records={n}|pass={p}|fail={f}|{res}'.format(n=len(recs), p=ok, f=len(recs) - ok, res='PASS' if ok == len(recs) else 'FAIL'))


if __name__ == '__main__':
    main()
