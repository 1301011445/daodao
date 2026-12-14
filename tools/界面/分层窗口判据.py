# 程序版本：v0.3 | 2026-12-14 | L3/L6 允许守卫前记日志的块写法；L7 失败上限 12 并降级
# -*- coding: utf-8 -*-
"""分层窗口判据（第1类 微软 dotnet/winforms · 五轮）

为什么要有这把尺子：Q-004「形象在桌面上看不见」查了几天，最后靠 alpha_ulw.log 里
一行 err=87/183 才定位。err=87 的成因不是单一的，官方文档 + 四个论坛案例收敛成 7 条契约，
任何一条破了都会静默失败（窗口整块透明，程序不报错）。这里把 7 条变成能跑的判据。

判据（全部静态扫 pet.cs，不启动程序）：
  L1 WS_EX_LAYERED：alphaLayer 模式下创建参数里必须有 0x00080000
  L2 混合函数：BLENDFUNCTION.AlphaFmt 必须 =1(AC_SRC_ALPHA)，dwFlags 必须是 ULW_ALPHA(2)
  L3 尺寸同源：SIZE 与 DIB 用同一对 (w,h)，且 DIB 创建失败要提前 return（w/h=0 不硬调）
  L4 预乘：LockBits 的像素格式必须是 32bppPArgb（非预乘会让边缘发白/发黑）
  L5 句柄配对：GetDC↔ReleaseDC、SelectObject 必须还原旧位图、UnlockBits 在 finally
  L6 可诊断：失败日志必须同时含 err、size、资源绝对路径、实际 rect（Q-004 硬要求）
  L7 失败不静默：失败计数上限之后必须有降级/提示，不许记满 3 次就彻底闭嘴

用法：python 分层窗口判据.py [pet.cs 路径]
末行：LWIN|checks=7|pass=N|fail=N|PASS|FAIL
"""
import io
import os
import re
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else r"F:\Daodao\src\桌面分身\pet.cs"

try:
    txt = io.open(SRC, encoding="utf-8", errors="ignore").read()
except Exception as e:
    print("FAIL | L0 读源码 | %s" % e)
    print("LWIN|checks=7|pass=0|fail=7|FAIL")
    sys.exit(1)

res = []


def chk(name, ok, detail):
    res.append((name, ok, detail))


# ---------- L1 WS_EX_LAYERED ----------
m = re.search(r"if\s*\(\s*alphaLayer\s*\)\s*cp\.ExStyle\s*\|=\s*0x0*80000", txt)
chk("L1 WS_EX_LAYERED", bool(m), "alphaLayer 时 ExStyle|=0x80000" if m else "没找到 ExStyle|=0x80000")

# ---------- L2 混合函数 ----------
m_fmt = re.search(r"AlphaFmt\s*=\s*1\s*;", txt)
m_flags = re.search(r"UpdateLayeredWindow\([^;]*?,\s*2\s*\)\s*;", txt, re.S)
chk("L2 混合函数", bool(m_fmt and m_flags),
    "AlphaFmt=1(AC_SRC_ALPHA) + dwFlags=2(ULW_ALPHA)" if (m_fmt and m_flags)
    else "缺 AlphaFmt=1 或 dwFlags 不是 2")

# ---------- L3 尺寸同源 ----------
m_sz = re.search(r"ASize\s+sz\s*=\s*new\s+ASize\(\s*w\s*,\s*h\s*\)", txt)
m_dib = re.search(r"bi\.biWidth\s*=\s*w\s*;\s*bi\.biHeight\s*=\s*-h", txt)
m_guard = re.search(r"if\s*\(\s*alphaDib\s*==\s*IntPtr\.Zero\s*\|\|\s*alphaDibBits\s*==\s*IntPtr\.Zero\s*\)\s*\{?[\s\S]{0,1500}?return\s*;", txt)
chk("L3 尺寸同源", bool(m_sz and m_dib and m_guard),
    "SIZE=(w,h) / DIB=(w,-h) / 建失败即 return" if (m_sz and m_dib and m_guard)
    else "sz=%s dib=%s guard=%s" % (bool(m_sz), bool(m_dib), bool(m_guard)))

# ---------- L4 预乘 ----------
m_pa = re.search(r"Format32bppPArgb", txt)
chk("L4 预乘格式", bool(m_pa), "LockBits 用 Format32bppPArgb" if m_pa else "没找到 Format32bppPArgb（可能用了非预乘 ARGB）")

# ---------- L5 句柄配对 ----------
has_dc = "ReleaseDC(IntPtr.Zero, screenDc)" in txt
has_sel = re.search(r"IntPtr\s+oldBmp\s*=\s*SelectObject\([^)]*\)", txt) and "SelectObject(alphaMemDc, oldBmp)" in txt
has_unlock = len(re.findall(r"finally\s*\{\s*alphaBuf\.UnlockBits", txt)) >= 1
chk("L5 句柄配对", bool(has_dc and has_sel and has_unlock),
    "ReleaseDC=%s SelectObject还原=%s UnlockBits(finally)=%s" % (has_dc, bool(has_sel), has_unlock))

# ---------- L6 可诊断 ----------
m_log = re.search(r'alpha_ulw\.log', txt)
m_err = re.search(r'"\s*FAIL err="\s*\+\s*(Marshal\.GetLastWin32Error\(\)|[A-Za-z_][A-Za-z0-9_]*)', txt)
m_size = re.search(r'"\s*size="\s*\+\s*w\s*\+\s*"x"\s*\+\s*h', txt)
# 资源绝对路径：日志行里要出现与形象资源相关的绝对路径变量（_bundle / assets / 绝对盘符）
m_path = re.search(r'(FAIL[^"]*"\s*\+\s*[A-Za-z_][A-Za-z0-9_]*Path)|(Path\s*\+\s*"\s*FAIL)|(\+\s*srcPath)', txt)
# 实际 rect：日志里要有窗口矩形（Location/rect/Left/Top 级别的东西）
m_rect = re.search(r'(FAIL[^"]*"\s*\+\s*[^;]*?(Location|rect|Left|Top|Bounds))', txt, re.I)
chk("L6 可诊断", bool(m_log and m_err and m_size and m_path and m_rect),
    "log=%s err=%s size=%s 资源路径=%s rect=%s" % (bool(m_log), bool(m_err), bool(m_size), bool(m_path), bool(m_rect)))

# ---------- L7 失败不静默 ----------
capped = re.findall(r"alphaFailN\s*<\s*(\d+)", txt)
has_fallback = re.search(r"(alphaLayer\s*=\s*false)|(降级)|(Fallback)", txt) is not None
chk("L7 失败不静默", has_fallback,
    ("失败上限=%s，有降级路径" % (capped[0] if capped else "无")) if has_fallback
    else "失败上限=%s，但没有降级/提示（记满就彻底闭嘴）" % (capped[0] if capped else "无"))

for name, ok, detail in res:
    print("%s | %s | %s" % ("PASS" if ok else "FAIL", name, detail))

p = sum(1 for _, ok, _ in res if ok)
f = len(res) - p
print("LWIN|checks=%d|pass=%d|fail=%d|%s" % (len(res), p, f, "PASS" if f == 0 else "FAIL"))
sys.exit(0 if f == 0 else 1)
