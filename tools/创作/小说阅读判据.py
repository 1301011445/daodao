# -*- coding: utf-8 -*-
r"""小说阅读判据 v1.0（第25条落地）
用法：
  python -X utf8 小说阅读判据.py --check            校台账 F:\Daodao\创作学习\小说阅读台账.md
  python -X utf8 小说阅读判据.py --lyric <词.md>     校成品歌词（意象/实物/对白/转折）
末行：NOVEL|checks=n|pass=n|fail=n|PASS|FAIL
"""
import sys, re, os, datetime

LEDGER = r"F:\Daodao\创作学习\小说阅读台账.md"

# 具体实物词表（技法二：情绪挂在实物上）
THINGS = ["门", "路", "灯", "家", "手", "街", "太阳", "饭", "鞋", "车", "票",
          "钱", "窗", "桌", "碗", "伞", "兜", "衣", "肩", "米", "水", "杯",
          "硬币", "饭盒", "公交卡", "泥", "墙", "桥", "床", "锅"]
# 抽象词表（技法二反面：副歌全靠这些词就没有画面）
ABSTRACT = ["成长", "从容", "希望", "梦想", "未来", "力量", "温暖", "美好", "坚持", "勇气"]


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def check_ledger():
    checks, fails, lines = 0, [], []
    if not os.path.exists(LEDGER):
        print("NOVEL|checks=1|pass=0|fail=1|FAIL 台账不存在:" + LEDGER)
        return 1
    text = read(LEDGER)
    blocks = re.split(r"\n## ", text)[1:]
    checks += 1
    if not blocks:
        fails.append("无任何阅读记录")
    for b in blocks:
        date = b.split("\n")[0].strip()
        tag = date[:10]
        checks += 1
        if not re.search(r"书名·作者：[^\n]{4,}", b):
            fails.append(f"{tag} 缺书名·作者")
        checks += 1
        urls = re.findall(r"https?://[^\s；;]+", b)
        if not urls:
            fails.append(f"{tag} 缺来源URL")
        checks += 1
        if not re.search(r"题材：[^\n]{2,}", b):
            fails.append(f"{tag} 缺题材")
        checks += 1
        tech = re.findall(r"### 技法[一二三四五六七八九十\d]+", b)
        if len(tech) < 3:
            fails.append(f"{tag} 技法仅{len(tech)}条(<3)")
        # 每条技法必须带“→ 自家”
        segs = re.split(r"### 技法", b)[1:]
        checks += 1
        bare = [i + 1 for i, s in enumerate(segs) if "→ 自家" not in s]
        if bare:
            fails.append(f"{tag} 技法{bare}未写→自家改法")
        checks += 1
        if "与上轮撞车：否" not in b:
            fails.append(f"{tag} 未声明与上轮题材是否撞车")
        lines.append(f"  [{tag}] 技法{len(tech)}条 URL{len(urls)}条")
    # 当天必须有一条
    checks += 1
    today = datetime.date.today().strftime("%Y-%m-%d")
    if today not in text:
        fails.append(f"今天({today})没有阅读记录")
    for l in lines:
        print(l)
    return report(checks, fails)


def lyric_body(p):
    """只取“## 主歌/副歌/桥段/间奏”标题下的正文，跳过标题行、元信息行、改动记录。"""
    rows, on = [], False
    for ln in read(p).splitlines():
        s = ln.strip()
        if s.startswith("#"):
            on = bool(re.match(r"#+\s*(主歌|副歌|桥段|间奏|尾奏|预副歌)", s))
            continue
        if not on or not s or s.startswith("-"):
            continue
        if any(c in s for c in "：:（）()"):
            continue
        rows.append(s)
    return rows


def check_lyric(p):
    checks, fails = 0, []
    rows = lyric_body(p)
    if not rows:
        print("NOVEL|checks=1|pass=0|fail=1|FAIL 歌词正文为空:" + p)
        return 1
    # L1 单句字数 ≤12（对白/短句原则）
    checks += 1
    lo = [r for r in rows if len(r) > 12]
    print(f"  L1 行数={len(rows)} 超12字={len(lo)} 最长={max(len(r) for r in rows)}")
    if lo:
        fails.append("L1 有%d行超12字（例：%s）" % (len(lo), lo[0][:14]))
    # L2 重复钩子：连续2行以上句子块重复≥2次
    checks += 1
    dup = 0
    for i in range(len(rows) - 1):
        for j in range(i + 2, len(rows) - 1):
            if rows[i] == rows[j] and rows[i + 1] == rows[j + 1]:
                dup += 1
                break
    print(f"  L2 成对重复钩子={dup}（≥2 视为有记忆点）")
    if dup < 2:
        fails.append(f"L2 重复钩子仅{dup}处(<2)")
    # L3 具体实物密度（去重计数）
    checks += 1
    hit = sorted({t for t in THINGS for r in rows if t in r})
    print(f"  L3 实物词={len(hit)} {hit[:12]}")
    if len(hit) < 5:
        fails.append(f"L3 实物词仅{len(hit)}(<5)")
    # L4 数字/量词 ≥1
    checks += 1
    num = [r for r in rows if re.search(r"[一二三四五六七八九十百千万两0-9]", r)]
    print(f"  L4 带数字行={len(num)}")
    if not num:
        fails.append("L4 全篇无数字/量词")
    # L5 转折不给理由：歌词正文禁“因为/所以/于是/因此”
    checks += 1
    bad = [w for w in ["因为", "所以", "于是", "因此"] if any(w in r for r in rows)]
    print(f"  L5 因果连词={bad}")
    if bad:
        fails.append("L5 出现因果连词:" + ",".join(bad))
    # L6 抽象词占比（提示项，不判负）
    checks += 1
    ab = [w for w in ABSTRACT if any(w in r for r in rows)]
    print(f"  L6 抽象词={ab}")
    return report(checks, fails, extra=f"|file={os.path.basename(p)}")


def report(checks, fails, extra=""):
    p = checks - len(fails)
    print("NOVEL|checks=%d|pass=%d|fail=%d|%s%s" % (checks, p, len(fails), "PASS" if not fails else "FAIL", extra))
    for f in fails:
        print("  FAIL: " + f)
    return 0 if not fails else 2


def main():
    a = sys.argv[1:]
    if "--lyric" in a:
        return check_lyric(a[a.index("--lyric") + 1])
    return check_ledger()


if __name__ == "__main__":
    sys.exit(main())
