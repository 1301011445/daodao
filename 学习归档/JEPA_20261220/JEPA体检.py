# -*- coding: utf-8 -*-
"""JEPA 学习笔记体检：逐条核对笔记是否把 8 个必答项写实、写全、写有来源。
用法：python JEPA体检.py  →  JEPA|checks=N|pass=N|fail=0|PASS
"""
import io, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
NOTE = os.path.join(HERE, "JEPA_学习笔记_20261220.md")
txt = io.open(NOTE, encoding="utf-8").read()

checks = []
def chk(name, cond, extra=""):
    checks.append((name, bool(cond), extra))

# A 基础完整性
chk("A1 全名与读音", "Joint-Embedding Predictive Architecture" in txt and "yepa" in txt)
chk("A2 非生成式定性", ("非生成式" in txt) and ("不重建" in txt or "不管像素" in txt or "没有解码器" in txt))
chk("A3 字数≥3000", len(re.sub(r"\s", "", txt)) >= 3000, "chars=%d" % len(re.sub(r"\s", "", txt)))
# B 架构三件套
chk("B1 上下文编码器", "context encoder" in txt and "f_\\theta" in txt)
chk("B2 EMA 目标编码器", "EMA" in txt and "0.996" in txt)
chk("B3 预测器", "predictor" in txt and "g_\\phi" in txt)
chk("B4 损失公式与 stop-grad", "\\mathcal{L}" in txt and "stop-grad" in txt)
chk("B5 掩码策略", "0.85" in txt and "0.15" in txt and "90%" in txt)
# C 谱系与数字（按检索原文）
chk("C1 I-JEPA 2023", "I-JEPA" in txt and "2301.08243" in txt and "16 张 A100" in txt)
chk("C2 V-JEPA 2 2025", "V-JEPA 2" in txt and "2506.09985" in txt and "1,000,000" in txt and "77.3" in txt and "39.7" in txt)
chk("C3 V-JEPA 2 机器人", "V-JEPA 2-AC" in txt and "62 小时" in txt and "Droid" in txt and "Franka" in txt)
chk("C4 V-JEPA 2.1 2026", "V-JEPA 2.1" in txt and "2603.14482" in txt and "7.71" in txt and "40.8" in txt and "+20%" in txt)
chk("C5 变体", all(k in txt for k in ["C-JEPA", "LLM-JEPA", "VL-JEPA"]))
# D 证据与反面
chk("D1 不重建像素有实证", "2605.15618" in txt and "46.1%" in txt and "2.7%" in txt)
chk("D2 塌缩与正则难调", "Critiques of World Models" in txt and "2507.05169" in txt and "Proposition 1" in txt)
chk("D3 慢特征陷阱", "2211.10831" in txt and "慢特征" in txt and "云朵" in txt)
chk("D4 不确定性/变分", "2601.14354" in txt and "确定性" in txt)
chk("D5 路线之争未定论", "36氪" in txt or "36kr" in txt)
chk("D6 未核实条目明示", "未独立核实" in txt)
# E 对「道」的启示与边界
sec6 = txt.split("## 六、对「道」的启发")[1].split("## 七、")[0]
chk("E1 可落地≥4条", len(re.findall(r"^\d+\. ", sec6, flags=re.M)) >= 4)
chk("E2 明确不落地", "不落地" in txt and "无 GPU" in txt)
chk("E3 反平庸解/反刷分", "平凡解" in txt and "反刷分" in txt)
# F 来源
urls = sorted(set(re.findall(r"https?://[^\s）)（]+", txt)))
chk("F1 来源≥12", len(urls) >= 12, "urls=%d" % len(urls))
chk("F2 权威来源齐", any("openreview" in u for u in urls) and any("arxiv.org" in u for u in urls))
chk("F3 无虚构本地路径引用", "/home/user" not in txt and "F:\\" not in txt)

ok = sum(1 for _, c, _ in checks if c)
print("NOTE=%s" % NOTE)
for n, c, e in checks:
    print("  %s %-22s %s" % ("PASS" if c else "FAIL", n, e))
print("JEPA|checks=%d|pass=%d|fail=%d|%s" % (len(checks), ok, len(checks) - ok, "PASS" if ok == len(checks) else "FAIL"))
sys.exit(0 if ok == len(checks) else 1)