# -*- coding: utf-8 -*-
"""主动找事 v1.0 ｜ 2026-12-15

「道」自己找事做：每 2 小时扫一遍自己的烂账，按分数挑出该干的活，能自己跑的自己跑，
跑不了的把「第一步」写清楚等人或下一轮大模型。空转时按题材池自拟一个任务，不空喊。

六个信息源（全部只读，不改别人的文件）：
  1 F:\\Daodao\\待优化.txt           P0/P1/P2/P3 待办
  2 自我状态\\问题库.json            open/wait 未解决问题（带复现次数的加分）
  3 能力检查\\<最新>.md              汇总行里的未解决数
  4 自我状态\\愉悦值.json            当前愉悦值
  5 学习排班.txt                    第一个「待学」项
  6 巡检报告\\两端自用_*.md          末行 SELFTEST 的 FAIL 数

打分：级别基础分（P0 100 / P1 70 / P2 45 / P3 25）+ 复发次数×12 + 龄期加分(≤15，每天1分)
      − 卡在用户侧 40（含「用户/USB/需插/真机」等字样，只能等，不能自己乱动）
一条只算一次分：同一批任务按 id 去重，当天同一 id 的自动执行只跑一次。

用法：
  python 主动找事.py            # 只出清单（安全，默认）
  python 主动找事.py --run      # 出清单 + 真跑 top1（仅限白名单命令）
  python 主动找事.py --show     # 打印当前清单前 8 行

产出：
  F:\\Daodao\\自主任务清单.md          （人看的，Top5）
  F:\\Daodao\\自我状态\\自主任务.json  （全量候选 + 打分 + 今日执行记录）
末行：SEEK|cand=N|auto=M|wait=K|top=<id>|run=<ok/idle>|PASS
"""
import io, json, os, re, sys, subprocess, datetime

DAY = datetime.date.today().strftime("%Y-%m-%d")
NOW = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
P = r"F:\Daodao"
STATE = os.path.join(P, "自我状态", "自主任务.json")
LIST_MD = os.path.join(P, "自主任务清单.md")
PY = r"E:\Python313\python.exe"

BASE = {"P0": 100, "P1": 70, "P2": 45, "P3": 25}
WAIT_WORDS = ("用户", "USB", "需插", "真机", "等用户", "手动")
STALE = []   # 「已经复查过、只是没关单」的 id 收集到这里

# 只有这些只读巡检能自己跑；改代码一律不自动执行
WHITELIST = {
    "版本机制": ["tools\\版本机制.py"],
    "两端自用体检": ["tools\\两端自用体检.py"],
    "愉悦值检查": ["tools\\愉悦值检查.py"],
    "纠错体检": ["tools\\纠错体检.py"],
    "学习复现日历": ["tools\\学习复现日历.py"],
    "骑乘相位判据": ["tools\\形象\\骑乘相位判据.py"],
    "蒙皮判据": ["tools\\形象\\蒙皮判据.py"],
    "响度体检": ["tools\\音频\\响度体检.py"],
    "重绘判据": ["tools\\界面\\重绘判据.py"],
    "合成判据": ["tools\\界面\\合成判据.py"],
    "动作体检": ["tools\\形象\\动作体检.py"],
    "判据检查": ["tools\\音乐\\判据检查\\判据检查.py"],
}

# 标题里出现这些词，就自动挂上对应只读巡检（能自己跑的先自己跑）
AUTO_MAP = [
    ("响度", "响度体检"), ("母带", "响度体检"), ("LUFS", "响度体检"),
    ("重绘", "重绘判据"), ("合成", "合成判据"), ("动作", "动作体检"),
    ("版本", "版本机制"), ("愉悦值", "愉悦值检查"),
]

# 这些不是「待办」，是规矩/结论，别当成活来干
RULE_PREFIX = ("停：", "注意", "原则", "红线", "说明", "结论")
# 这些说明问题其实已经复查过、只是没关单 —— 归到「该关没关」，不占 Top5
STALE_WORDS = ("已复查", "复查：", "已解决", "现已", "实际只剩")


def rd(path, enc="utf-8"):
    try:
        return io.open(path, encoding=enc, errors="ignore").read()
    except Exception:
        return ""


def age_days(s):
    m = re.search(r"(20\d\d)-(\d\d)-(\d\d)", s or "")
    if not m:
        return 0
    try:
        d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        return max(0, (datetime.date.today() - d).days)
    except Exception:
        return 0


def cand(id_, title, src, level, why, first, cmd=None, wait=False, recur=0, aged=0):
    score = BASE.get(level, 30) + recur * 12 + min(15, aged)
    if wait:
        score -= 40
    return {"id": id_, "标题": title, "来源": src, "级别": level, "分值": score,
            "依据": why, "第一步": first, "命令": cmd, "等用户": wait, "复发": recur}


def from_todo():
    out = []
    txt = rd(os.path.join(P, "待优化.txt"))
    for ln in txt.splitlines():
        ln = ln.strip()
        if not ln or "已解决" in ln:
            continue
        m = re.match(r"\[?(P[0-3])\]?\s*(.*)", ln)
        if not m:
            continue
        lv, body = m.group(1), m.group(2)
        if len(body) < 8:
            continue
        if body.startswith(RULE_PREFIX):
            continue
        key = "todo:" + re.sub(r"\W+", "", body)[:24]
        wait = any(w in body for w in WAIT_WORDS)
        out.append(cand(key, body[:64], "待优化.txt", lv,
                        "待优化里挂着 %s，龄期 %d 天" % (lv, age_days(body)),
                        "先定位到具体文件/函数，再按判据复测",
                        None, wait, 0, age_days(body)))
    return out


def from_problems():
    out = []
    try:
        d = json.load(io.open(os.path.join(P, "自我状态", "问题库.json"), encoding="utf-8"))
    except Exception:
        return out
    for it in d.get("问题", []):
        if it.get("状态") not in ("open", "wait"):
            continue
        title = it.get("标题", "")
        lv = it.get("严重度", "P2")
        recur = int(it.get("复发", 0) or it.get("复发次数", 0) or 0)
        note = it.get("解决说明", "") or ""
        if title.startswith(RULE_PREFIX):
            continue
        # 已经复查过、只是没关单的，归「该关没关」，不占 Top5
        if any(w in note for w in STALE_WORDS):
            STALE.append(it.get("id", ""))
            continue
        wait = it.get("状态") == "wait" or any(w in title for w in WAIT_WORDS)
        out.append(cand(it.get("id"), title[:64], "问题库 " + it.get("id", ""), lv,
                        "问题库里 %s 还开着（复发 %d 次）" % (it.get("id", ""), recur),
                        note or "按六步 SOP：先复现，再最小改动",
                        None, wait, recur, age_days(it.get("发现时间", ""))))
    return out


def from_checks():
    out = []
    d = os.path.join(P, "能力检查")
    if not os.path.isdir(d):
        return out
    files = sorted([f for f in os.listdir(d) if f.endswith(".md")])
    if not files:
        return out
    last = os.path.join(d, files[-1])
    txt = rd(last)
    m = None
    for line in txt.splitlines():
        if "汇总" in line and "未解决" in line:
            m = re.search(r"未解决\s*(\d+)", line) or m
    if m and int(m.group(1)) > 100:
        out.append(cand("checks:%s" % files[-1], "能力检查未解决堆积 %s 条" % m.group(1),
                        "能力检查\\" + files[-1], "P2",
                        "当天汇总行写着未解决 %s 条" % m.group(1),
                        "先按分值排序，一次只清 top3（别整批动）", None, False, 0, 0))
    return out


def from_mood():
    out = []
    try:
        d = json.load(io.open(os.path.join(P, "自我状态", "愉悦值.json"), encoding="utf-8"))
    except Exception:
        return out
    v = int(d.get("当前愉悦值", 50))
    if v < 80:
        out.append(cand("mood", "愉悦值只有 %d，偏低要查原因" % v, "愉悦值.json", "P2",
                        "低于 80 说明近期净扣分多于加分",
                        "看 events 尾部扣分项，逐条消掉（不许靠加假分拉回）", None, False, 0, 0))
    return out


def from_schedule():
    out = []
    txt = rd(os.path.join(P, "学习排班.txt"))
    for ln in txt.splitlines():
        if "待学" not in ln:
            continue
        parts = ln.split("|")
        if len(parts) >= 3:
            out.append(cand("study:" + parts[1][:10], "学第%s类：%s" % (parts[0], parts[1]),
                            "学习排班.txt", "P2",
                            "排班下一个待学项（不重复已学主题）",
                            "检索≥3源（1个专业站）→ 3–6 条可算判据 → 写脚本真跑 → 归档",
                            None, False, 0, 0))
            break
    return out


def from_selftest():
    out = []
    d = os.path.join(P, "巡检报告")
    if not os.path.isdir(d):
        return out
    fs = sorted([f for f in os.listdir(d) if f.startswith("两端自用_") and f.endswith(".md")])
    if not fs:
        return out
    txt = rd(os.path.join(d, fs[-1]))
    m = re.search(r"SELFTEST\|n=(\d+)\|pass=(\d+)\|fail=(\d+)", txt)
    if m and int(m.group(3)) > 0:
        fails = re.findall(r"FAIL (C\d+[^\n]*)", txt)
        out.append(cand("selftest:" + fs[-1][-12:-3], "两端自用体检 %s 项 FAIL" % m.group(3),
                        "巡检报告\\" + fs[-1], "P1",
                        "末行 %s" % m.group(0),
                        "先修 %s，第二步再复跑" % (fails[0][:40] if fails else "第一个 FAIL"),
                        ["tools\\两端自用体检.py"], False, 0, age_days(fs[-1])))
    return out


THEMES = ["雨隘·第二个副本", "稻田塚的守夜人", "花汛渡口的摆渡人", "山门夜巡",
          "雪夜的灯匠", "市井说书人的隐藏副本"]


def idle_seed(cands):
    """空转：按题材池自拟一个，别空喊。"""
    n = len(cands) % len(THEMES)
    t = THEMES[n]
    return cand("seed:" + DAY, "自拟：%s（做一个 30 秒可看的分镜或一段 8 格漫画）" % t,
                "自拟题材池", "P3",
                "手上的烂账都在等外部条件，没有可自己动手的活",
                "先写 6 行场景说明书 → 出 2 张场景图 → 判据过再画格", None, False, 0, 0)


def run_cmd(paths):
    full = [os.path.join(P, p) for p in paths]
    if not all(os.path.exists(f) for f in full):
        return "missing", "脚本不存在：%s" % paths
    try:
        r = subprocess.run([PY, "-X", "utf8", full[0]], capture_output=True,
                           timeout=240, cwd=P)
        out = (r.stdout or b"").decode("utf-8", "ignore").strip().splitlines()
        tail = " / ".join(out[-2:]) if out else (r.stderr or b"").decode("utf-8", "ignore")[-160:]
        return ("ok" if r.returncode == 0 else "fail"), tail[:300]
    except Exception as e:
        return "error", str(e)[:200]


def main():
    do_run = "--run" in sys.argv
    cands = []
    for f in (from_selftest, from_problems, from_todo, from_mood, from_checks, from_schedule):
        try:
            cands += f()
        except Exception:
            pass

    # 去重：同 id 只留分最高的
    seen = {}
    for c in cands:
        old = seen.get(c["id"])
        if old is None or c["分值"] > old["分值"]:
            seen[c["id"]] = c
    cands = sorted(seen.values(), key=lambda c: -c["分值"])

    # 能自己跑的：先按标题关键词挂只读巡检
    for c in cands:
        if c.get("命令") or c["等用户"]:
            continue
        for kw, name in AUTO_MAP:
            if kw in c["标题"] and name in WHITELIST:
                if os.path.exists(os.path.join(P, WHITELIST[name][0])):
                    c["命令"] = WHITELIST[name]
                    c["依据"] += "；已挂 %s 可先自跑一遍" % name
                    break

    auto = [c for c in cands if c.get("命令") and not c["等用户"]]
    waitn = [c for c in cands if c["等用户"]]
    if not [c for c in cands if not c["等用户"]]:
        cands.insert(0, idle_seed(cands))

    # 今日执行去重
    prev = {}
    if os.path.exists(STATE):
        try:
            prev = json.load(io.open(STATE, encoding="utf-8"))
        except Exception:
            prev = {}
    done = prev.get("今日执行", {}) if prev.get("日期") == DAY else {}
    run_res = "idle"

    top = cands[0] if cands else None
    if do_run and top and top.get("命令") and not top["等用户"]:
        if top["id"] in done:
            run_res = "skip(今日已跑)"
        else:
            st, msg = run_cmd(top["命令"])
            done[top["id"]] = {"时间": NOW, "结果": st, "摘要": msg}
            run_res = st
            top["执行摘要"] = msg

    data = {"日期": DAY, "时间": NOW, "候选数": len(cands), "可自动": len(auto),
            "等用户": len(waitn), "该关没关": sorted(set(STALE)), "候选": cands, "今日执行": done}
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    io.open(STATE, "w", encoding="utf-8").write(json.dumps(data, ensure_ascii=False, indent=1))

    # 人看的清单
    md = ["# 自主任务清单（%s）" % NOW, "",
          "候选 %d 条 ｜ 能自己跑 %d 条 ｜ 只能等用户 %d 条 ｜ 该关没关 %d 条"
          % (len(cands), len(auto), len(waitn), len(set(STALE))), "",
          "| 排序 | 分值 | 级别 | 事项 | 为什么是它 | 第一步 |", "|---|---|---|---|---|---|"]
    for i, c in enumerate(cands[:5], 1):
        md.append("| %d | %d | %s | %s | %s | %s |" % (
            i, c["分值"], c["级别"], c["标题"].replace("|", "/"),
            c["依据"].replace("|", "/")[:40], c["第一步"].replace("|", "/")[:40]))
    md += ["", "## 今日自动执行", ""]
    if done:
        for k, v in done.items():
            md.append("- **%s** %s → %s：%s" % (k, v["时间"], v["结果"], v["摘要"]))
    else:
        md.append("- 无（本轮只出清单，没跑东西）")
    io.open(LIST_MD, "w", encoding="utf-8").write("\n".join(md) + "\n")

    print("\n".join(md[:14]))
    print("SEEK|cand=%d|auto=%d|wait=%d|top=%s|run=%s|PASS" % (
        len(cands), len(auto), len(waitn), top["id"] if top else "none", run_res))


if __name__ == "__main__":
    main()
