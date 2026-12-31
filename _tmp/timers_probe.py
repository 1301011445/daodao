# -*- coding: utf-8 -*-
"""临时探针：清点 pet.cs 里的计时器（局部/字段/线程池）与 Tick 委托结构。"""
import io, re, sys
sys.path.insert(0, r"F:\Daodao\tools\界面")
import importlib.util
spec = importlib.util.spec_from_file_location("xt", r"F:\Daodao\tools\界面\跨线程判据.py")
xt = importlib.util.module_from_spec(spec); spec.loader.exec_module(xt)

src = io.open(r"F:\Daodao\src\桌面分身\pet.cs", encoding="utf-8-sig").read()
s = xt.strip_cs(src)

# 1 字段声明
fields = []
for m in re.finditer(r"(?m)^[ \t]*(?:System\.Windows\.Forms\.)?Timer\s+(\w+)\s*;", s):
    fields.append((m.group(1), s.count("\n", 0, m.start()) + 1))
print("FIELDS:", fields)
for name, ln in fields:
    uses = len(re.findall(r"\b%s\b" % name, s))
    newc = len(re.findall(r"\b%s\s*=\s*new\b" % name, s))
    print("  field %-10s L%-5d refs=%d new=%d" % (name, ln, uses, newc))

# 2 局部 new Timer()
print("\nLOCALS:")
for m in re.finditer(r"(?m)^[ \t]*(?:System\.Windows\.Forms\.|System\.Threading\.)?Timer\s+(\w+)\s*=\s*new\s+([\w\.]*Timer)\s*\(", s):
    name, typ = m.group(1), m.group(2)
    ln = s.count("\n", 0, m.start()) + 1
    tail = s[m.end(): m.end() + 1600]
    tick = re.search(r"\b%s\s*\.\s*Tick\s*\+=\s*(new\s+EventHandler\s*\(|delegate)" % name, tail)
    # 取该局部到下一个 "\n        //" 或 1500 字符范围内
    seg = tail[:1600]
    print("  %-8s %-22s L%-5d Tick=%s Stop=%s Dispose=%s Start=%s" % (
        name, typ, ln, bool(tick), ("%s.Stop()" % name) in seg, ("%s.Dispose()" % name) in seg,
        ("%s.Start()" % name) in seg))

# 3 Threading.Timer
for m in re.finditer(r"new\s+System\.Threading\.Timer\s*\(([^)]*)\)", s):
    print("\nTHREADING:", s.count("\n", 0, m.start()) + 1, m.group(0)[:80])

# 4 new System.Windows.Forms.Timer() field assignments
for m in re.finditer(r"(\w+)\s*=\s*new\s+System\.Windows\.Forms\.Timer\s*\(", s):
    print("FIELD-NEW:", m.group(1), "L%d" % (s.count("\n", 0, m.start()) + 1))
