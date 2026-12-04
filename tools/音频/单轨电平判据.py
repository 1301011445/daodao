# 程序版本：v1.0 | 2026-12-04 | 单轨电平判据：一次渲染拿分轨 RMS，判每轨是否落在 -18±3 dBFS
# 用法：python 单轨电平判据.py [歌曲模块.py ...]
# 末行：STEM|歌曲|人声..|低音..|和弦..|打击..|fail=n|PASS/FAIL
#
# 口径说明（写清阈值出处，便于复现）：
#   混音器把音符按 ch 分轨：0/4/5/6 人声（少年声/自然声/戏曲腔/电音），1 低音，2 和弦，3 打击乐（编配层次.py render）
#   render(..., want_sq=True) 在累加样本的同时累加「该通道样本平方和」，所以只要跑一遍就拿到分轨能量，
#   不用把同一段旋律渲 4 遍。RMS 取全曲长度 N，含休止段——调音台上看到的就是这个口径。
#   分母用全曲帧数而不是音符覆盖帧数，否则休止多的轨会被虚高。
#   电平先把分轨平方和乘上母带归一化增益 g²（g 来自同一次渲染），再做 10log10，才是成片里的真实 dBFS。
#   阈值：每轨 RMS ∈ [-18-3, -18+3] = [-21, -15] dBFS（人声轨允许 +1.5 余量，因为它要站在最前面）。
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

GROUPS = [("人声", {0, 4, 5, 6}, -16.5), ("低音", {1}, -18.0), ("和弦", {2}, -18.0), ("打击", {3}, -18.0)]
TOL = 3.0


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def db(v):
    return 10 * math.log10(max(1e-12, v))


def main(paths):
    arr = load(ARR, "arr")
    fails = 0
    for path, title in paths:
        if not os.path.isfile(path):
            print("MISS %s" % path)
            fails += 1
            continue
        m = load(path, "song%d" % abs(hash(path)))
        notes, mel, secs = m.build()
        arr.TEMPO = getattr(m, "TEMPO", 84)
        length, g, sq = arr.render(notes, TMP, want_sq=True)
        line = "STEM|%s" % title
        for label, chans, center in GROUPS:
            energy = sum(sq.get(c, 0.0) for c in chans) * g * g
            rms_db = db(energy / max(1, length))
            ok = abs(rms_db - center) <= TOL
            if not ok:
                fails += 1
            line += "|%s=%.2f%s" % (label, rms_db, "" if ok else "!")
        print(line + "|frames=%d|g=%.3f" % (length, g))
    print("STEM|fail=%d|%s" % (fails, "PASS" if fails == 0 else "FAIL"))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    args = [(a, os.path.splitext(os.path.basename(a))[0]) for a in sys.argv[1:]] or SONGS
    sys.exit(main(args))
