# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-25 | 第45类：中文 TTS 文本归一化判据（数字/单位/百分号/温度/分数/日期）
"""TTS 文本归一化判据（第45类）

用法：
    python tts文本归一判据.py                 # 只测内置样例，读 F:\\Daodao\\voice.py
    python tts文本归一判据.py --voice <file>  # 测指定 voice.py
    python tts文本归一判据.py --corpus        # 顺带扫描 我说的话.txt / 知识库.txt 里会被改写的行数

判据（每条对应一个真实会读错的写法）：
  T1 年份/日期：2026年→二零二六年；2026-12-25→二零二六年十二月二十五日
  T2 小数/百分数：6.9元→六点九元；85%→百分之八十五
  T3 温度/负数：-5℃→零下五摄氏度；2.5℃→二点五摄氏度
  T4 分数/范围：3/4→四分之三；170-200秒→一百七十到二百秒
  T5 加号/单位/整数：3+证书→三加证书；2.5km→二点五公里；120题46页→一百二十题四十六页
  T6 保真与兜底：PDF/APP/A版不被改写；混合样例归一后不残留 ASCII 数字、% 或 ℃
末行：TTSTN|checks=6|pass=N|fail=N|PASS/FAIL
"""
import argparse
import importlib.util
import os
import re
import sys


def load_voice(path):
    spec = importlib.util.spec_from_file_location("dao_voice_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default=r"F:\Daodao\voice.py")
    ap.add_argument("--corpus", action="store_true")
    args = ap.parse_args()

    mod = load_voice(args.voice)
    fn = getattr(mod, "normalize_for_tts", None)

    cases = {
        "T1": [
            ("2026年", "二零二六年"),
            ("2026-12-25", "二零二六年十二月二十五日"),
        ],
        "T2": [
            ("9.9元", "九点九元"),
            ("85%", "百分之八十五"),
        ],
        "T3": [
            ("-5℃", "零下五摄氏度"),
            ("2.5℃", "二点五摄氏度"),
        ],
        "T4": [
            ("3/4", "四分之三"),
            ("170-200秒", "一百七十到二百秒"),
        ],
        "T5": [
            ("3+证书", "三加证书"),
            ("2.5km", "二点五公里"),
            ("120题46页", "一百二十题四十六页"),
        ],
    }
    mixed = "2026年12月25日18:30，6.9元的PDF有85%好评，3+证书班平均提升2.5km，气温-5℃，押3/4题，共170-200秒，A版。"
    expected_mixed = "二零二六年十二月二十五日十八点三十分，六点九元的PDF有百分之八十五好评，三加证书班平均提升二点五公里，气温零下五摄氏度，押四分之三题，共一百七十到二百秒，A版。"

    passed = 0
    failed = 0
    details = []
    for code, pairs in cases.items():
        ok = True
        vals = []
        for src, want in pairs:
            got = fn(src) if fn else "<NO normalize_for_tts>"
            hit = got == want
            ok = ok and hit
            vals.append("%s→%s%s" % (src, got, "" if hit else "≠" + want))
        passed += 1 if ok else 0
        failed += 0 if ok else 1
        details.append((code, ok, "; ".join(vals)))

    # T6：英文/字母保真 + 混合样例完全归一
    if fn:
        got_mixed = fn(mixed)
        keep = fn("PDF、APP、A版、WiFi")
        ok6 = (got_mixed == expected_mixed and keep == "PDF、APP、A版、WiFi"
               and not re.search(r"[0-9%％℃]", got_mixed))
        val6 = "mixed=%r keep=%r" % (got_mixed, keep)
    else:
        ok6 = False
        val6 = "NO normalize_for_tts"
    passed += 1 if ok6 else 0
    failed += 0 if ok6 else 1
    details.append(("T6", ok6, val6))

    print("voice=%s" % args.voice)
    for code, ok, val in details:
        print("%s %s %s" % (code, "PASS" if ok else "FAIL", val))

    if args.corpus and fn:
        for p in (r"F:\Daodao\我说的话.txt", r"F:\Daodao\知识库.txt"):
            if not os.path.exists(p):
                continue
            changed = 0
            total = 0
            samples = []
            with open(p, "r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    s = line.strip()
                    if not s:
                        continue
                    total += 1
                    out = fn(s)
                    if out != s:
                        changed += 1
                        if len(samples) < 3:
                            samples.append("%s → %s" % (s, out))
            print("CORPUS %s changed=%d/%d" % (os.path.basename(p), changed, total))
            for x in samples:
                print("  " + x)

    result = "PASS" if failed == 0 else "FAIL"
    print("TTSTN|checks=%d|pass=%d|fail=%d|%s" % (len(details), passed, failed, result))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())