# -*- coding: utf-8 -*-
"""走步裙摆 v1（2026-12-15）：给「裙摆宽到分不开腿」的形象出走路条带。

问题：v136 靠左右半边反向横移来分开两腿，裙摆宽的形象（sp6 底带只 43~55px 宽、
但画布已被裙摆占满）拉满分腿也只多 12px，走路步幅判据 W1 带宽极差永远到不了 8%。
做法：改成「整段下身绕中线做横向缩放 + 整体重心横移」——
  · 缩放：contact 帧 k=1.00（裙摆铺开），passing 帧 k=0.88（裙摆收拢），宽度天然有极差且不越界；
  · 横移：dx 随相位左右摆，重心真的换脚（W2 有数）；
  · 上身按两拍 bob 起伏，头顶漂移受 bob 幅度约束。
判据口径一律复用 tools/形象/走路步幅判据.py，不另立尺子。

用法：python -X utf8 走步裙摆.py --sp 6 9 --apply
"""
import argparse, importlib.util, os, shutil, sys
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
APK = os.path.join(ROOT, "src", "_apk", "assets")
W, H = 192, 384
sys.path.insert(0, os.path.join(ROOT, "tools", "形象"))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


WB = _load("wb", os.path.join(ROOT, "tools", "形象", "走路步幅判据.py"))
REF, REF2 = 0.08, 0.035


def body_geo(arr):
    al = arr[..., 3]
    ys, xs = np.where(al > 40)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    body_h = y1 - y0 + 1
    return y0, y1, x0, x1, body_h


def frame(base, bob, k, dx, ysplit=0.60):
    a = np.array(base.convert("RGBA"))
    h, w = a.shape[:2]
    y0, y1, x0, x1, body_h = body_geo(a)
    ys_ = int(round(y0 + body_h * ysplit))
    cx = int(round((x0 + x1) / 2.0))
    out = np.zeros_like(a)
    dy = int(round(bob))
    for y in range(0, ys_):
        sy = y - dy
        if 0 <= sy < h:
            out[y] = a[sy]
    # 下身：按 k 缩放（围绕 cx），再整体横移 dx
    lower = Image.fromarray(a[ys_:, :, :]).resize((max(8, int(round(w * k))), h - ys_), Image.LANCZOS)
    ox = cx - int(round(lower.width / 2.0)) + int(round(dx))
    canvas = Image.new("RGBA", (w, h - ys_), (0, 0, 0, 0))
    canvas.paste(lower, (ox, 0))
    out[ys_:, :, :] = np.array(canvas)
    return Image.fromarray(out)


def make(sp, apply=False, bob_px=3.0, k_min=0.88, shift=8.0):
    p = os.path.join(APK, "stand_%d.png" % sp)
    if not os.path.exists(p):
        print("SKIP sp%d 无 stand" % sp)
        return False
    base = Image.open(p).convert("RGBA")
    strip = Image.new("RGBA", (W * 8, H), (0, 0, 0, 0))
    for i in range(8):
        ph = 2 * np.pi * i / 8
        bob = -bob_px * np.sin(2 * ph)
        k = k_min + (1.0 - k_min) * abs(np.cos(2 * ph))      # contact 帧最宽
        dx = shift * np.sin(ph)
        strip.paste(frame(base, bob, k, dx).resize((W, H), Image.LANCZOS), (i * W, 0))
    out = os.path.join(APK, "walk8_%d.png" % sp)
    if apply:
        bak = out + ".bak_20261215_sway"
        if os.path.exists(out) and not os.path.exists(bak):
            shutil.copy2(out, bak)
        strip.save(out)
        print("WROTE sp%d k_min=%.2f shift=%.1f" % (sp, k_min, shift))
    else:
        probe = os.path.join(APK, "_sway_probe_%d.png" % sp)
        strip.save(probe)
        print("DRYRUN sp%d -> %s" % (sp, probe))
    return True


def score(path):
    m = WB.measure(path)
    if not m:
        return None
    w1 = m["band_range"] / float(m["h"]); w2 = m["cx_range"] / float(m["h"])
    w4 = m["foot_shift"] / float(m["h"]); head = m["head_drift"] / float(m["h"])
    ok = w1 >= REF and max(w2, w4) >= REF2 and head <= 0.02
    return ok, w1, w2, w4, head


def tune(sp, apply=False):
    best, cand = None, None
    for km in (0.90, 0.88, 0.86, 0.84, 0.82, 0.80):
        for sh in (8.0, 10.0, 12.0, 14.0, 16.0):
            for bob in (3.0, 2.4):
                make(sp, False, bob, km, sh)
                r = score(os.path.join(APK, "_sway_probe_%d.png" % sp))
                if not r:
                    continue
                ok, w1, w2, w4, head = r
                if ok:
                    best = (w1, w2, w4, head, km, sh, bob); break
                hits = int(w1 >= REF) + int(max(w2, w4) >= REF2) + int(head <= 0.02)
                if cand is None or hits > cand[0]:
                    cand = (hits, w1, w2, w4, head, km, sh, bob)
            if best:
                break
        if best:
            break
    if not best:
        c = cand or (0, 0, 0, 0, 0, 0, 0, 0)
        print("SWAY_FAIL sp%-2d 最好 %d/3（W1 %.1f%% W2 %.1f%% W4 %.1f%% head %.1f%%）k=%.2f shift=%.0f"
              % (sp, c[0], c[1] * 100, c[2] * 100, c[3] * 100, c[4] * 100, c[5], c[6]))
        return False
    w1, w2, w4, head, km, sh, bob = best
    make(sp, apply, bob, km, sh)
    print("SWAY sp%-2d W1 %4.1f%% W2 %4.1f%% W4 %4.1f%% head %4.1f%% k=%.2f shift=%.0f %s"
          % (sp, w1 * 100, w2 * 100, w4 * 100, head * 100, km, sh, "APPLIED" if apply else "DRYRUN"))
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sp", nargs="+", type=int, required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    ok = sum(1 for sp in a.sp if tune(sp, a.apply))
    print("WALKSWAY|sp=%d|ok=%d|fail=%d|%s" % (len(a.sp), ok, len(a.sp) - ok, "PASS" if ok == len(a.sp) else "FAIL"))


if __name__ == "__main__":
    main()
