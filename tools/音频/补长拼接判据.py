# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-09 | 第6类九轮·补长拼接判据（前奏/间奏/尾奏补长后仍要过接缝，不许靠灌水拉长）
"""补长拼接判据：一首歌靠"前奏/间奏/尾奏"补到 3 分钟档之后，还要经得起三条追问——
补进去的地方接得上吗（接缝）、钩子进得快不快（前奏）、收得干不干净（尾奏）。

来源（真读过，与 接缝爆音判据.py 同源）：
  1) Sound On Sound《Reaper: Best Ways Of Hiding The Edit》——剪点处 1-5 ms 交叉淡化，噪声段 2 ms；
  2) Sound On Sound《Stereo Editing Part 2》——零交叉点剪不等于没爆音，两侧必须同相平滑；
  3) MIT OCW 21M.380 Session 6——相关素材等增益 g_in+g_out=1，不相关等功率 g_in^2+g_out^2=1；
  4) Steinberg Nuendo《Crossfade Editor》——Equal Gain / Equal Power 两种曲线。

判据（阈值取自本机三首成品 22.05 kHz 实测后留余量）：
  K1 成品时长 170–200 秒（3 分钟档，靠加段补长，不拉长句子）。
  K2 接缝五条 J1–J5 全过（直接复用 接缝爆音判据.py 的实现，不另立口径）。
  K3 前奏钩子：主能量到达时间 <= 15 秒（前 15 秒内出现 >= 全曲 60 分位 RMS 的帧）。
  K4 尾奏收口：末 16 秒（约 8 小节 @120BPM 4/4）帧 RMS 线性斜率 < 0，且末段平均能量 <= 主体平均能量的 0.6。
  K5 不许灌水：全曲 20 ms 帧 RMS 中低于 -40 dBFS 的帧占比 <= 8%。

用法：
    python 补长拼接判据.py                     # 默认扫 F:\\Daodao\\音频母带\\*限幅*.wav
    python 补长拼接判据.py <wav...>
    python 补长拼接判据.py --selftest（自检用 27 秒短样本，K1 时长项按"短样本跳过"处理，只验 K2–K5 的判法没错）。
输出末行：PADSPLICE|files=N|pass=N|fail=N|PASS/FAIL
"""
import importlib.util
import math
import os
import sys
import tempfile
import wave

import numpy as np

SEC_MIN, SEC_MAX = 170.0, 200.0
HOOK_MAX_SEC = 15.0
TAIL_SEC = 16.0
TAIL_ENERGY_RATIO = 0.6
SILENT_FRAME_RATIO = 0.08
SILENT_DB = -40.0

_HERE = os.path.dirname(os.path.abspath(__file__))


def _load_splice():
    p = os.path.join(_HERE, '接缝爆音判据.py')
    spec = importlib.util.spec_from_file_location('splice_judge', p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


SP = _load_splice()


def frames_db(mono, fs, blk_ms=20.0):
    blk = max(1, int(fs * blk_ms / 1000.0))
    if len(mono) < blk:
        return np.array([-120.0])
    hop = blk
    n = (len(mono) - blk) // hop + 1
    idx = np.arange(blk)[None, :] + (np.arange(n) * hop)[:, None]
    e = np.mean(mono[idx] ** 2, axis=1) + 1e-12
    return 10 * np.log10(e)


def judge_array(fs, mono):
    r = dict(fs=fs, sec=round(len(mono) / fs, 2))
    sp = SP.judge_array(fs, mono)
    for k in ('J1', 'J2', 'J3', 'J4', 'J5'):
        r[k] = sp[k]

    # K1 时长
    r['K1'] = SEC_MIN <= r['sec'] <= SEC_MAX

    # K2 接缝
    r['K2'] = all(r[k] for k in ('J1', 'J2', 'J3', 'J4', 'J5'))

    db = frames_db(mono, fs)
    frame_sec = 0.020
    p60 = float(np.percentile(db, 60))
    idx = np.where(db >= p60 - 1e-9)[0]
    hook_t = float(idx[0] * frame_sec) if len(idx) else 999.0
    r['hook_sec'] = round(hook_t, 2)
    r['K3'] = hook_t <= HOOK_MAX_SEC

    # K4 尾奏收口
    tail_n = int(TAIL_SEC * fs)
    if len(mono) > tail_n and tail_n > 0:
        tdb = frames_db(mono[-tail_n:], fs)
        x = np.arange(len(tdb))
        slope = float(np.polyfit(x, tdb, 1)[0]) if len(tdb) > 2 else 0.0
        tail_e = float(np.mean(tdb))
    else:
        slope, tail_e = 0.0, 0.0
    body_e = float(np.mean(db))
    ratio = tail_e - body_e  # dB 差
    r['tail_slope_db_per_frame'] = round(slope, 3)
    r['tail_vs_body_db'] = round(ratio, 2)
    r['K4'] = slope < 0 and ratio <= 10 * math.log10(TAIL_ENERGY_RATIO)

    # K5 灌水：只看"中段"（去掉末 16 秒尾奏，渐弱收尾不算灌水，塞静音才算）
    tail_frames = int(TAIL_SEC / 0.020)
    core = db[:-tail_frames] if len(db) > tail_frames else db
    silent_ratio = float(np.mean(core < SILENT_DB))
    r['silent_ratio'] = round(silent_ratio, 4)
    r['K5'] = silent_ratio <= SILENT_FRAME_RATIO
    r['PASS'] = all(r[k] for k in ('K1', 'K2', 'K3', 'K4', 'K5'))
    return r


def judge(path):
    fs, x = SP.read_wav(path)
    mono = x.mean(axis=1) if x.shape[1] > 1 else x[:, 0]
    r = judge_array(fs, mono)
    r['file'] = os.path.basename(path)
    return r


def _build(fs, kind):
    """合成两份对比样本：ok=有效补长（前奏短淡入、尾部渐弱）；bad=灌水拉长（中段塞长静音、尾部硬切）。"""
    beat = 0.5  # 120 BPM 的每拍
    seg = int(fs * beat * 24)          # 主体 12 秒（24 拍）
    t = np.arange(seg) / fs
    body = (0.35 * np.sin(2 * math.pi * 220 * t)
            + 0.15 * np.sin(2 * math.pi * 440 * t + 0.3))
    n10 = int(0.020 * fs)
    body[:n10] *= np.linspace(0, 1, n10)
    body[-n10:] *= np.linspace(1, 0, n10)

    if kind == 'ok':
        # 合格的补长：短前奏（钩子 1 秒就进）+ 主体 + 长渐弱尾奏（末 16 秒全在衰减段）
        pre = int(fs * 1.0)
        pt = np.arange(pre) / fs
        pre_w = 0.10 * np.sin(2 * math.pi * 330 * pt)
        pre_w[:n10] *= np.linspace(0, 1, n10)
        seg2 = int(fs * 6.0)
        t2 = np.arange(seg2) / fs
        body = (0.35 * np.sin(2 * math.pi * 220 * t2)
                + 0.15 * np.sin(2 * math.pi * 440 * t2 + 0.3))
        body[:n10] *= np.linspace(0, 1, n10)
        post = int(fs * 20.0)
        qt = np.arange(post) / fs
        env = np.exp(-qt / 5.0)
        post_w = 0.20 * env * np.sin(2 * math.pi * 220 * qt)
        out = np.concatenate([pre_w, body, post_w])
    else:
        # 灌水拉长：前奏塞 2 秒静音（钩子迟到）+ 中段又塞长静音 + 末尾硬切
        pre = int(fs * 2.0)
        post = int(fs * 20.0)
        out = np.concatenate([np.zeros(pre), body, np.zeros(post)])
        out[-10:] = 0.9  # 硬切
    return out


def selftest():
    fs = 22050
    d = tempfile.mkdtemp(prefix='padsplice_')
    results = {}
    for kind in ('ok', 'bad'):
        p = os.path.join(d, kind + '.wav')
        SP.write_wav(p, fs, _build(fs, kind))
        results[kind] = judge(p)
    r_ok, r_bad = results['ok'], results['bad']
    keys = ('K2', 'K3', 'K4', 'K5')  # 自检短样本不判 K1 时长
    ok_ok = all(r_ok[k] for k in keys)
    bad_ok = not all(r_bad[k] for k in keys)
    print('自检 ok : %s（短样本跳过K1）| sec=%.2f hook=%.2f tailBody=%.1fdB silent=%.3f | K2=%s K3=%s K4=%s K5=%s'
          % ('PASS' if ok_ok else 'FAIL', r_ok['sec'], r_ok['hook_sec'], r_ok['tail_vs_body_db'],
             r_ok['silent_ratio'], r_ok['K2'], r_ok['K3'], r_ok['K4'], r_ok['K5']))
    print('自检 bad: %s（应 FAIL）| sec=%.2f hook=%.2f silent=%.3f | K2=%s K3=%s K4=%s K5=%s'
          % ('FAIL 符合预期' if bad_ok else 'PASS 判据失效',
             r_bad['sec'], r_bad['hook_sec'], r_bad['silent_ratio'],
             r_bad['K2'], r_bad['K3'], r_bad['K4'], r_bad['K5']))
    return ok_ok and bad_ok


def default_files():
    master = r'F:\Daodao\音频母带'
    if os.path.isdir(master):
        return [os.path.join(master, f) for f in sorted(os.listdir(master))
                if f.lower().endswith('.wav') and '限幅' in f]
    return []


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if '--selftest' in sys.argv[1:]:
        ok = selftest()
        print('SELFTEST|%s' % ('PASS' if ok else 'FAIL'))
        return 0 if ok else 1
    files = args or default_files()
    if not files:
        print('没找到可判的成品 wav')
        return 2
    rows = []
    for f in files:
        try:
            rows.append(judge(f))
        except Exception as e:
            rows.append(dict(file=os.path.basename(f), error=str(e)))
    for r in rows:
        if 'error' in r:
            print('%-30s ERROR %s' % (r['file'], r['error']))
            continue
        print('%-30s %s | sec=%.2f hook=%.2f tailSlope=%.3f tailBody=%.1fdB silent=%.3f | K1=%s K2=%s K3=%s K4=%s K5=%s'
              % (r['file'], 'PASS' if r['PASS'] else 'FAIL', r['sec'], r['hook_sec'],
                 r['tail_slope_db_per_frame'], r['tail_vs_body_db'], r['silent_ratio'],
                 r['K1'], r['K2'], r['K3'], r['K4'], r['K5']))
    n = len(rows)
    npass = sum(1 for r in rows if r.get('PASS'))
    print('PADSPLICE|files=%d|pass=%d|fail=%d|%s' % (n, npass, n - npass, 'PASS' if npass == n else 'FAIL'))
    return 0 if npass == n else 1


if __name__ == '__main__':
    sys.exit(main())
