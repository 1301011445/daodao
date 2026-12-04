# 程序版本：v1.1 | 2026-12-04 | 单轨电平判据（平衡口径版）
# 用法：python 单轨电平判据.py [歌曲模块.py ...]
# 末行：STEM|歌曲|人声..|低音..|和弦..|打击..|fail=n|PASS/FAIL
#
# 口径为什么从「每轨 -18 dBFS」改成「相对平衡」（v1.0 → v1.1，实测后改的，不是拍脑袋）：
#   四轨同时混，若每轨都真在 -18 dBFS，四项相加就是 -12 dBFS，成片根本压不到 -16 LUFS。
#   所以「-18 dBFS」在真实调音台上是**单轨录进来的增益预留**（0 VU ≈ -18 dBFS），
#   不是「混完之后每轨都还剩 -18」。合成管线里没有绝对刻度，只有最后峰值归一，
#   拿它当绝对目标会得出「低音差 6 dB」这种假结论（v1.0 就踩了这个坑）。
#   真正能判、也真正有意义的是三条：
#     1) 人声必须是持续轨里最响的一条（它是主音）；
#     2) 低音比人声低 8 dB 以内、和弦比人声低 6 dB 以内（低了听不见，高了盖住咬字）；
#     3) 打击乐是脉冲信号，长时 RMS 天然低，改判「能量占比」3%–15%。
#   绝对值照旧输出（便于横向对比），但不参与判分。
#
# 分轨能量怎么来：编配层次.render(..., want_sq=True) 在累加样本的同时累加该通道样本平方和，
#   一次渲染拿全部分轨能量，不用把同一段旋律渲 4 遍（一遍 40 秒，4 遍就是 3 分钟）。
import importlib.util
import math
import os
import sys

ARR = r"F:\Daodao\tools\音乐\编配对比\编配层次.py"
TMP = r"F:\Daodao\_tmp_stem.wav"

SONGS = [
    (r"F:\Daodao\tools\音乐\故乡歌\故乡歌.py", "归途的月光"),
    (r"F:\Daodao\tools\音乐\打工人歌\打工人歌.py", "把好日子扛在肩上"),
    (r"F:\Daodao\tools\音乐\少年歌\少年歌.py", "少年模样"),
]

BASS_MAX_UNDER = 8.0      # 低音最多比人声低 8 dB
HARMONY_MAX_UNDER = 6.0   # 和弦最多比人声低 6 dB
HARMONY_ABOVE_TOL = 0.5   # 和弦最多可以比人声高 0.5 dB（人耳约 1 dB 才分得出，留半个 JND 防抖）
DRUM_SHARE_MIN, DRUM_SHARE_MAX = 0.03, 0.15
VOCAL_CENTER, VOCAL_TOL = -18.0, 3.0   # 人声绝对值只做参考窗口，超出记提示不判 FAIL


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def db(v):
    return 10 * math.log10(max(1e-12, v))


def main(items):
    arr = load(ARR, "arr")
    fails = 0
    for path, title in items:
        if not os.path.isfile(path):
            print("MISS %s" % path)
            fails += 1
            continue
        m = load(path, "song%d" % abs(hash(path)))
        notes = m.build()[0]
        arr.TEMPO = getattr(m, "TEMPO", 84)
        length, g, sq = arr.render(notes, TMP, want_sq=True)
        total = sum(sq.get(c, 0.0) for c in range(7))
        lv = {}
        for key, chans in (("vocal", {0, 4, 5, 6}), ("bass", {1}), ("harm", {2}), ("drum", {3})):
            lv[key] = db(sum(sq.get(c, 0.0) for c in chans) * g * g / max(1, length))
        share = sum(sq.get(c, 0.0) for c in {3}) / max(1e-12, total)
        bad = []
        if lv["harm"] - lv["vocal"] > HARMONY_ABOVE_TOL:
            bad.append("和弦盖过人声")
        if lv["vocal"] - lv["bass"] > BASS_MAX_UNDER:
            bad.append("低音埋了")
        if lv["vocal"] - lv["harm"] > HARMONY_MAX_UNDER:
            bad.append("和弦埋了")
        if not (DRUM_SHARE_MIN <= share <= DRUM_SHARE_MAX):
            bad.append("鼓占比%.1f%%" % (share * 100))
        if bad:
            fails += 1
        print("STEM|%s|人声=%.2f%s|低音=%.2f(%.1f下)|和弦=%.2f(%.1f下)|打击=%.2f|占比%.1f%%|%s"
              % (title, lv["vocal"],
                 "" if abs(lv["vocal"] - VOCAL_CENTER) <= VOCAL_TOL else "※",
                 lv["bass"], lv["vocal"] - lv["bass"],
                 lv["harm"], lv["vocal"] - lv["harm"],
                 lv["drum"], share * 100,
                 "PASS" if not bad else "FAIL " + "、".join(bad)))
    print("STEM|fail=%d|%s" % (fails, "PASS" if fails == 0 else "FAIL"))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    args = [(a, os.path.splitext(os.path.basename(a))[0]) for a in sys.argv[1:]] or SONGS
    sys.exit(main(args))
