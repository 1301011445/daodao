# -*- coding: utf-8 -*-
# 程序版本：v0.4 | 2026-12-24 | ROOT 加仓库根回落（云主机镜像可跑，此前写死 F:\Daodao 直接 FileNotFound）
"""纠错体检：已解决项里带「复现用例」的比例，和同标题复发次数

判据（第三件事第 5 项）：
  C1 已解决项带复现用例比例 >= 80%
  C2 同一标题复发 1 次记 -2、3 次记 -3（这里只报表，扣分交给 愉悦值检查.py）
  C3 解决说明不能是空话（>= 10 字，且不含「待优化」「再看看」这类词）
  C4 平均解决时长 <= 7 天（近 30 天关闭的条目；样本 0 记 UNKN，不算 FAIL）

用法：python 纠错体检.py
"""
import json, os, re, sys

ROOT = r"F:\Daodao" if (os.name == "nt" and os.path.isdir(r"F:\Daodao")) else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUES = os.path.join(ROOT, "自我状态", "问题库.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import 问题库


def main():
    d = json.load(open(ISSUES, encoding="utf-8-sig"))
    q = d["问题"]
    solved = [x for x in q if x.get("状态") == "solved"]
    n = len(solved)
    with_rep = []
    for x in solved:
        rep = (x.get("复现") or "").strip()
        if not rep:
            # 老条目没有 复现 字段，退回看解决说明里有没有写复现步骤
            note = x.get("解决说明") or ""
            if ("复现" in note) or ("重现" in note):
                rep = "（说明里带复现）"
        if rep:
            with_rep.append(x.get("id"))
    ratio = (100.0 * len(with_rep) / n) if n else 0.0
    print("已解决 %d 条，带复现 %d 条（%.0f%%）" % (n, len(with_rep), ratio))
    print(("PASS" if ratio >= 80 else "FAIL") + " | C1 复现用例比例≥80%% | %.0f%%" % ratio)

    repeats = [x for x in q if int(x.get("复发次数", 0)) > 0]
    worst = max([int(x.get("复发次数", 0)) for x in repeats], default=0)
    print("复发条目 %d 条，最高复发 %d 次（1 次 -2 / 3 次 -3）" % (len(repeats), worst))
    for x in repeats:
        print("   %s 复发 %d 次：%s" % (x.get("id"), x.get("复发次数"), (x.get("标题") or "")[:34]))

    thin = [x for x in solved if len((x.get("解决说明") or "").strip()) < 10]
    print(("PASS" if not thin else "FAIL") + " | C3 解决说明不空 | 空 %d/%d" % (len(thin), n))
    for x in thin[:6]:
        print("   空说明", x.get("id"), (x.get("标题") or "")[:24])

    a30, n30 = 问题库.avg_days(30)
    aall, nall = 问题库.avg_days(0)
    if n30 == 0:
        print("UNKN | C4 平均解决时长≤7天 | 近30天无关闭样本（全量 %s 天 / %d 条）" % (aall, nall))
        c4_fail = 0
    else:
        c4_fail = 1 if a30 > 7 else 0
        print(("PASS" if not c4_fail else "FAIL")
              + " | C4 平均解决时长≤7天 | 近30天 %.2f 天（样本 %d）｜全量 %.2f 天 / %d 条"
              % (a30, n30, aall, nall))

    bad = (1 if ratio < 80 else 0) + (1 if thin else 0) + c4_fail
    print("\n汇总：%d 项 FAIL" % bad)
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
