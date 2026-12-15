# -*- coding: utf-8 -*-
"""走脚步幅调参（2026-12-15）：给每个 sp 自动扫「分腿量 + 步幅」，直到三项判据都过。

为什么需要它：v136 的固定参数在裙摆宽的形象上会被画布裁掉（分腿拉满也只多 12px），
于是 W1 带宽极差/ W2 中心摆 / W4 单脚位移 三项互相打架，必须逐形象扫。
判据口径直接复用 tools/形象/走路步幅判据.py 的 measure()，不另立尺子。

用法：python -X utf8 走脚步幅调参.py --sp 4 5 6 --apply
"""
import argparse, importlib.util, os, shutil, sys
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
APK = os.path.join(ROOT, "src", "_apk", "assets")
sys.path.insert(0, os.path.join(ROOT, "tools", "形象"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


WB = _load("wb", os.path.join(ROOT, "tools", "形象", "走路步幅判据.py"))
B136 = _load("b136", os.path.join(ROOT, "tools", "形象", "骨架_v136_走路.py"))
REF, REF2 = 0.08, 0.035


def score(path):
    m = WB.measure(path)
    if not m:
        return None
    w1 = m["band_range"] / float(m["h"])
    w2 = m["cx_range"] / float(m["h"])
    w4 = m["foot_shift"] / float(m["h"])
    head = m["head_drift"] / float(m["h"])
    ok = w1 >= REF and max(w2, w4) >= REF2 and head <= 0.02
    return ok, w1, w2, w4, head


def tune(sp, apply=False):
    best = None
    for smin in (2.0, 3.0, 4.0):
        for spx in (6.0, 10.0, 14.0, 18.0, 22.0):
            for step in (8.0, 10.0, 12.0, 14.0):
                B136.make_strip(sp, False, 3.0, smin, spx, step)
                probe = os.path.join(APK, "_bone136_probe_%d.png" % sp)
                r = score(probe)
                if not r:
                    continue
                ok, w1, w2, w4, head = r
                if ok:
                    best = (w1, w2, w4, head, smin, spx, step)
                    break
            if best:
                break
        if best:
            break
    if not best:
        # 退一步：取「三项里过两项」的最好一档，记录下来给人看，别假装通过
        cand = None
        for smin in (2.0, 3.0, 4.0):
            for spx in (10.0, 14.0, 18.0):
                for step in (10.0, 12.0):
                    B136.make_strip(sp, False, 3.0, smin, spx, step)
                    r = score(os.path.join(APK, "_bone136_probe_%d.png" % sp))
                    if not r:
                        continue
                    ok, w1, w2, w4, head = r
                    hits = int(w1 >= REF) + int(max(w2, w4) >= REF2) + int(head <= 0.02)
                    if cand is None or hits > cand[0]:
                        cand = (hits, w1, w2, w4, head, smin, spx, step)
        print("TUNE_FAIL sp%-2d 最好只过 %d/3（W1 %.1f%% W2 %.1f%% W4 %.1f%% head %.1f%%）参 %.0f/%.0f/%.0f"
              % (sp, cand[0], cand[1] * 100, cand[2] * 100, cand[3] * 100, cand[4] * 100, cand[5], cand[6], cand[7]))
        return False
    w1, w2, w4, head, smin, spx, step = best
    B136.make_strip(sp, apply, 3.0, smin, spx, step)
    print("TUNE sp%-2d W1 %4.1f%% W2 %4.1f%% W4 %4.1f%% head %4.1f%% 参 split=%.0f+%.0f step=%.0f %s"
          % (sp, w1 * 100, w2 * 100, w4 * 100, head * 100, smin, spx, step, "APPLIED" if apply else "DRYRUN"))
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sp", nargs="+", type=int, required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    ok = sum(1 for sp in a.sp if tune(sp, a.apply))
    print("WALKTUNE|sp=%d|ok=%d|fail=%d|%s" % (len(a.sp), ok, len(a.sp) - ok, "PASS" if ok == len(a.sp) else "FAIL"))


if __name__ == "__main__":
    main()
