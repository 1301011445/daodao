# -*- coding: utf-8 -*-
r"""小说练笔判据 v1.6（第26条落地；v1.2 学《社戏》：W5b 缺席阈值 3→5、新增 W8 结尾落到实物；v1.3 学《祝福》：新增 W9 同一句原样复现 ≥3 段且首末相隔 ≥15 段；v1.4 2026-12-20 学《祝福》技法三：新增 W10 首尾感官成环——首段与末段至少共享一类感官（声/光/气候/气味/触重）当外框；v1.5 2026-12-20 应用 JEPA 专题：新增 W11 平凡解排除（复读稿/单段常数稿/空稿必须被判 FAIL，防塌缩）、W12 反慢特征刷分（分句去重≥0.80、段落去重≥0.85、汉字多样性≥0.20））；v1.6 2026-12-23 学《在酒楼上》：新增 W13 看客段不许下判词——段落含对白或他人动作标记（围/看/望/探/站住/停/路过/有人/众人/街坊/问/笑/摇头/凑/回头）时，段内不得出现评语词（冷漠/世态炎凉/人情冷暖/可怜/愚昧/麻木/可悲/势利/刻薄/尖刻/可笑/鄙夷/不屑/嘲讽/讥笑/讥讽/同情/悲凉/苍凉/看客/围观/看热闹，阈值 0 处）；v1.7 2026-12-31 学《迟桂花》并落地 12-25 候选 W14：核心意象段不得出现心理直说词（意象段=含 --image 的段落；心理直说词=喜欢/舍不得/难过/想念/心疼/伤心/高兴/开心/害怕/担心/盼望/希望/委屈/心酸/牵挂/记挂/思念/难受/失落/期待/惦记，阈值 0 处；附 verify_w14 自检：带词样本必报 FAIL、去掉必不报））
用法：
  python -X utf8 小说练笔判据.py --file F:\Daodao\小说\练笔\2026-12-07_铁掌.md --image 铁掌
末行：NOVELW|checks=n|pass=n|fail=n|PASS|FAIL
口径来源：第25条读《月牙儿》学到的四条（意象骨架/实物账本/对白≤12字以动作代答/转折不给理由）
"""
import sys, re, os, io, contextlib

THINGS = ["锥子", "铁掌", "铁盒", "帆布", "麻线", "钉子", "锤", "马扎", "木板", "硬币",
          "烟盒", "红薯", "炉", "玻璃柜", "布鞋", "球鞋", "砂轮", "链条", "书包", "伞",
          "碗", "车", "灯", "窗", "桌", "门", "墙", "瓦", "票", "钱", "鞋", "雨"]
CAUSAL = ["因为", "所以", "于是", "因此", "由于"]
MUTE = ["没动", "没出声", "没说话", "没抬头", "没答", "没接", "没吭声", "一声不出"]
# W13 看客段不许下判词（学《在酒楼上》：旁人之口只报事，作者不代下评语）
ONLOOK = ["围", "看", "望", "探", "站住", "停", "路过", "有人", "众人", "街坊", "问", "笑", "摇头", "凑", "回头"]
JUDGE_W = ["冷漠", "世态炎凉", "人情冷暖", "可怜", "愚昧", "麻木", "可悲", "势利", "刻薄", "尖刻",
           "可笑", "鄙夷", "不屑", "嘲讽", "讥笑", "讥讽", "同情", "悲凉", "苍凉", "看客", "围观", "看热闹"]
# W14 核心意象段不得出现心理直说词（12-25 记候选，12-31 学《迟桂花》「欲情也净化了」靠一句反问不靠直说而落地）
PSY_W = ["喜欢", "舍不得", "难过", "想念", "心疼", "伤心", "高兴", "开心", "害怕", "担心",
         "盼望", "希望", "委屈", "心酸", "牵挂", "记挂", "思念", "难受", "失落", "期待", "惦记"]


def body(p):
    rows = []
    for ln in open(p, encoding="utf-8"):
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        rows.append(s)
    return rows


def judge(rows, image, gate=True):
    """跑 W1–W10（+W11/W12）；返回 (checks, fails)。rows 为空时也安全。"""
    text = "\n".join(rows)
    checks, fails = 0, []

    # 1 字数（汉字计）
    checks += 1
    n = len(re.findall(r"[\u4e00-\u9fa5]", text))
    print(f"  W1 汉字={n}（≥1200）")
    if n < 1200:
        fails.append(f"W1 字数 {n} < 1200")

    # 2 段落数 + 平均段长（防"一句一段"刷行数）
    checks += 1
    avg = (n / len(rows)) if rows else 0
    print(f"  W2 段落={len(rows)}（8–60）平均段长={avg:.0f}字（20–120）")
    if not 8 <= len(rows) <= 60:
        fails.append(f"W2 段落 {len(rows)} 越界")
    elif not 20 <= avg <= 120:
        fails.append(f"W2 平均段长 {avg:.0f} 字越界")

    # 3 对白单句 ≤12 字
    checks += 1
    lines = re.findall(r"[“\"]([^”\"]{1,60})[”\"]", text)
    long = [l for l in lines if len(re.findall(r"[\u4e00-\u9fa5]", l)) > 12]
    print(f"  W3 对白={len(lines)} 超12字={len(long)} 最长={max([len(x) for x in lines], default=0)}")
    if long:
        fails.append(f"W3 有{len(long)}句对白超12字（例：{long[0][:14]}）")

    # 4 具体实物 ≥8 种
    checks += 1
    hit = sorted({t for t in THINGS if t in text})
    print(f"  W4 实物词={len(hit)} {hit}")
    if len(hit) < 8:
        fails.append(f"W4 实物词仅{len(hit)}（<8）")

    # 5 核心意象复现 ≥3 次，且最痛段缺席一次
    checks += 1
    cnt = text.count(image) if image else 0
    print(f"  W5 意象「{image}」出现={cnt} 次（≥3）")
    if image and cnt < 3:
        fails.append(f"W5 意象「{image}」只出现 {cnt} 次")
    checks += 1
    mute_rows = [r for r in rows if any(m in r for m in MUTE)]
    absent = [r for r in mute_rows if image and image not in r]
    print(f"  W6 以动作代答段={len(mute_rows)} 其中意象缺席={len(absent)}")
    if not mute_rows:
        fails.append("W6 没有'以动作代答'（没动/没出声/没抬头…）")
    elif not absent:
        fails.append("W6 最痛段没有让意象缺席")

    # 2b 必须有 ≤6 字独立成段（答句/判词，学《断魂枪》"不传?"）
    checks += 1
    short_rows = [r for r in rows if len(re.findall(r"[\u4e00-\u9fa5]", r)) <= 6]
    print(f"  W2b 短段(≤6字)={len(short_rows)}（≥1）")
    if not short_rows:
        fails.append("W2b 没有 ≤6 字的独立成段答句，缺停顿感")

    # 5b 意象连续缺席（学《断魂枪》：最热闹处连缺 9 段）
    checks += 1
    gap = 0; best = 0
    for r in rows:
        gap = 0 if (image and image in r) else gap + 1
        best = max(best, gap)
    print(f"  W5b 意象最长连续缺席段={best}（≥5）")
    if image and best < 5:
        fails.append(f"W5b 意象最长连续缺席仅 {best} 段（<5），没有让意象退场")

    # 3b 对白 ≤12 字占比 ≥70%，且至少 1 句（学《断魂枪》77%）
    checks += 1
    if not lines:
        print("  W3b 对白=0（需 ≥1 句）")
        fails.append("W3b 全篇零对白")
    else:
        ratio = (len(lines) - len(long)) / len(lines)
        print(f"  W3b 短对白占比={ratio:.0%}（≥70%）")
        if ratio < 0.70:
            fails.append(f"W3b 短对白占比 {ratio:.0%} < 70%")

    # 4b 实物密度：每 300 字至少 1 件（学《断魂枪》每 250 字 1 件）
    checks += 1
    occ = sum(text.count(t) for t in THINGS)
    need = max(1, -(-n // 300))
    print(f"  W4b 实物出现={occ} 次 需≥{need}（每300字1件）")
    if occ < need:
        fails.append(f"W4b 实物密度不足（{occ}<{need}）")

    # 7 因果连词 ≤2
    checks += 1
    cw = [(w, text.count(w)) for w in CAUSAL if w in text]
    print(f"  W7 因果连词={cw}")
    if sum(c for _, c in cw) > 2:
        fails.append("W7 因果连词过多（>2）")

    # 8 结尾落到实物上，不落到情绪词上（学《社戏》结尾"再没有吃到那夜似的好豆…也没有看到那夜似的好戏"）
    checks += 1
    THINGS2 = THINGS + ["豆", "虾", "船", "茶", "糖", "绳", "剪", "针", "布", "面", "米", "菜", "盐", "油",
                        "纸", "笔", "本", "钟", "表", "锅", "勺", "筷", "缸", "桶", "篮", "筐", "柴", "火",
                        "灰", "土", "石", "粉笔", "布衫", "顶针", "缝纫机", "机头"]
    EMOT = ["怀念", "想念", "难忘", "眷恋", "思念", "回忆", "惆怅", "伤感"]
    last = rows[-1] if rows else ""
    hit2 = [t for t in THINGS2 if t in last]
    emo = [w for w in EMOT if w in last]
    print(f"  W8 结尾段实物={hit2[:4]} 情绪词={emo}")
    if not hit2:
        fails.append("W8 结尾段没有落到实物上")
    if emo:
        fails.append(f"W8 结尾段出现情绪词 {emo}")

    # 9 同一句原样复现 ≥3 段且首末相隔 ≥15 段（学《祝福》四婶"你放着罢"三遍）
    checks += 1
    seg = re.compile(r"[，。！？；：、,.!?;:\s\u201c\u201d\"\u2026（）()]+")
    rep = {}
    for idx, r in enumerate(rows):
        for cl in seg.split(r):
            if len(re.findall(r"[\u4e00-\u9fa5]", cl)) >= 4:
                rep.setdefault(cl, set()).add(idx)
    hits = [(cl, sorted(v)) for cl, v in rep.items() if len(v) >= 3]
    good = [h for h in hits if h[1][-1] - h[1][0] >= 15]
    if good:
        b = max(good, key=lambda h: h[1][-1] - h[1][0])
        print(f"  W9 复现句「{b[0]}」{len(b[1])}段 首末相隔={b[1][-1]-b[1][0]}段（≥3段、≥15段）")
    else:
        if hits:
            b = max(hits, key=lambda h: h[1][-1] - h[1][0])
            print(f"  W9 复现句最多「{b[0]}」{len(b[1])}段 相隔{b[1][-1]-b[1][0]}段（需≥3段且相隔≥15段）")
        else:
            print("  W9 无 ≥4 字原样复现 3 段的句子")
        fails.append("W9 没有同一句原样复现≥3段且首末相隔≥15段")

    # 10 首尾感官成环（学《祝福》：爆竹/火药香开篇 → 鞭炮/浓云/雪花收尾，用节庆声光做外框）
    checks += 1
    SENSE = {"声": "响声叫唱敲啪嘣沙噪闹铃喇叭", "光": "灯亮光影火烛焰", "气候": "风雨雪霜雾雷云月日头太阳冰冷暖", "气味": "香味烟酒药", "触重": "重轻硬软湿干"}
    _cats = lambda row: {k for k, ws in SENSE.items() if any(w in row for w in ws)}
    c_first = _cats(rows[0]) if rows else set(); c_last = _cats(rows[-1]) if rows else set()
    shared = sorted(c_first & c_last)
    print("  W10 首段感官=%s 末段感官=%s 成环=%s" % (sorted(c_first), sorted(c_last), shared))
    if not shared:
        fails.append("W10 首尾没有共享同一类感官（声/光/气候/气味/触重），缺外框")


    # 11 平凡解排除（JEPA 应用：防表征塌缩——把一切映成常数的平凡解必须判 FAIL）
    if gate:
        checks += 1
        def _flat(rs):
            n_ = len(re.findall(r"[\u4e00-\u9fa5]", "\n".join(rs)))
            return n_
        # v1 复读稿：重复首段凑够 1200 汉字；v2 单段常数稿：全篇只有 1 段；v3 空稿
        base = rows[0] if rows else "他没有说话，只是站着。"
        rep_rs = [base] * max(30, -(-1200 // max(1, len(re.findall(r"[\u4e00-\u9fa5]", base)))))
        const_rs = ["\n".join(rows)] if rows else ["空"]
        variants = [("复读稿", rep_rs), ("单段常数稿", const_rs), ("空稿", [])]
        leak = []
        for nm, vr in variants:
            with contextlib.redirect_stdout(io.StringIO()):
                _, vf = judge(vr, image, gate=False)
            if not vf:
                leak.append(nm)
        print("  W11 平凡解排除 复读稿/单段常数稿/空稿 → 漏放=%s（须 0）" % (leak or "无"))
        if leak:
            fails.append("W11 平凡解未被判 FAIL：%s（判据形同虚设）" % "、".join(leak))

        # 12 反慢特征刷分（JEPA 应用：别只守最易预测的慢指标，字数/段数/词频可被复读灌水）
        checks += 1
        cls = [c for r in rows for c in seg.split(r) if len(re.findall(r"[\u4e00-\u9fa5]", c)) >= 4]
        cu = len(set(cls)) / len(cls) if cls else 0.0
        ru = len(set(rows)) / len(rows) if rows else 0.0
        hz = len(set(re.findall(r"[\u4e00-\u9fa5]", text))) / n if n else 0.0
        print("  W12 反刷分 分句去重=%.2f（≥0.80）段落去重=%.2f（≥0.85）汉字多样性=%.2f（≥0.20）" % (cu, ru, hz))
        if cu < 0.80:
            fails.append("W12 分句去重 %.2f < 0.80（疑似复读灌水）" % cu)
        if ru < 0.85:
            fails.append("W12 段落去重 %.2f < 0.85（疑似整段重复）" % ru)
        if hz < 0.20:
            fails.append("W12 汉字多样性 %.2f < 0.20（词汇过窄）" % hz)

    # 13 看客段不许下判词（学《在酒楼上》A：旁人之口只报事「可惜顺姑没有福气戴这剪绒花了」，作者不代下评语）
    checks += 1
    look_rows = [i for i, r in enumerate(rows) if any(w in r for w in ONLOOK) or "“" in r or '"' in r]
    bad = []
    for i in look_rows:
        hitw = [w for w in JUDGE_W if w in rows[i]]
        if hitw:
            bad.append((i + 1, hitw, rows[i][:18]))
    print("  W13 看客段=%d（含对白/动作）含判词=%d 处（须 0）" % (len(look_rows), len(bad)))
    if bad:
        i0, w0, s0 = bad[0]
        fails.append("W13 看客段出现判词 %s（第%d段：%s…）共%d处" % ("、".join(w0), i0, s0, len(bad)))

    # 14 核心意象段不得出现心理直说词（v1.7 学《迟桂花》：情绪只准落在动作、对白、实物上）
    checks += 1
    psy_rows = [i for i, r in enumerate(rows) if image and image in r]
    psy_bad = []
    for i in psy_rows:
        hw = [w for w in PSY_W if w in rows[i]]
        if hw:
            psy_bad.append((i + 1, hw, rows[i][:18]))
    print("  W14 意象段=%d（含「%s」）带心理直说词=%d 处（须 0）" % (len(psy_rows), image or "—", len(psy_bad)))
    if psy_bad:
        i0, w0, s0 = psy_bad[0]
        fails.append("W14 意象段出现心理直说词 %s（第%d段：%s…）共%d处" % ("、".join(w0), i0, s0, len(psy_bad)))
    return checks, fails


def verify_gate():
    """自检：判据必须能拒绝三种平凡稿（true=通过自检）"""
    for rs in ([], ["没有。"], ["灯亮了。" ] * 80):
        with contextlib.redirect_stdout(io.StringIO()):
            _, f = judge(rs, "", gate=False)
        if not f:
            return False
    return True


def verify_w14():
    """自检：意象段带心理直说词必须报 W14 FAIL，去掉该词必须不报（true=通过自检）"""
    clean = ["院墙边那棵树的桂花开了。"] + ["石阶上落了一层薄薄的花瓣，阿婆把竹竿靠回墙边。"] * 6
    dirty = list(clean)
    dirty[0] = "院墙边那棵树的桂花开了，阿婆心里高兴得很。"
    with contextlib.redirect_stdout(io.StringIO()):
        _, f_clean = judge(clean, "桂花", gate=False)
        _, f_dirty = judge(dirty, "桂花", gate=False)
    return (not any(x.startswith("W14") for x in f_clean)) and any(x.startswith("W14") for x in f_dirty)


def main():
    a = sys.argv[1:]
    if "--file" not in a:
        print("NOVELW|checks=1|pass=0|fail=1|FAIL 缺 --file")
        return 1
    p = a[a.index("--file") + 1]
    image = a[a.index("--image") + 1] if "--image" in a else ""
    if not os.path.exists(p):
        print("NOVELW|checks=1|pass=0|fail=1|FAIL 文件不存在")
        return 1
    if not verify_gate():
        print("NOVELW|checks=1|pass=0|fail=1|FAIL 判据自身放过平凡稿，拒绝计分")
        return 1
    if not verify_w14():
        print("NOVELW|checks=1|pass=0|fail=1|FAIL W14 自检未通过（带心理直说词的意象段未报 FAIL），拒绝计分")
        return 1
    rows = body(p)
    checks, fails = judge(rows, image)
    print("NOVELW|checks=%d|pass=%d|fail=%d|%s" %
          (checks, checks - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    for f in fails:
        print("  FAIL: " + f)
    return 0 if not fails else 2


if __name__ == "__main__":
    sys.exit(main())
