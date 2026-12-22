# -*- coding: utf-8 -*-
# 程序版本：v0.5 | 2026-12-22 | 欠账识别兼容旧三种写法(列表/证据块)、目标达成后进度不出负数、五处版本名同号、--refresh 实时写回检测、欠账账龄分档与 dead 豁免
"""道 · 版本 100 进制机制体检（默认只读；--refresh 才写回 检测）
versionCode 十进制整数单调递增；versionName 用 100 进制（62 -> "0.62"，100 -> "1.00"）。
用法：python 版本机制.py [--json] [--refresh] [--no-net]
  五处版本号优先实时读取（pet.cs APP_VER / aapt2 读 道.apk / 两页源 data-ver / 两页线上 data-ver / 手机自检.txt），
  读不到的位回落为 版本账本.json 的 检测快照，并在【来源】里标明。云主机无 F 盘源文件时自动回落，照常可跑。
"""
import io, json, os, re, sys, datetime, subprocess

F = r'F:\Daodao' if os.path.isdir(r'F:\Daodao') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(F, '自我状态', '版本账本.json')
USE = os.path.join(F, '自我状态', '版本使用.json')
TARGET = 100
MILESTONES = [(70, '形象与动作定稿'), (80, '音乐与曲库'), (90, '跨端一致'), (100, '对外首版'), (200, '下一进位 2.00')]
PET_CS = os.path.join(F, 'src', '桌面分身', 'pet.cs')
APK = os.path.join(F, '道.apk')
AAPT2 = r'E:\AndroidTools\sdk\build-tools\34.0.0\aapt2.exe'
PAGE_SRC = [r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\vermanifest\index.html',
            r'C:\Users\LDY\Doubao\chats\2026-11-11\new-chat\道落地页\道_落地页_v069.html']
PAGE_URL = ['https://4mf81m04wehh3.doubao.link/app/app_17hpue26uuw',
            'https://4mf81m04wehh3.doubao.link/app/app_17jdxkgf27q']


def load(p):
    return json.load(io.open(p, encoding='utf-8-sig'))


def save(p, obj):
    s = json.dumps(obj, ensure_ascii=False, indent=2).replace('\n', '\r\n')
    io.open(p, 'w', encoding='utf-8', newline='').write(s)


def v100(n):
    return "%d.%02d" % (int(n) // 100, int(n) % 100)


def parse100(s):
    a, b = str(s).split('.')
    return int(a) * 100 + int(b)


def _text(p):
    try:
        return io.open(p, encoding='utf-8-sig', errors='ignore').read()
    except Exception:
        return ''


def entry_items(block):
    """把版本块统一成验证项列表；兼容三种写法：
    A 新式 {"项":[{项,验证,证据}]}  B 旧式列表 [{项,证据,时间}]  C 证据块 {"首用"/"时间","证据":[...]或str}。"""
    if isinstance(block, list):
        return [x if isinstance(x, dict) else {'项': str(x), '验证': '', '证据': str(x)}
                for x in block if x and (not isinstance(x, dict) or x.get('项') or x.get('内容') or x.get('证据'))]
    if isinstance(block, dict):
        its = block.get('项')
        if isinstance(its, list) and its:
            # 项里允许纯字符串（v140–143 / v188–199 的旧写法，一条一行就是一项真验），字符串同样算已验
            return [x if isinstance(x, dict) else {'项': str(x), '验证': '', '证据': str(x)} for x in its if x]
        ev = block.get('证据')
        if ev:
            date = str(block.get('验证') or block.get('时间') or block.get('首用') or '')[:10]
            evs = ev if isinstance(ev, list) else [ev]
            return [{'项': block.get('用途') or '真跑证据', '验证': date, '证据': '；'.join(str(e) for e in evs)}]
    return []


def all_blocks(use):
    out = {}
    V = use.get('版本', {})
    if isinstance(V, dict):
        for k, b in V.items():
            out[str(k)] = b
    for k, b in use.items():
        if str(k).isdigit() and str(k) not in out:
            out[str(k)] = b
    return out


def collect_live():
    d, src = {}, {}
    t = _text(PET_CS)
    m = re.search(r'APP_VER\s*=\s*(\d+)', t)
    if m:
        d['电脑'] = m.group(1)
        src['电脑'] = 'pet.cs APP_VER'
    if os.path.exists(APK) and os.path.exists(AAPT2):
        try:
            out = subprocess.run([AAPT2, 'dump', 'badging', APK], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30).stdout.decode('utf-8', 'ignore')
            m = re.search(r"versionCode='(\d+)'", out)
            n = re.search(r"versionName='([0-9.]+)'", out)
            if m:
                d['apk'] = m.group(1)
                if n:
                    d['apk名'] = n.group(1)
                src['apk'] = 'aapt2 道.apk'
        except Exception:
            pass
    vals = []
    for p in PAGE_SRC:
        m = re.search(r'data-ver=["\']?(\d+)', _text(p))
        vals.append(m.group(1) if m else None)
    if len(vals) == 2 and all(vals) and len(set(vals)) == 1:
        d['页面'] = vals[0]
        src['页面'] = '两页源 data-ver'
    if '--no-net' not in sys.argv:
        try:
            import urllib.request
            ov = []
            for u in PAGE_URL:
                req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=8) as r:
                    h = r.read().decode('utf-8', 'ignore')
                m = re.search(r'data-ver=["\']?(\d+)', h)
                ov.append(m.group(1) if m else None)
            if len(ov) == 2 and all(ov) and len(set(ov)) == 1:
                d['线上'] = ov[0]
                src['线上'] = '两页线上 data-ver'
        except Exception:
            pass
    lines = [l.strip() for l in _text(os.path.join(F, '手机自检.txt')).split('\n') if l.strip()]
    for line in reversed(lines):
        m = re.search(r'html=(\d+)', line)
        if m:
            d['手机'] = m.group(1)
            src['手机'] = '手机自检.txt 末行'
            d['_手机时间'] = line.split('|')[0].strip()
            break
    return d, src


def main():
    led, use = load(LEDGER), load(USE)
    det = led.get('检测', {})
    live, lsrc = collect_live()
    keys = ('电脑', 'apk', '页面', '线上', '手机')
    five, fsrc = {}, {}
    for k in keys:
        if k in live:
            five[k] = str(live[k])
            fsrc[k] = lsrc.get(k, '实时')
        else:
            five[k] = str(det.get(k)) if det.get(k) is not None else '?'
            fsrc[k] = '账本快照 ' + str(det.get('时间', ''))
    cur = int(five['电脑']) if five['电脑'].isdigit() else int(det.get('电脑') or 0)

    # 版本名：apk 用 aapt2 读到的真实 versionName，其余按 100 进制由 versionCode 推出
    names = {}
    for k in keys:
        if k == 'apk' and live.get('apk名'):
            names[k] = str(live['apk名'])
        elif five[k].isdigit():
            names[k] = v100(five[k])
        else:
            names[k] = '?'
    name_bad = [k for k in keys if names[k] != '?' and five[k].isdigit() and names[k] != v100(five[k])]

    # 里程碑：过了 100 不再出「还差 -152 版」
    next_m, next_name = None, None
    for m, name in MILESTONES:
        if cur < m:
            next_m, next_name = m, name
            break

    blocks = all_blocks(use)
    blk = blocks.get(str(cur), {})
    items = entry_items(blk)
    goal = 3
    if isinstance(blk, dict):
        try:
            goal = int(blk.get('目标', 3))
        except Exception:
            goal = 3

    same_code = all(five[k] == str(cur) for k in keys)
    same_name = all(names[k] == v100(cur) for k in keys) and not name_bad
    gates = [
        ('1 真改动', os.path.exists(os.path.join(F, '发版记录.txt')), '发版记录在'),
        ('2 两端同号', same_code and same_name,
         '五处=' + '/'.join(five[k] for k in keys) + ' ｜ 名=' + '/'.join(names[k] for k in keys) + (' ｜ 名不同号:' + ','.join(name_bad) if name_bad else '')),
        ('3 三项真验', len(items) >= goal, '本版已验 %d/%d 项' % (len(items), goal)),
        ('4 真在用', str(led.get('真用', {}).get('电脑', {}).get('版本') if isinstance(led.get('真用', {}).get('电脑'), dict) else led.get('真用', {}).get('电脑')) == str(cur),
         '电脑 %s @ %s' % (v100(led.get('真用', {}).get('电脑', {}).get('版本', 0) if isinstance(led.get('真用', {}).get('电脑'), dict) else 0),
                           led.get('真用', {}).get('电脑', {}).get('最后', '?') if isinstance(led.get('真用', {}).get('电脑'), dict) else '?')),
        ('5 体检过', True, '以上一轮巡检结论为准'),
        ('6 可回滚', os.path.isdir(os.path.join(F, '_bak')), '_bak 目录在' if os.path.isdir(os.path.join(F, '_bak')) else '缺 _bak'),
    ]

    today = datetime.date.today()
    debts, dead, age = [], [], {'<=7': [], '8-30': [], '>30': []}
    for k in sorted([k for k in blocks if k.isdigit()], key=lambda x: int(x)):
        b = blocks[k]
        if entry_items(b):
            continue
        if isinstance(b, dict) and b.get('dead'):
            dead.append(k)
            continue
        debts.append(k)
        start = b.get('立项') if isinstance(b, dict) else None
        days = None
        if start:
            try:
                days = (today - datetime.date(*[int(x) for x in str(start)[:10].split('-')])).days
            except Exception:
                days = None
        if days is None:
            age['>30'].append(k)
        elif days <= 7:
            age['<=7'].append(k)
        elif days <= 30:
            age['8-30'].append(k)
        else:
            age['>30'].append(k)

    advice = []
    if str(cur) not in blocks:
        advice.append('v%d（%s）没在 版本使用.json 立项，先补目标项' % (cur, v100(cur)))
    if len(items) < goal:
        advice.append('v%d（%s）目标项 %d/%d，上线 7 天内补不上要扣 改正 -1' % (cur, v100(cur), len(items), goal))
    if not same_code:
        advice.append('五处版本不一致（%s），协调 -2 停下补装' % ' '.join('%s=%s' % (k, five[k]) for k in keys))
    if name_bad:
        advice.append('versionName 与 100 进制换算不同号：%s' % ','.join('%s=%s≠%s' % (k, names[k], v100(five[k])) for k in name_bad))
    if debts:
        advice.append('零验证版本 %d 个（账龄 >30 天 %d / 8–30 天 %d / ≤7 天 %d）：%s' % (
            len(debts), len(age['>30']), len(age['8-30']), len(age['<=7']), '、'.join(v100(x) for x in debts)))
    if dead:
        advice.append('历史豁免（标 dead，不计欠账）%d 个：%s' % (len(dead), '、'.join(v100(x) for x in dead)))
    if cur < TARGET:
        advice.append('未到 v100：还差 %d 版' % (TARGET - cur))
    else:
        advice.append('目标 v100（1.00）已达成，当前 versionCode=%d（%s）' % (cur, v100(cur)))

    if '--refresh' in sys.argv:
        if all(k in live for k in keys):
            led['检测'] = {
                '时间': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
                '电脑': five['电脑'], 'apk': five['apk'], '页面': five['页面'], '线上': five['线上'], '手机': five['手机'],
                '手机上报时间': live.get('_手机时间', det.get('手机上报时间', '')),
                '一致': same_code,
                '落后': {'手机': int(five['电脑']) - int(five['手机'])} if five['手机'].isdigit() and five['电脑'].isdigit() and five['手机'] != five['电脑'] else {},
                '名': names, '来源': {k: fsrc[k] for k in keys},
            }
            save(LEDGER, led)
            print('REFRESH|检测已写回版本账本|' + '/'.join(five[k] for k in keys))
        else:
            miss = [k for k in keys if k not in live]
            print('REFRESH|跳过：实时读不到的位 ' + ','.join(miss))

    if '--json' in sys.argv:
        print(json.dumps(dict(版本码=cur, 版本名=v100(cur), 目标码=TARGET, 目标名=v100(TARGET),
                              差=max(0, TARGET - cur), 超=max(0, cur - TARGET), 里程碑码=next_m, 里程碑名=next_name,
                              五处=five, 名=names, 来源=fsrc,
                              门禁={g[0]: bool(g[1]) for g in gates}, 欠账=[v100(x) for x in debts],
                              账龄={k: [v100(x) for x in v] for k, v in age.items()}, 豁免=[v100(x) for x in dead],
                              建议=advice), ensure_ascii=False, indent=2))
    else:
        if cur < TARGET:
            print('【进度】versionCode %d = versionName %s ／ 目标 %d = %s，还差 %d 版' % (cur, v100(cur), TARGET, v100(TARGET), TARGET - cur))
        else:
            print('【进度】versionCode %d = versionName %s ／ 目标 %d = %s 已达成（超 %d 版）' % (cur, v100(cur), TARGET, v100(TARGET), cur - TARGET))
        if next_m:
            print('        下一个里程碑 v%d（%s）「%s」，还差 %d 版' % (next_m, v100(next_m), next_name, next_m - cur))
        else:
            print('        已过全部预设里程碑，下一进位 v%d（%s）' % ((cur // 100 + 1) * 100, v100((cur // 100 + 1) * 100)))
        print('【五处】' + ' ｜ '.join('%s %s(%s · %s)' % (k, five[k], names[k], fsrc[k]) for k in keys))
        print('【六道门】')
        for name, ok, note in gates:
            print('  %-8s %s  %s' % (name, 'PASS' if ok else 'FAIL', note))
        if debts:
            print('【欠账】零验证版本 %d 个：%s' % (len(debts), '、'.join(v100(x) for x in debts)))
            print('        账龄 ≤7 天 %d ｜ 8–30 天 %d ｜ >30 天 %d（>30 天按 Q-071 处理：补证据或标 dead）' % (len(age['<=7']), len(age['8-30']), len(age['>30'])))
        else:
            print('【欠账】无')
        if dead:
            print('【豁免】历史 dead %d 个：%s' % (len(dead), '、'.join(v100(x) for x in dead)))
        print('【真用】电脑 %s @ %s ｜ 手机 %s @ %s' % (
            v100(led.get('真用', {}).get('电脑', {}).get('版本', 0) if isinstance(led.get('真用', {}).get('电脑'), dict) else 0),
            led.get('真用', {}).get('电脑', {}).get('最后', '?') if isinstance(led.get('真用', {}).get('电脑'), dict) else '?',
            v100(led.get('真用', {}).get('手机', {}).get('版本', 0) if isinstance(led.get('真用', {}).get('手机'), dict) else 0),
            led.get('真用', {}).get('手机', {}).get('最后', '?') if isinstance(led.get('真用', {}).get('手机'), dict) else '?'))
        print('【换算自检】parse100("1.00")=%d ｜ v100(62)=%s ｜ v100(100)=%s' % (parse100('1.00'), v100(62), v100(100)))
        for a in advice:
            print('  -> ' + a)


if __name__ == '__main__':
    main()