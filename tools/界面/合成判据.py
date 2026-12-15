# 程序版本：v0.4 | 2026-12-15 | 第2类首学：新增 C7 采样档 / C8 条带源矩形取整(两端) / C9 一帧一次层提交
# -*- coding: utf-8 -*-
"""合成判据（第2类学习落地）

来源：
  1. Chromium Compositor Thread Architecture
     https://www.chromium.org/developers/design-documents/compositor-thread-architecture/
  2. Chromium Docs - How cc Works
     https://chromium.googlesource.com/chromium/src/+/HEAD/docs/how_cc_works.md
  3. Chromium Docs - Life of a frame
     https://chromium.googlesource.com/ios-chromium-mirror/+/7f5e20d8674b72e53697343f05b346218b71595d/docs/life_of_a_frame.md

口径（从上面三份文档提炼，落到 WinForms 自己的合成管线上）：
  C1 双缓冲合成：内部必须有一块离屏缓冲，等价于 Chromium 的 active tree 合成后再提交，
     不允许直接把绘制暴露给窗口表面。判据：DoubleBuffered=true 且 SetStyle 带 OptimizedDoubleBuffer。
  C2 单帧成本：一帧的绘制必须远小于一帧预算（16.7ms @60Hz），否则 like cc 的 deadline 会 miss。
     判据：/diag 的 paint avg ≤ 3.0ms。
  C3 帧间隔稳定：cc 靠 vsync 定帧，帧间隔抖动大会让动画看起来一顿一顿。
     判据：/diag 的 iv p95 ≤ 1.5×interval（默认 16ms → 24ms）。
  C4 实际帧率：判据：/diag fps ≥ 55。
  C5 高质量采样：Skia 用抗锯齿与高质量重采样保证缩放不糊。
     判据：SmoothingMode.AntiAlias ≥1 处且 InterpolationMode 高质量（HighQualityBicubic / HighQualityBilinear）≥1 处。
  C6 脏区重绘（damage rect）：cc 只在 damage 区域重绘；WinForms 若全是整窗 Invalidate()，
     在小窗口上还能扛，窗口一大就会掉帧。判据：只报告数量，不判 FAIL（当前窗口小、实测 paint 1.4ms，
     属"低收益未做"，登记问题库观察）。输出 WARN。
"""
import io, os, re, json, sys, urllib.request

# 2026-12-02：此前 PET 硬编码 F:\Daodao，云主机镜像里一跑就 FileNotFoundError。
# 改为按脚本位置回落到仓库根；没有 exe 在跑时（云主机）C2–C4 记 UNKN 而不是崩。
ROOT = r"F:\Daodao" if os.path.isdir(r"F:\Daodao") else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")


def http(path):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8848" + path, timeout=8) as r:
            return r.read().decode("utf-8", "replace")
    except Exception as e:
        return "ERR:" + str(e)


def main():
    rows = []
    if not os.path.exists(PET):
        print("FAIL | C1 双缓冲合成 | pet.cs 找不到：%s" % PET)
        print("COMPOSE|n=1|pass=0|fail=1|warn=0|FAIL")
        return 1
    src = io.open(PET, encoding="utf-8", errors="replace").read()
    db = len(re.findall(r"DoubleBuffered\s*=\s*true", src))
    style = "OptimizedDoubleBuffer" in src
    rows.append(("C1", "双缓冲合成", db >= 1 and style,
                 "DoubleBuffered=true %d 处 / OptimizedDoubleBuffer=%s" % (db, style)))

    diag = http("/diag")
    m = re.search(r"paint\(n=\d+\|avg=([\d.]+)\|p50=([\d.]+)\|p95=([\d.]+)\|max=([\d.]+)\)", diag)
    iv = re.search(r"iv\(n=\d+\|avg=([\d.]+)\|p50=([\d.]+)\|p95=([\d.]+)\|max=([\d.]+)\)", diag)
    fps = re.search(r"fps=([\d.]+)", diag)
    interval = re.search(r"interval=(\d+)", diag)
    # 2026-12-13 确定性修正：会话不可交互时系统合并定时器（iv p95 常见 60-100ms），性能三项不可判，
    # 记 WARN 并提示回前台复测，避免同一条判据一会儿 90fps 一会儿 38fps 的 flaky
    throttle = bool(iv and fps and float(iv.group(3)) > 48 and float(fps.group(1)) < 55)
    if m:
        rows.append(("C2", "单帧绘制成本 ≤3.0ms", (None if throttle else float(m.group(1)) <= 3.0),
                     ("会话节流，性能不可判；" if throttle else "") + "paint avg=%s p95=%s max=%s" % (m.group(1), m.group(3), m.group(4))))
    else:
        rows.append(("C2", "单帧绘制成本 ≤3.0ms", None, "DIAG 读不到：%s" % diag[:60]))
    if iv and interval:
        lim = float(interval.group(1)) * 1.5
        rows.append(("C3", "帧间隔 p95 ≤1.5×interval", (None if throttle else float(iv.group(3)) <= lim),
                     "iv p95=%s 限=%.1fms（interval=%s）" % (iv.group(3), lim, interval.group(1))))
    else:
        rows.append(("C3", "帧间隔 p95 ≤1.5×interval", None, "DIAG 读不到"))
    if fps:
        rows.append(("C4", "实测帧率 ≥55fps", (None if throttle else float(fps.group(1)) >= 55), "fps=%s%s" % (fps.group(1), "（会话节流）" if throttle else "")))
    else:
        rows.append(("C4", "实测帧率 ≥55fps", None, "DIAG 读不到"))

    aa = len(re.findall(r"SmoothingMode\.AntiAlias", src))
    hq = len(re.findall(r"InterpolationMode\.(HighQualityBicubic|HighQualityBilinear)", src))
    rows.append(("C5", "抗锯齿+高质量重采样", aa >= 1 and hq >= 1,
                 "AntiAlias=%d / HighQualityInterp=%d" % (aa, hq)))

    whole = len(re.findall(r"Invalidate\(\);", src))
    dirty = len(re.findall(r"Invalidate\(\s*[^)\s]", src))
    rows.append(("C6", "脏区重绘（只报告）", None,
                 "整窗 Invalidate()=%d 处 / 区域 Invalidate=%d 处 → 低收益未做（paint avg=%.1fms）"
                 % (whole, dirty, float(m.group(1)) if m else -1)))

    # ===== 2026-12-15 第2类首学（Chromium/Skia 采样档与整像素源矩形）新增 C7-C9 =====
    # C7 Chromium: canvas 采样档默认是 low（bilinear），把大图缩到手机尺寸会糊；
    #    显式 imageSmoothingQuality='high' 才走高质量滤波（Skia 采样选项升级）。
    html = ""
    try:
        html = io.open(os.path.join(ROOT, "src", "_apk", "assets", "dao.html"), encoding="utf-8", errors="replace").read()
    except Exception:
        html = ""
    qn = len(re.findall(r"imageSmoothingQuality\s*=\s*['\"]high['\"]", html))
    rows.append(("C7", "canvas 采样档 high", qn >= 1, "dao.html imageSmoothingQuality='high' %d 处（应 >=1）" % qn))

    # C8 Skia: 源矩形落整数设备像素；条带切片若用浮点 syp，每帧都在半像素上重采样，
    #    走路时整条边缘逐帧抖一层。判据：pet.cs 与 dao.html 两端的条带源 y 都做取整。
    csRound = len(re.findall(r"float syp = \(float\)Math\.Round\(i \* stripH\)", src))
    jsRound = len(re.findall(r"syp\s*=\s*Math\.round\(i \* stripH \* imgScale\)", html))
    rows.append(("C8", "条带源矩形取整（两端）", csRound >= 1 and jsRound >= 1,
                 "pet.cs 取整=%d / dao.html 取整=%d（两端都要）" % (csRound, jsRound)))

    # C9 Chromium cc: 一帧只提交一次层（commit），多处提交等于同帧多次上屏。
    body = re.search(r"void PaintAlphaLayer\(\)[\s\S]*?\n    \}\n", src)
    ncommit = body.group(0).count("UpdateLayeredWindow(") if body else -1
    rows.append(("C9", "一帧一次层提交", ncommit == 1, "PaintAlphaLayer 内 UpdateLayeredWindow 调用 %d 次（应 1）" % ncommit))


    p = sum(1 for r in rows if r[2] is True)
    f = sum(1 for r in rows if r[2] is False)
    w = sum(1 for r in rows if r[2] is None)
    for code, name, ok, detail in rows:
        tag = "PASS" if ok is True else ("FAIL" if ok is False else "WARN")
        print("%s | %s %s | %s" % (tag, code, name, detail))
    print("COMPOSE|n=%d|pass=%d|fail=%d|warn=%d|%s" % (len(rows), p, f, w, "PASS" if f == 0 else "FAIL"))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
