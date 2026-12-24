# -*- coding: utf-8 -*-
"""模仿创新判据 v1.2 | 2026-12-24 | 改了什么：新增动作卡、技能卡两档（按卡头自动分 kind）；动作单段下限 0.20→0.10s（≥3 帧@30fps，原阈值把 0.12s 收势误杀）
用法：python 模仿创新判据.py <卡.md> [更多卡...]
卡头：# 角色扮演卡 / # 动作卡 / # 技能卡
口径：设置规划/06_角色扮演规划.md、01_技能设置规划.md、02_形象设置规划.md、03_动作设计规划.md
"""
import os, re, sys

TONES = ['婉转', '直接', '深沉', '热爱']
VOICES = ['少年声', '自然声']


def field(text, name):
    m = re.search(r'(?m)^\s*[-*]\s*' + name + r'\s*[：:]\s*(.+)$', text)
    return m.group(1).strip() if m else ''


def items(s):
    return [x.strip() for x in re.split(r'[；;、，,]', s) if x.strip()]


def dur(s):
    m = re.search(r'([0-9]+(?:\.[0-9]+)?)\s*(?:s|秒)', s)
    return float(m.group(1)) if m else None


def judge(cond, code, desc, log):
    log.append((code, desc, bool(cond)))
    return bool(cond)


def check_role(t, log):
    req = ['底色', '语气', '口癖', '动作', '声线', '禁忌']
    miss = [f for f in req if not field(t, f)]
    judge(not miss, 'M1', '六格齐全（缺 %d）' % len(miss), log)
    proto = field(t, '原型来源')
    judge(len(items(proto)) >= 1 and '《' in proto, 'M2', '原型来源 %d 个' % len(items(proto)), log)
    judge(len(items(field(t, '沿用'))) >= 3, 'M3', '沿用 %d 项' % len(items(field(t, '沿用'))), log)
    judge(len(items(field(t, '自创'))) >= 3, 'M4', '自创 %d 项' % len(items(field(t, '自创'))), log)
    quirks = re.findall(r'「([^」]+)」', field(t, '口癖')) or items(field(t, '口癖'))
    judge(1 <= len(quirks) <= 2 and all(len(q) <= 12 for q in quirks), 'M5',
          '口癖 %d 个，最长 %d 字' % (len(quirks), max([len(q) for q in quirks] or [0])), log)
    tone = field(t, '语气')
    judge(sum(1 for x in TONES if x in tone) == 1, 'M6', '语气=%s' % tone, log)
    vh = [v for v in VOICES if v in field(t, '声线')]
    judge(len(vh) >= 2, 'M7', '音色 %d 种：%s' % (len(vh), '/'.join(vh)), log)


def check_action(t, log):
    req = ['起势', '顶点', '收势', '重心', '节奏', '标志动作']
    miss = [f for f in req if not field(t, f)]
    judge(not miss, 'K1', '六格齐全（缺 %d）' % len(miss), log)
    proto = field(t, '原型来源')
    judge(len(items(proto)) >= 1 and '《' in proto, 'K2', '原型来源 %d 个' % len(items(proto)), log)
    judge(len(items(field(t, '沿用'))) >= 3, 'K3', '沿用 %d 项' % len(items(field(t, '沿用'))), log)
    judge(len(items(field(t, '自创'))) >= 3, 'K4', '自创 %d 项' % len(items(field(t, '自创'))), log)
    ds = [dur(field(t, f)) for f in ('起势', '顶点', '收势')]
    ok5 = all(d is not None and 0.10 <= d <= 2.00 for d in ds)
    judge(ok5, 'K5', '三段时长=%s（单段 0.10–2.00s，≥3帧@30fps）' % '/'.join(str(d) for d in ds), log)
    judge(len(field(t, '标志动作')) >= 4, 'K6', '标志动作：%s' % field(t, '标志动作')[:24], log)
    bad = ('原创' in proto) or ('凭空' in proto) or (not proto)
    judge(not bad, 'K7', '未写「原创/凭空」', log)


def check_skill(t, log):
    req = ['输入', '前摇', '判定', '冷却', '反馈']
    miss = [f for f in req if not field(t, f)]
    judge(not miss, 'K1', '五项机制齐全（缺 %d）' % len(miss), log)
    proto = field(t, '原型来源')
    judge(len(items(proto)) >= 1 and '《' in proto, 'K2', '原型来源 %d 个' % len(items(proto)), log)
    judge(len(items(field(t, '沿用'))) >= 3, 'K3', '沿用 %d 项' % len(items(field(t, '沿用'))), log)
    judge(len(items(field(t, '自创'))) >= 3, 'K4', '自创 %d 项' % len(items(field(t, '自创'))), log)
    qy, cd = dur(field(t, '前摇')), dur(field(t, '冷却'))
    ok5 = qy is not None and cd is not None and 0.10 <= qy <= 1.00 and 1.0 <= cd <= 20.0
    judge(ok5, 'K5', '前摇=%ss（0.10–1.00） 冷却=%ss（1–20）' % (qy, cd), log)
    judge(len(field(t, '输入')) >= 1, 'K6', '输入=%s' % field(t, '输入')[:16], log)
    bad = ('原创' in proto) or ('凭空' in proto) or (not proto)
    judge(not bad, 'K7', '未写「原创/凭空」', log)


def check(path):
    t = open(path, encoding='utf-8').read()
    head = t.strip().split('\n', 1)[0]
    if '动作卡' in head:
        kind, fn = 'action', check_action
    elif '技能卡' in head:
        kind, fn = 'skill', check_skill
    else:
        kind, fn = 'role', check_role
    log = []
    fn(t, log)
    n_pass = sum(1 for _, _, ok in log if ok)
    for code, desc, ok in log:
        print('%s %s-%s %s' % ('PASS' if ok else 'FAIL', kind, code, desc))
    allok = n_pass == len(log)
    print('IMITATE|kind=%s|file=%s|checks=%d|pass=%d|fail=%d|%s' % (
        kind, os.path.basename(path), len(log), n_pass, len(log) - n_pass, 'PASS' if allok else 'FAIL'))
    return allok


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('IMITATE|no card|FAIL'); sys.exit(1)
    ok = all([check(p) for p in sys.argv[1:]])
    sys.exit(0 if ok else 1)