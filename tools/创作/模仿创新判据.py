# -*- coding: utf-8 -*-
"""模仿创新判据 v1.0 | 2026-12-24 | 改了什么：新建，人物形象/角色扮演「先模仿、再创新」7 条
用法：python 模仿创新判据.py <角色卡.md> [更多卡...]
口径：设置规划/06_角色扮演规划.md、02_形象设置规划.md
"""
import os, re, sys

TONES = ['婉转', '直接', '深沉', '热爱']
VOICES = ['少年声', '自然声']


def field(text, name):
    m = re.search(r'(?m)^\s*[-*]\s*' + name + r'\s*[：:]\s*(.+)$', text)
    return m.group(1).strip() if m else ''


def items(s):
    return [x.strip() for x in re.split(r'[；;、，,]', s) if x.strip()]


def check(path):
    t = open(path, encoding='utf-8').read()
    c = []
    req = ['底色', '语气', '口癖', '动作', '声线', '禁忌']
    miss = [f for f in req if not field(t, f)]
    c.append(('M1', '六格齐全（缺 %d）' % len(miss), not miss, miss))

    proto = field(t, '原型来源')
    n_proto = len(items(proto))
    c.append(('M2', '原型来源 %d 个' % n_proto, n_proto >= 1 and ('《' in proto), proto))

    keep = items(field(t, '沿用'))
    c.append(('M3', '沿用 %d 项' % len(keep), len(keep) >= 3, keep))

    new = items(field(t, '自创'))
    c.append(('M4', '自创 %d 项' % len(new), len(new) >= 3, new))

    quirks = re.findall(r'「([^」]+)」', field(t, '口癖')) or items(field(t, '口癖'))
    ok_q = 1 <= len(quirks) <= 2 and all(len(q) <= 12 for q in quirks)
    c.append(('M5', '口癖 %d 个，最长 %d 字' % (len(quirks), max([len(q) for q in quirks] or [0])), ok_q, quirks))

    tone = field(t, '语气')
    hits = [x for x in TONES if x in tone]
    c.append(('M6', '语气=%s' % tone, len(hits) == 1, hits))

    voice = field(t, '声线')
    vh = [v for v in VOICES if v in voice]
    c.append(('M7', '音色 %d 种：%s' % (len(vh), '/'.join(vh)), len(vh) >= 2, vh))

    n_pass = 0
    for code, desc, ok, _ in c:
        n_pass += ok
        print('%s %s %s' % ('PASS' if ok else 'FAIL', code, desc))
    allok = n_pass == len(c)
    print('IMITATE|file=%s|checks=%d|pass=%d|fail=%d|%s' % (
        os.path.basename(path), len(c), n_pass, len(c) - n_pass, 'PASS' if allok else 'FAIL'))
    return allok


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('IMITATE|no card|FAIL'); sys.exit(1)
    ok = all([check(p) for p in sys.argv[1:]])
    sys.exit(0 if ok else 1)