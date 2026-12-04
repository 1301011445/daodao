# 程序版本：v1.0 | 2026-12-04 | 第三遍副歌升幅判据：升幅 ≤1 半音 + 必须有编配抬升层 + 尾奏 ≤8 小节
# 用法：python 副歌升幅判据.py [歌曲模块.py ...]
# 末行：CHORUS3|歌曲|升幅..|抬升..|尾奏..|fail=n|PASS/FAIL
#
# 为什么卡这三条（第 8 类/第 34–37 类学习结论）：
#   1) 第三遍副歌靠「升调」硬顶是最省事也最廉价的做法。整段升 2 个半音会把人声顶到音域边缘，
#      听感从"更激动"变成"更紧"；半音内微升 + 编配加层（多一层打击乐/高一档和声）才是抬情绪的正路。
#   2) 抬升必须在编配上听得见，否则等于白升：判据用「第三遍副歌打击乐音符数 / 第二遍」≥1.15 来量。
#   3) 尾奏超过 8 小节就是拖尾，会把 3 分钟档的紧凑度吃掉（用户口径：170–200 秒，靠前奏间奏尾奏补齐但不许拖）。
#
# 升幅口径：取第三遍副歌人声最高音 − 第二遍副歌人声最高音（半音），这样量的是真听到的抬升，
#   不是代码里写的 BASE 常数（常数改对了但旋律轮廓没跟着走的情况，这里能抓出来）。
import importlib.util
import os
import sys

SONGS = [
    (r"F:\Daodao\tools\音乐\故乡歌\故乡歌.py", "归途的月光"),
    (r"F:\Daodao\tools\音乐\打工人歌\打工人歌.py", "把好日子扛在肩上"),
    (r"F:\Daodao\tools\音乐\少年歌\少年歌.py", "少年模样"),
]

MAX_RAISE = 1          # 第三遍副歌升幅 ≤1 半音
MIN_RAISE = 0          # 升幅不能为负（最激动的一遍不能比第二遍还低）
LIFT_RATIO = 1.15      # 第三遍打击乐音符数 ≥ 第二遍 ×1.15
OUTRO_BARS_MAX = 8     # 尾奏 ≤8 小节
VOCAL_CH = (0, 4, 5, 6)


def load(path):
    spec = importlib.util.spec_from_file_location("s%d" % abs(hash(path)), path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def chord_of(m):
    return m.build()


def split_build(res):
    """build() 有的歌返回 (notes, mel, secs)，有的返回 (notes, secs)；统一取首尾。
    段表一定是最后一个返回值，mel_meta 在中间（可为 None）。"""
    notes = res[0]
    secs = res[-1] if isinstance(res[-1], list) and len(res) >= 2 else res[1]
    return notes, secs


def sec_of(secs, tag):
    for s in secs:
        if s["tag"] == tag:
            return s
    return None


def main(items):
    fails = 0
    for path, title in items:
        if not os.path.isfile(path):
            print("MISS %s" % path)
            fails += 1
            continue
        m = load(path)
        notes, secs = split_build(m.build())
        if not secs or not isinstance(secs[0], dict) or "tag" not in secs[0]:
            print("CHORUS3|%s|段表格式不符 FAIL" % title)
            fails += 1
            continue
        c2, c3 = sec_of(secs, "C2"), sec_of(secs, "C3")
        if not c2 or not c3:
            print("CHORUS3|%s|缺 C2/C3 段 FAIL" % title)
            fails += 1
            continue
        peak = {}
        for tag, sec in (("C2", c2), ("C3", c3)):
            v = [n["pitch"] for n in notes if n["ch"] in VOCAL_CH and sec["t0"] <= n["t"] < sec["t1"]]
            peak[tag] = max(v) if v else 0
        raise_st = peak["C3"] - peak["C2"]
        drums2 = len([n for n in notes if n["ch"] == 3 and c2["t0"] <= n["t"] < c2["t1"]])
        drums3 = len([n for n in notes if n["ch"] == 3 and c3["t0"] <= n["t"] < c3["t1"]])
        lift = (drums3 / float(drums2)) if drums2 else 999.0
        outro = None
        for s in secs:
            if s["tag"] in ("O", "O1", "OUTRO"):
                outro = s
        obars = outro["bars"] if outro else 0
        ok_raise = MIN_RAISE <= raise_st <= MAX_RAISE
        ok_lift = lift >= LIFT_RATIO
        ok_outro = 0 < obars <= OUTRO_BARS_MAX
        if not (ok_raise and ok_lift and ok_outro):
            fails += 1
        print("CHORUS3|%s|升幅%d%s|抬升%.2f%s|尾奏%d小节%s"
              % (title, raise_st, "" if ok_raise else "!",
                 lift, "" if ok_lift else "!", obars, "" if ok_outro else "!"))
    print("CHORUS3|fail=%d|%s" % (fails, "PASS" if fails == 0 else "FAIL"))
    return 0 if fails == 0 else 1


if __name__ == "__main__":
    args = [(a, os.path.splitext(os.path.basename(a))[0]) for a in sys.argv[1:]] or SONGS
    sys.exit(main(args))
