# 程序版本：v1.0 | 2026-12-03 | 立骨：加法层独立相位/幅值上限/总量封顶/非线性缓动四判据
# -*- coding: utf-8 -*-
"""第8类（Fable 分层·二轮）加法层判据
依据：CEDEC2023《Inertialization 的问题点与改良》——加算混合成分过大会突破关节可动域（over-limit）；
      Epic UE 文档 Apply Additive——加法层必须带 Alpha 权重、按权重规格化；
      Spine 官方论坛——逐轨 alpha 可调、过渡插值须非线性。
检查对象：pet.cs 身上「条带绘制」里的二次/加法动作层。
输出每条 PASS/FAIL，末行 ADDI_CAP|pass=n|fail=m，退出码 0/1。
"""
import io, re, sys

SRC = r'F:\Daodao\src\桌面分身\pet.cs'
s = io.open(SRC, encoding='utf-8', errors='ignore').read()

i0 = s.find('float armSpd = walking')
i1 = s.find('float syp = i * stripH', i0 if i0 > 0 else 0)
if i0 < 0 or i1 < 0:
    print('FAIL|找不到条带加法层代码段（anchor armSpd / float syp = i * stripH）')
    sys.exit(1)
blk = s[i0:i1 + 1800]
lines = [l.strip() for l in blk.split('\n')]

res = []


def chk(tag, ok, detail):
    res.append((tag, ok, detail))
    print('%s|%s|%s' % (tag, 'PASS' if ok else 'FAIL', detail))


# L1 至少有 3 层加法动作（头 / 发尾衣摆 / 手臂）
sin_phrases = re.findall(r'Math\.Sin\(([^()]*(?:\([^()]*\))?[^()]*)\)', blk)
layers = []
for p in sin_phrases:
    p = p.strip()
    if p not in layers:
        layers.append(p)
chk('L1_层数', len(layers) >= 3, '独立正弦相位 %d 个：%s' % (len(layers), ' / '.join(layers)))

# L2 头部层相位常量存在且非零（独立相位，不与底层骨链同相）
m_head = re.search(r'Math\.Sin\(t \* ([\d.]+)f \+ ([\d.]+)f\)', blk)
chk('L2_头部独立相位', bool(m_head), ('头部层 t*%sf+%sf' % m_head.groups()) if m_head else '未找到头部加法层相位常量')

# L3 每层幅值有硬上限（headAddAmp 夹取 + armAmp 常量上界 + 尾摆系数）
cap_head = re.search(r'headAddAmp > ([\d.]+)f\)\s*headAddAmp = ([\d.]+)f', blk)
cap_arm = re.search(r'armAmp = (running \? [\d.]+f|[\d.]+f)', blk)
chk('L3_逐层幅值上限', bool(cap_head) and bool(cap_arm),
    '头层封顶 %s px，手臂上界 %s' % (cap_head.group(2) if cap_head else '无', cap_arm.group(1) if cap_arm else '无'))

# L4 层间相位差 ≥0.2 rad（头 +0.9 / 尾 -2.9 / 手臂 +0.39）
ph = []
if m_head:
    ph.append(float(m_head.group(2)))
m_tail = re.search(r'swayTailPh - ([\d.]+)f', blk)
if m_tail:
    ph.append(-float(m_tail.group(1)))
m_arm = re.search(r'ph \+ \(float\)Math\.PI \+ ([\d.]+)f', blk)
if m_arm:
    ph.append(float(m_arm.group(1)))
gap_ok = len(ph) >= 3 and all(abs(v) >= 0.2 for v in ph)
chk('L4_层间相位差', gap_ok, '相位偏移 %s（各自绝对值须 ≥0.2）' % ph)

# L5 加法层总量封顶 ≤ 底层 30%（全局夹取，防 over-limit）
has_sum_cap = bool(re.search(r'addCap|addAmp\s*[<>]=?|Math\.Min\(add', blk)) and \
    bool(re.search(r'amp \* 0\.30f', blk))
chk('L5_加法总量封顶', has_sum_cap, '存在 amp*0.30f 的总量夹取' if has_sum_cap else '只做了逐层封顶，没有对「所有加法项之和」夹取，CEDEC 里 over-limit 正是这么来的')

# L6 过渡/摆动用非线性缓动（保号 Pow 或 EaseOut）
ease = ('Math.Pow(Math.Abs' in blk) or ('EaseOut' in blk)
chk('L6_非线性缓动', ease, '手臂保号 Pow 缓动 = %s' % ('有' if 'Math.Pow(Math.Abs' in blk else '无'))

npass = sum(1 for _, ok, _ in res if ok)
nfail = len(res) - npass
print('ADDI_CAP|pass=%d|fail=%d' % (npass, nfail))
sys.exit(0 if nfail == 0 else 1)
