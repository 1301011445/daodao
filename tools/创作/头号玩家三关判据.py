# -*- coding: utf-8 -*-
"""头号玩家三关判据 v1.1 | 2026-12-24 | 改了什么：版本号取最大（原按路径排序误取 v47）；S4 去掉会被角色朝向注释误命中的「倒退走/折返」
用法：
  python 头号玩家三关判据.py                        扫现行万象世界（找最新 万象世界_v*.html），报彩蛋关卡缺口
  python 头号玩家三关判据.py --card <设计卡.md>      校验三关设计卡（C1–C6）
判据来源：创作学习/拉片_头号玩家.md
"""
import os, re, sys, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VIDEO = '创作学习/拉片_头号玩家.md'

# ---------- 扫描口径（S1–S6）：关键词至少要作为“机制”出现，一次性注释不算 ----------
SCAN_RULES = [
    ('S1', '公开的终极目标/进度榜', r'计分板|排行榜|榜首|终极奖励|继承权|全服播报'),
    ('S2', '三关递进（钥匙/三关/三重门）', r'钥匙|三关|三重门|三把锁|试炼关'),
    ('S3', '谜面/暗号系统', r'谜面|谜题|暗号|密码锁|藏头诗|解谜'),
    # S4 只认“解法型”短语；角色朝向注释里的「倒退走」是移动动画，不算
    ('S4', '反直觉解法机制', r'倒车(通关|得)|倒着(走|开)到终点|背对(着)?(出口|终点|界门)|反着按|逆着(走|跑)通关|往回走.{0,6}(通关|才|方得)'),
    ('S5', '隐藏彩蛋（非主线）', r'彩蛋|Easter egg|隐藏关|隐藏房间|密室'),
    ('S6', '通关后创作者留言/情感落点', r'谢谢你玩|谢谢你走|感谢游玩|写给你|作者的话'),
]


def pick_game():
    def ver(p):
        m = re.search(r'万象世界_v(\d+)\.html$', p)
        return int(m.group(1)) if m else -1
    cands = [p for p in glob.glob(os.path.join(ROOT, '游戏', '*', '万象世界_v*.html')) if ver(p) > 0]
    return max(cands, key=ver) if cands else None


def scan(path):
    s = open(path, encoding='utf-8', errors='ignore').read()
    res, n_pass = [], 0
    for code, name, pat in SCAN_RULES:
        n = len(re.findall(pat, s))
        ok = n >= 1
        n_pass += ok
        res.append((code, name, ok, '%s=%d' % (code, n)))
    info = '通关={} 仙缘={} 信物={} 碎片={} 彩蛋=0'.format(
        len(re.findall('通关', s)), len(re.findall('仙缘', s)),
        len(re.findall('信物', s)), len(re.findall('碎片', s)))
    for code, name, ok, ev in res:
        print('%s %s %s（%s）' % ('PASS' if ok else 'FAIL', code, name, ev))
    print('RPO_SCAN|file=%s|checks=%d|pass=%d|fail=%d|%s' % (
        os.path.basename(path), len(res), n_pass, len(res) - n_pass, 'PASS' if n_pass == len(res) else 'FAIL'))
    print('RPO_SCAN_INFO|%s' % info)
    return n_pass == len(res)


# ---------- 设计卡口径（C1–C6） ----------
FIELDS = ['谜面', '答案', '考查维度', '反直觉', '情感对应', '伏笔位置']


def parse_card(text):
    blocks = re.split(r'(?m)^##\s+第[一二三123]关.*$', text)
    heads = re.findall(r'(?m)^##\s+第[一二三123]关.*$', text)
    levels = []
    for h, b in zip(heads, blocks[1:]):
        b = re.split(r'(?m)^##\s+', b)[0]
        d = {}
        for f in FIELDS:
            m = re.search(r'(?m)^\s*[-*]\s*' + f + r'\s*[：:]\s*(.+)$', b)
            d[f] = m.group(1).strip() if m else ''
        d['_head'] = h.strip()
        levels.append(d)
    return levels


def card(path):
    text = open(path, encoding='utf-8').read()
    lv = parse_card(text)
    c = {}
    c['C1'] = ('关数=3（实际 %d）' % len(lv), len(lv) == 3)
    miss = [f for d in lv for f in ('谜面', '答案') if not d.get(f)]
    c['C2'] = ('三关谜面+答案齐全（缺 %d 项）' % len(miss), len(lv) == 3 and not miss)
    dims = [d.get('考查维度', '') for d in lv]
    c['C3'] = ('考查维度互不相同 %d/3：%s' % (len(set(x for x in dims if x)), '/'.join(dims)),
               len(lv) == 3 and len(set(dims)) == 3 and all(dims))
    emo = [d.get('情感对应', '') for d in lv]
    c['C4'] = ('三关都有情感对应（%d/3）' % sum(1 for x in emo if x), len(lv) == 3 and all(emo))
    rev = [d.get('反直觉', '') for d in lv if d.get('反直觉', '').startswith('是')]
    c['C5'] = ('至少一关明确「反直觉：是」（%d 关）' % len(rev), len(rev) >= 1)
    fore = [d.get('伏笔位置', '') for d in lv]
    c['C6'] = ('三关都写了伏笔位置（%d/3）' % sum(1 for x in fore if x), len(lv) == 3 and all(fore))
    n_pass = 0
    for k in sorted(c):
        ev, ok = c[k]
        n_pass += ok
        print('%s %s %s' % ('PASS' if ok else 'FAIL', k, ev))
    print('RPO_CARD|file=%s|checks=%d|pass=%d|fail=%d|%s' % (
        os.path.basename(path), len(c), n_pass, len(c) - n_pass, 'PASS' if n_pass == len(c) else 'FAIL'))
    return n_pass == len(c)


if __name__ == '__main__':
    if '--card' in sys.argv:
        p = sys.argv[sys.argv.index('--card') + 1]
        ok = card(p)
    else:
        g = pick_game()
        if not g:
            print('RPO_SCAN|no game file|FAIL'); sys.exit(1)
        ok = scan(g)
    sys.exit(0 if ok else 1)