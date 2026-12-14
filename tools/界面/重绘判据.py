# 程序版本：v0.1 | 2026-12-14 | 新建：W1-W5 五条静态判据（双缓冲三旗/OnPaint 自刷/脏矩形/抖动密度/WM_ERASEBKGND）
# -*- coding: utf-8 -*-
"""重绘判据 v0.1 —— 第1类 dotnet/winforms 落地（2026-12-14）

判据全部是静态可扫的（扫 C# 源码，不依赖运行时）：
  W1 双缓冲三旗同现：SetStyle 里必须同时出现 UserPaint、OptimizedDoubleBuffer(或 DoubleBuffer)、AllPaintingInWmPaint
     （依据 ControlStyles 文档：DoubleBuffer 为 true 时应同时设 UserPaint 与 AllPaintingInWmPaint）
  W2 OnPaint / OnPaintBackground 内不得调用 Invalidate 或 Update（会自我重入、每帧翻倍）
  W3 无参 Invalidate() 占全部 Invalidate 的比例 ≤30%（优先脏矩形，少全窗重绘）
  W4 每千行 Invalidate 次数 ≤6（防抖：乱刷 = 白画）
  W5 自定义处理 WM_ERASEBKGND(0x0014) 时，AllPaintingInWmPaint 必须为真

用法：python 重绘判据.py [pet.cs 路径]
"""
import sys, os, re

DEFAULT = r"F:\Daodao\src\桌面分身\pet.cs"


def block(text, header_pat, span=1600):
    """粗取方法体：从 header 起到 span 字符，遇到成对的 { } 结束粗略截断"""
    m = re.search(header_pat, text)
    if not m:
        return ""
    i = text.find("{", m.end())
    if i < 0:
        return ""
    depth, j = 0, i
    while j < len(text) and j - i < span * 4:
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1
    return text[i:i + span]


def main():
    p = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    s = open(p, encoding="utf-8", errors="ignore").read()
    n_lines = s.count("\n") + 1

    setstyle = "\n".join(re.findall(r"SetStyle\s*\([^;]*;", s))
    has_user = "UserPaint" in setstyle
    has_buf = ("OptimizedDoubleBuffer" in setstyle) or ("ControlStyles.DoubleBuffer" in setstyle)
    has_all = "AllPaintingInWmPaint" in setstyle
    w1 = has_user and has_buf and has_all

    paint = block(s, r"protected\s+override\s+void\s+OnPaint(B|Background)?\s*\(")
    bad2 = len(re.findall(r"\bInvalidate\s*\(|\bUpdate\s*\(\s*\)", paint))
    w2 = bad2 == 0

    inv_all = len(re.findall(r"\bInvalidate\s*\(\s*\)", s))
    inv_arg = len(re.findall(r"\bInvalidate\s*\(\s*[^\)]", s))
    total = inv_all + inv_arg
    ratio = (inv_all / total * 100) if total else 0.0
    w3 = total == 0 or ratio <= 30

    per_k = total / (n_lines / 1000.0) if n_lines else 0
    w4 = per_k <= 6

    erase = len(re.findall(r"WM_ERASEBKGND|0x0014|0x14\b", s))
    w5 = erase == 0 or has_all

    print("文件 %s｜%d 行" % (p, n_lines))
    print("  SetStyle 段：UserPaint=%s Buffer=%s AllPaintingInWmPaint=%s" % (has_user, has_buf, has_all))
    print("  OnPaint 内 Invalidate/Update 次数=%d" % bad2)
    print("  无参 Invalidate=%d，有参=%d，无参占比=%.0f%%" % (inv_all, inv_arg, ratio))
    print("  每千行 Invalidate=%.2f 次" % per_k)

    checks = [
        ("W1 双缓冲三旗同现", w1),
        ("W2 OnPaint 内不自刷", w2),
        ("W3 无参 Invalidate 占比≤30%", w3),
        ("W4 每千行 Invalidate≤6", w4),
        ("W5 WM_ERASEBKGND 与 AllPainting 一致", w5),
    ]
    ok = sum(1 for _, v in checks if v)
    for name, v in checks:
        print(("PASS | " if v else "FAIL | ") + name)
    print("REDRAW|lines=%d|invall=%d|invarg=%d|ratio=%.0f|perK=%.2f|checks=%d|pass=%d|fail=%d|%s"
          % (n_lines, inv_all, inv_arg, ratio, per_k, len(checks), ok, len(checks) - ok,
             "PASS" if ok == len(checks) else "FAIL"))


if __name__ == "__main__":
    main()
