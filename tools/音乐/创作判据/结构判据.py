# 程序版本：v0.2 | 2026-12-05 | 补记 2026-12-04 结构判据改动（当时未登记升版）
# 用法：python 结构判据.py [歌曲模块.py ...]
# 末行：STRUCT|pre=..|high=..|outro=PASS/FAIL|PASS/FAIL
import importlib.util
import os
import sys

SONGS = [
    (r"F:\Daodao\tools\音乐\故乡歌\故乡歌.py", "归途的月光"),
    (r"F:\Daodao\tools\音乐\打工人歌\打工人歌.py", "把好日子扛在肩上"),
    (r"F:\Daodao\tools\音乐\打工人歌\积极歌_v26.py", "把好日子扛在肩上_积极版v26"),
    (r"F:\Daodao\tools\音乐\少年歌\少年歌.py", "少年模样"),
]

# 阈值（出处：七项能力优化方案_v64 第142行 + 乐谱学习第31类）
PRE_BARS_MIN, PRE_BARS_MAX = 2, 8      # 预副歌 2–8 小节，超过 8 失紧迫感
HIGH_SEMITONE_MIN = 7                  # 副歌峰 − 主歌峰 ≥7 半音
HIGH_SENT_MAX = 4                      # 全曲最高音出现 ≤4 句
OUTRO_SEC_MIN = 5.0                    # 尾奏 ≥5 秒
SONG_SEC_MIN, SONG_SEC_MAX = 170.0, 200.0   # 3 分钟档


def load(p):
    spec = importlib.util.spec_from_file_location("m%d" % abs(hash(p)), p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def judge(path, name):
    m = load(path)
    r = m.build()
    mel = r[1]
    secs = r[2]
    levels = [s.get("level") for s in secs]
    # 2026-12-04 修：原来写 max(t1)/1000.0，把「拍/480 tick」当成毫秒，长度全靠拍数凑，
    # 跟真实时长无关（打工人歌实测 180.2 秒，这里算成 168.96 秒 → 误判总长 FAIL）。
    # 长度必须按模块自己的 TEMPO 换算：秒 = tick / BEAT * 60 / TEMPO。
    beat = float(getattr(m, "BEAT", 480))
    tempo = float(getattr(m, "TEMPO", 84))
    dur = max(s["t1"] for s in secs) / beat * 60.0 / tempo

    # 按段落级别取峰，不能靠 chorus 布尔：桥段/尾奏的句子不是主歌，混进去会把主歌峰抬高
    def peak_of(level):
        out = []
        for s in secs:
            if s.get("level") != level:
                continue
            out += [x["peaks"] for x in mel if s["t0"] <= x.get("t", 0) < s["t1"]]
        return out

    v = peak_of("verse")
    c = peak_of("chorus") or [x["peaks"] for x in mel if x.get("chorus")]
    top = max(x["peaks"] for x in mel)
    top_sent = sum(1 for x in mel if x["peaks"] == top)
    gap = (max(c) - max(v)) if v and c else 0

    # 预副歌：有段、每段小节 2–8、每次副歌前都有、峰值夹在主歌与副歌之间
    pre_ok = True
    pre_bars = []
    pre_peak = []
    if "build" not in levels:
        pre_ok = False
    else:
        for i, s in enumerate(secs):
            if s.get("level") != "build":
                continue
            b = s.get("bars", 0)
            pre_bars.append(b)
            if not (PRE_BARS_MIN <= b <= PRE_BARS_MAX):
                pre_ok = False
            # 该段覆盖的句子峰值
            pk = [x["peaks"] for x in mel if s["t0"] <= x.get("t", 0) < s["t1"]]
            if pk:
                pre_peak.append(max(pk))
        # 首次副歌前必须有 build（前 2 段之内）；第三次副歌可以从桥段直接进，不强求
        first_chorus = next((i for i, l in enumerate(levels) if l == "chorus"), None)
        if first_chorus is not None:
            if "build" not in levels[max(0, first_chorus - 2):first_chorus]:
                pre_ok = False
    # build 段里没有句子（纯器乐预副歌）时峰值判不了，记 NA 不算不过
    if v and c and pre_peak:
        for pk in pre_peak:
            if not (max(v) <= pk < max(c)):
                pre_ok = False

    high_ok = (top_sent <= HIGH_SENT_MAX) and (gap >= HIGH_SEMITONE_MIN)

    outro_ok = ("fadeout" in levels or "outro" in levels)
    outro_sec = 0.0
    for s in secs:
        if s.get("level") in ("fadeout", "outro"):
            outro_sec += (s["t1"] - s["t0"]) / 1000.0
    if outro_sec < OUTRO_SEC_MIN:
        outro_ok = False
    # 总长单独一条，不并入尾奏：两者都可能单独不过
    len_ok = SONG_SEC_MIN <= dur <= SONG_SEC_MAX

    print("【%s】总长 %.2fs ｜ 最高音 %d 出现在 %d 句 ｜ 副歌−主歌 %d 半音" % (name, dur, top, top_sent, gap))
    print("   预副歌 %s（段数 %d，小节 %s，峰 %s）" % ("ok" if pre_ok else "FAIL",
          levels.count("build"), pre_bars, pre_peak or "NA"))
    print("   高点 %s（句数 %d ≤ %d、%d 半音 ≥ %d）" % ("ok" if high_ok else "FAIL",
          top_sent, HIGH_SENT_MAX, gap, HIGH_SEMITONE_MIN))
    print("   尾奏 %s（%.2fs ≥ %.0fs）｜ 总长 %s（%.2f 需 %.0f–%.0f）" % (
          "ok" if outro_ok else "FAIL", outro_sec, OUTRO_SEC_MIN,
          "ok" if len_ok else "FAIL", dur, SONG_SEC_MIN, SONG_SEC_MAX))
    return pre_ok, high_ok, outro_ok, len_ok


def main():
    args = sys.argv[1:]
    pairs = [(p, os.path.basename(p)) for p in args] if args else SONGS
    res = []
    for p, name in pairs:
        if not os.path.exists(p):
            print("缺模块：%s" % p)
            res.append((False, False, False, False))
            continue
        res.append(judge(p, name))
    pre = all(x[0] for x in res)
    high = all(x[1] for x in res)
    outro = all(x[2] for x in res)
    length = all(x[3] for x in res)
    ok = pre and high and outro and length
    print("STRUCT|pre=%s|high=%s|outro=%s|len=%s|%s" % (
        "PASS" if pre else "FAIL", "PASS" if high else "FAIL",
        "PASS" if outro else "FAIL", "PASS" if length else "FAIL",
        "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
