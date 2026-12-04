# -*- coding: utf-8 -*-
"""骨架参数判据 v3（2026-12-04）——只校验「参数表与渲染口径一致」，不去猜解剖比例。

前两版都撤回了，原因写在这里免得以后再走一遍：
  v1 用「上半身最宽行」当肩部代理 → 裙子、佩剑、大袖把它带飞（8 号胸/颈=2.10 是佩剑）。
  v2 用「相邻骨点的轮廓中点横跳」判歪 → 0.90/1.00 两行的轮廓已经并进头发发尾，
      剑客长马尾右甩 30px，中点必然偏；pet.cs 推带子时不用中点，这个量根本没对准对象。

骨架真正的行为指标在别处，且都是绿的：动作曲线 M2-M5、分层动作 L2-L5、加法层 L1-L6、
骨链分腿 K1-K5、蒙皮 S2-S5、A8 步态 12/12。所以这里只管一件以前没人管的事：
bones.json 与 pet.cs 的口径会不会悄悄漂（改了一个忘了另一个）。

  P1 六根骨：高度单调递增、从 0.20 到 1.00（脚底到头顶）
  P2 权重单调不减、末项 = 1.00（头顶最大，底端最小）
  P3 相位滞后单调递增（越靠上越晚起）
  P4 pet.cs 里的常量默认值与 bones.json 一致（防止只改一处）
  P5 Σ权重 与 pet.cs 里的 rigSum 一致（摆幅按它归一）

末行 BONEPARAM|checks=n|pass=|fail=|PASS/FAIL。
"""
import json
import os
import re

ROOT = r'F:\Daodao'
J = os.path.join(ROOT, r'骨架\bones.json')
CS = os.path.join(ROOT, r'src\桌面分身\pet.cs')
EPS = 1e-6


def main():
    j = json.load(open(J, encoding='utf-8'))
    y, w, l = j['y'], j['w'], j['l']
    cs = open(CS, encoding='utf-8', errors='ignore').read()
    mY = re.search(r'static float\[\] rigY\s*=\s*\{([^}]*)\}', cs)
    mW = re.search(r'static float\[\] rigW\s*=\s*\{([^}]*)\}', cs)
    mL = re.search(r'static float\[\] rigL\s*=\s*\{([^}]*)\}', cs)
    mS = re.search(r'static float rigSum\s*=\s*([0-9.]+)f', cs)
    csY = [float(t.strip().rstrip('fF')) for t in mY.group(1).split(',')] if mY else None
    csW = [float(t.strip().rstrip('fF')) for t in mW.group(1).split(',')] if mW else None
    csL = [float(t.strip().rstrip('fF')) for t in mL.group(1).split(',')] if mL else None
    csS = float(mS.group(1)) if mS else None

    checks = []

    def chk(name, ok, detail):
        checks.append((name, ok, detail))

    chk('P1 高度单调 0.20→1.00',
        len(y) == 6 and all(y[i] < y[i + 1] for i in range(5)) and abs(y[0] - 0.20) < 1e-6 and abs(y[-1] - 1.0) < 1e-6,
        'y=%s' % y)
    chk('P2 权重单调不减、末=1.00',
        len(w) == 6 and all(w[i] <= w[i + 1] + EPS for i in range(5)) and abs(w[-1] - 1.0) < 1e-6,
        'w=%s' % w)
    chk('P3 相位单调递增',
        len(l) == 6 and all(l[i] < l[i + 1] for i in range(5)),
        'l=%s' % l)
    same = (csY is not None and csW is not None and csL is not None
            and all(abs(a - b) < 1e-4 for a, b in zip(y, csY))
            and all(abs(a - b) < 1e-4 for a, b in zip(w, csW))
            and all(abs(a - b) < 1e-4 for a, b in zip(l, csL)))
    chk('P4 json 与 pet.cs 常量一致', same,
        'json↔cs %s' % ('一致' if same else '不一致：cs=%s/%s/%s' % (csY, csW, csL)))
    ssum = sum(w)
    chk('P5 Σ权重 = rigSum', csS is not None and abs(ssum - csS) < 1e-3,
        'Σ=%.4f rigSum=%s' % (ssum, csS))

    nf = 0
    for name, ok, detail in checks:
        print('%s %s ｜ %s' % ('PASS' if ok else 'FAIL', name, detail))
        if not ok:
            nf += 1
    print('BONEPARAM|checks=%d|pass=%d|fail=%d|%s' % (len(checks), len(checks) - nf, nf, 'PASS' if nf == 0 else 'FAIL'))
    return 0 if nf == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())

