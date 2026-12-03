# -*- coding: utf-8 -*-
# 程序版本：v0.2 | 2026-12-03 | 新建真限幅（look-ahead 分块削峰），削峰余量改 1.00 dB 才收敛，补 Q-211「只降增益不改峰」
"""限幅校正（2026-12-03 建）

为什么要有它：母带校正.py 只会整体降增益，降增益会一起把 LUFS 拉下来，
所以「峰值 ≤ -3.0 dBFS」和「LUFS -16±1」二选一，永远顾不全（Q-211）。
这里补真限幅：先按 LUFS 定整体增益，再对超过 -3.2 dBTP 的分块做削峰，
削掉的响度用 makeup 补回来，循环到两条同时满足。

判据仍是 tools\\音频\\母带校正.py --check（独立口径，不自己证明自己）。

用法：
  python 限幅校正.py <wav> [--out 输出.wav] [--limit -3.2] [--dry]
  不给 --out 时输出到 <原名>_限幅.wav，原文件不动。
"""
import importlib.util, io, math, os, sys, json

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET_LUFS = -16.0
TP_LIMIT = -3.2
BLOCK_MS = 20
LOOKAHEAD_BLOCKS = 2


def _load(mod_name, filename):
    spec = importlib.util.spec_from_file_location(mod_name, os.path.join(HERE, filename))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def db2lin(db):
    return 10 ** (db / 20.0)


def lin2db(x):
    return 20 * math.log10(max(float(x), 1e-12))


def measure(data, fs, loud):
    kw = loud.np.column_stack([loud.k_weight(data[:, c], fs) for c in range(data.shape[1])])
    lufs, _ = loud.integrated_lufs(kw, fs)
    tpdb, _, mode = loud.true_peak_db(data)
    return lufs, tpdb, mode


def limit_blocks(data, fs, limit_db, loud):
    """按 20ms 分块削峰，块内增益线性插值，带 2 块 look-ahead。"""
    np = loud.np
    n = data.shape[0]
    blk = max(1, int(fs * BLOCK_MS / 1000.0))
    nb = (n + blk - 1) // blk
    peak = np.zeros(nb)
    mono = np.max(np.abs(data), axis=1)
    for b in range(nb):
        s, e = b * blk, min(n, (b + 1) * blk)
        peak[b] = float(np.max(mono[s:e])) if e > s else 0.0
    lim = db2lin(limit_db)
    g = np.ones(nb)
    for b in range(nb):
        g[b] = 1.0 if peak[b] <= lim else lim / peak[b]
    # look-ahead：当前块取「自己与后面 LOOKAHEAD_BLOCKS 块」的最小增益，提前压下
    g2 = g.copy()
    for b in range(nb):
        g2[b] = min(g[b:min(nb, b + LOOKAHEAD_BLOCKS + 1)])
    # 块增益逐样本线性插值
    idx = np.arange(n, dtype=float) / blk
    game = np.interp(idx, np.arange(nb, dtype=float), g2)
    out = data * game[:, None]
    return out, float(g2.min())


def run(path, out=None, limit_db=TP_LIMIT, dry=False):
    loud = _load('响度体检', '响度体检.py')
    fs, data = loud.read_wav(path)
    lufs0, tp0, mode0 = measure(data, fs, loud)
    print('IN | %s | LUFS %.2f | TP %.2f (%s)' % (os.path.basename(path), lufs0, tp0, mode0))

    work = data.copy()
    rounds = []
    # 第 1 步：整体增益先把 LUFS 顶到目标
    lufs, tp, mode = measure(work, fs, loud)
    gdb = max(-6.0, min(6.0, TARGET_LUFS - lufs))
    if abs(gdb) > 0.30:
        work = work * db2lin(gdb)
        rounds.append('增益 %+.2f dB' % gdb)
    lufs, tp, mode = measure(work, fs, loud)
    # 第 2 步：按实测 TP 与目标的差额定内部目标，最多削 3 遍直到真峰压下去
    # （20ms 分块 + 线性插值是近似，采样峰 ≠ 真峰，几乎总要第二遍）
    for k in range(3):
        lufs, tp, mode = measure(work, fs, loud)
        if tp <= limit_db:
            break
        lim_eff = limit_db - max(0.0, tp - limit_db) - 1.00
        work, worst = limit_blocks(work, fs, lim_eff, loud)
        rounds.append('削峰#%d(内部目标 %.2f dB) 增益最低 %.2f dB' % (k + 1, lim_eff, lin2db(worst)))
    lufs, tp, mode = measure(work, fs, loud)
    # 第 3 步：削峰会带走响度，只在真峰还有余量时补回来（补多少由 headroom 封顶）
    headroom = limit_db - tp
    if (TARGET_LUFS - lufs) > 0.05 and headroom > 0.10:
        mk = min(TARGET_LUFS - lufs, headroom - 0.05, 1.5)
        work = work * db2lin(mk)
        rounds.append('makeup %+.2f dB' % mk)
        lufs, tp, mode = measure(work, fs, loud)

    lufs1, tp1, mode1 = measure(work, fs, loud)
    ok = (abs(lufs1 - TARGET_LUFS) <= 1.0) and (tp1 <= -3.0 + 0.01)
    print('OUT | LUFS %.2f | TP %.2f (%s)' % (lufs1, tp1, mode1))
    print('步骤 | ' + ' / '.join(rounds if rounds else ['无改动']))
    print('LIMIT|%s|LUFS=%.2f|TP=%.2f|%s' % (os.path.basename(path), lufs1, tp1, 'PASS' if ok else 'FAIL'))
    if not dry:
        outp = out or os.path.splitext(path)[0] + '_限幅.wav'
        loud.write_wav(outp, fs, work) if hasattr(loud, 'write_wav') else _write(outp, fs, work, loud)
        print('已写 ' + outp)
    return 0 if ok else 1


def _write(path, fs, data, loud):
    import wave
    np = loud.np
    clip = np.clip(data, -1.0, 1.0)
    pcm = (clip * 32767).astype(np.int16)
    with wave.open(path, 'wb') as w:
        w.setnchannels(data.shape[1]); w.setsampwidth(2); w.setframerate(fs)
        w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    args = sys.argv[1:]
    if not args:
        print(__doc__); sys.exit(2)
    dry = '--dry' in args
    out = None
    lim = TP_LIMIT
    for i, a in enumerate(args):
        if a == '--out' and i + 1 < len(args):
            out = args[i + 1]
        if a == '--limit' and i + 1 < len(args):
            lim = float(args[i + 1])
    wavs = [a for a in args if a.lower().endswith('.wav')]
    rc = 0
    for w in wavs:
        rc |= run(w, out if len(wavs) == 1 else None, lim, dry)
    sys.exit(rc)
