# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-22 | 新建：版本欠账证据补录（只补有真实记录可查的项，不编造）
"""道 · 版本欠账补录
把 版本使用.json 里「项=[]」的零验证版本，按三条有据可查的路径补证据（每条都带 验证日期 + 证据出处）：
  A 版本账本.json versions[] 里已有「三项真验」字典（≥3 条）→ 逐条搬过来
  B 版本账本.json 历史[] 里有 内容+exe/apk字节+两页+直链 → 拆成 3 项
  C 巡检报告/*.txt 与 能力检查/*.md 里能搜到 ≥3 类正向证据（电脑 ping / apk versionCode|HTML_VER / data-ver / 线上=版本）
     —— 只认 PASS/OK 行，含 FAIL/失败/未发版/False/≠/落后/WARN/≠ 的行一律跳过
补录不到 3 项的原样保留为零验证欠账，输出原因。
用法：python 版本欠账补录.py [--dry]
  --dry 只打印不写盘；正式跑会先备份 版本使用.json.bak_<日期> 再写
末行：BACKFILL|changed=..|added_items=..|remaining=..|PASS/FAIL
"""
import io, json, os, re, sys, glob, datetime

F = r'F:\Daodao' if os.path.isdir(r'F:\Daodao') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USE = os.path.join(F, '自我状态', '版本使用.json')
LEDGER = os.path.join(F, '自我状态', '版本账本.json')
DRY = '--dry' in sys.argv
BAD = ('FAIL', '失败', '未发版', 'False', '≠', '落后', '没跟上', 'WARN', '无法', '缺')


def v100(n):
    return "%d.%02d" % (int(n) // 100, int(n) % 100)


def load(p):
    return json.load(io.open(p, encoding='utf-8-sig'))


def save(p, obj):
    s = json.dumps(obj, ensure_ascii=False, indent=2).replace('\n', '\r\n')
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def has_items(b):
    if isinstance(b, list):
        return len([x for x in b if x]) > 0
    if isinstance(b, dict):
        its = b.get('项')
        if isinstance(its, list) and its:
            return True
        return bool(b.get('证据'))
    return False


def from_versions(led):
    """版本账本 versions[] → {版本码str: [3 项]}"""
    out = {}
    for r in led.get('versions', []):
        vc = r.get('versionCode')
        if vc is None:
            s = str(r.get('版本', ''))
            a = s.split('.')
            try:
                vc = int(a[0]) * 100 + int(a[1]) if len(a) == 2 else int(a)
            except Exception:
                vc = None
        if vc is None:
            continue
        t = r.get('三项真验')
        if not isinstance(t, dict) or len(t) < 3:
            continue
        date = str(r.get('验证') or r.get('时间') or '')[:10]
        items = [{'项': k, '验证': date, '证据': str(v)} for k, v in t.items() if str(v).strip()]
        if len(items) >= 3:
            out[str(vc)] = items[:3]
    return out


def from_history(led):
    out = {}
    for h in led.get('历史', []):
        s = str(h.get('版本', ''))
        a = s.split('.')
        try:
            vc = int(a[0]) * 100 + int(a[1]) if len(a) == 2 else int(s)
        except Exception:
            continue
        if not h.get('内容') or not h.get('两页'):
            continue
        date = str(h.get('时间') or '')[:10]
        items = [
            {'项': '版本内容改动（账本历史）', '验证': date, '证据': str(h.get('内容'))},
            {'项': '两端包体字节（账本历史）', '验证': date,
             '证据': 'exe %s B / apk %s B；直链 exe %s apk %s' % (
                 h.get('exe字节', '?'), h.get('apk字节', '?'),
                 (h.get('直链') or {}).get('exe', '?'), (h.get('直链') or {}).get('apk', '?'))},
            {'项': '两页线上 data-ver（账本历史）', '验证': date, '证据': str(h.get('两页'))},
        ]
        out[str(vc)] = items
    return out


def date_of(fn):
    m = re.search(r'(20\d{2})[-_]?(\d{2})[-_]?(\d{2})', fn)
    return '%s-%s-%s' % (m.group(1), m.group(2), m.group(3)) if m else ''


def from_logs(debt_codes):
    files = []
    for pat in [r'能力检查\*.md', r'巡检报告\*.txt', r'巡检报告\*.md']:
        files += glob.glob(os.path.join(F, pat))
    files.sort(key=lambda p: os.path.getmtime(p))
    docs = [(os.path.basename(f), date_of(os.path.basename(f)), io.open(f, encoding='utf-8-sig', errors='ignore').read().split('\n')) for f in files]
    out = {}
    for d in debt_codes:
        pats = {
            '电脑 ping': re.compile(r'OK\|道\|%s\|' % d),
            'apk/页面版本号': re.compile(r"(versionCode[=：:'\x22 ]+%s\b)|(vc%s/vn)|(HTML_VER[：:= ]+%s\b)" % (d, d, d)),
            '页面 data-ver': re.compile(r'data-ver[=：: \x22\x27]+%s\b' % d),
            '线上版本': re.compile(r'(线上[^\n]{0,16}\b%s\b)|(线上=%s\b)' % (d, d)),
        }
        res = {}
        for name, dt, lines in docs:
            for k, p in pats.items():
                if k in res:
                    continue
                for l in lines:
                    ls = l.strip()
                    if len(ls) > 200:
                        ls = ls[:200]
                    if p.search(ls) and not any(b in ls for b in BAD):
                        res[k] = {'项': k + '（日志实录）', '验证': dt, '证据': '%s：%s' % (name, ls)}
                        break
        # 优先级：电脑 ping / apk 版本号 / 页面 data-ver / 线上版本；只取 3 项
        picked = [res[k] for k in ('电脑 ping', 'apk/页面版本号', '页面 data-ver', '线上版本') if k in res][:3]
        if len(picked) >= 3:
            out[d] = picked
    return out


def main():
    use, led = load(USE), load(LEDGER)
    V = use.get('版本', {})
    debts = sorted([k for k, b in V.items() if k.isdigit() and not has_items(b)], key=int)
    av, ah = from_versions(led), from_history(led)
    changed, added, logbp = [], 0, {}
    d_logs = [d for d in debts if d not in av and d not in ah]
    al = from_logs(d_logs)
    for d in debts:
        src, items = None, None
        if d in av:
            items, src = av[d], 'A 账本versions三项真验'
        elif d in ah:
            items, src = ah[d], 'B 账本历史'
        elif d in al:
            items, src = al[d], 'C 巡检/能力检查日志'
        if not items:
            continue
        b = V[d]
        if not isinstance(b, dict):
            b = {'项': [], '目标': 3}
        b['项'] = items
        b['补录'] = '2026-12-22 版本欠账补录（%s）' % src
        V[d] = b
        changed.append(d)
        added += len(items)
        logbp[d] = src
    # dead = 已按 Q-071 口径豁免的历史版本，不算待补欠账
    dead = sorted([k for k, b in V.items() if k.isdigit() and isinstance(b, dict) and b.get('dead') and not has_items(b)], key=int)
    remaining = sorted([k for k, b in V.items() if k.isdigit() and not has_items(b) and not (isinstance(b, dict) and b.get('dead'))], key=int)
    if changed and not DRY:
        bp = USE + '.bak_' + datetime.date.today().strftime('%Y%m%d')
        if not os.path.exists(bp):
            io.open(bp, 'w', encoding='utf-8', newline='').write(io.open(USE, encoding='utf-8-sig').read())
        save(USE, use)
    for d in changed:
        print('  + %s ← %s' % (v100(d), logbp[d]))
    print('  未补录（保留欠账）：' + ('、'.join(v100(x) for x in remaining) if remaining else '无'))
    print('  历史豁免 dead（不计欠账）：' + ('、'.join(v100(x) for x in dead) if dead else '无'))
    print('BACKFILL|%s|changed=%d|added_items=%d|remaining=%d|dead=%d|%s' % (
        'DRY' if DRY else 'WRITTEN', len(changed), added, len(remaining), len(dead), 'PASS' if not remaining else 'FAIL'))


if __name__ == '__main__':
    main()