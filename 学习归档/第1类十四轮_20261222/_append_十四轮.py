# -*- coding: utf-8 -*-
import io, os

def append(path, text):
    raw = open(path, "rb").read()
    had_bom = raw.startswith(b"\xef\xbb\xbf")
    with io.open(path, "r", encoding="utf-8-sig") as f:
        cur = f.read()
    if cur and not cur.endswith("\n"):
        cur += "\n"
    enc = "utf-8-sig" if had_bom else "utf-8"
    with io.open(path, "w", encoding=enc, newline="\n") as f:
        f.write(cur + text)

plan = "第1类（十四轮·GDI+ 池化对象资源归属与生命周期）| 已学 2026-12-22 | 判据 tools\\界面\\池资源归属判据.py P1–P12 真跑 POOLLIFE|checks=11|pass=9|fail=2|skip=0|FAIL（P1–P8 动态 + P11 平凡解排除 PASS；P9/P10 静态如实 FAIL：本地 pet.cs 仍十二/十三轮补丁前基线 newSB=74 newPen=49 usingDiscard=123 newGP=8 newFont=7 newCM=1 newIA=1 hasBrushPool=0 hasGeoPool=0）| 结论：GDI+ 对象（GpSolidFill/GpPen…）在 Gdiplus 堆不占 GDI 句柄（123 个 GDI+ 对象 ΔGDI=0，123 个 HBRUSH Δ=123，默认每进程配额实测 9997 失败/10000 触顶）；池化改色 0 B/帧 0 GC0 36µs；新建+Dispose 7872 B/帧 5 GC0 峰+1.9MB 88µs；新建不Dispose(drop) 7872 B/帧 峰+15–23MB(7.7–10.2×) 140µs 终结器后回落；keep 真泄漏 55–61KB/帧 无界；更正十二轮「常驻 GDI 句柄=槽数」为「常驻 GDI+ 原生对象=槽数」| 来源 6（Microsoft Learn gdi-objects / GetGuiResources / Russinovich GDI 上限 / SolidBrush flat / SolidBrush 类 / MSDN 2006-03 Practical Tips）| 文档 乐谱学习_第1类十四轮_GDI+池化对象资源归属与生命周期.md | 未改 pet.cs/exe/apk 未发版 | 下一轮 第1类十五轮（本地落补丁）：先取云端 第1类十一轮_20261219\\pet_第1类十一轮.patch → 按 十一→十二→十三 落本地 pet.cs → csc 编译 + /diag → 复跑 笔刷缓存判据.py（期望 9/0/2）、几何对象复用判据.py（期望 13/0/2）、池资源归属判据.py（期望 11/0）；顺带改十二轮措辞与 Q-310\n"
append(r"F:\Daodao\学习排班.txt", "\n" + plan)

ledger = "[2026-12-22 21:58] 第1类十四轮（GDI+ 池化对象资源归属与生命周期：真机 csc 微基准）| 已学（仅判据，未改 pet.cs/exe/apk）| 判据 tools\\界面\\池资源归属判据.py P1–P12 真跑 POOLLIFE|checks=11|pass=9|fail=2|skip=0|FAIL（P1–P8+P11 PASS；P9/P10 静态如实 FAIL）| 实测（1500 帧×123 个=74 SolidBrush+49 Pen）：①归属：123 个 GDI+ 对象 GetGuiResources(GR_GDIOBJECTS) Δ=0；对照 123 个 HBRUSH Δ=123；HBRUSH 泄漏第 9997 个失败、句柄 10000 触顶（默认每进程 GDI 配额=10,000）→ 槽位池常驻的是 GDI+ 原生对象不占 GDI 句柄，更正十二轮「常驻 GDI 句柄=槽数」措辞；②池化改色 0 B/帧、GC0=0、GDI Δ0、36µs/帧；新建+Dispose 7872 B/帧(123×64B)、GC0 5、原生峰+1.9MB、88µs；新建不Dispose(drop) 7872 B/帧、峰+15–23MB(7.7–10.2×)、140µs、终结器后回落；新建并保留(keep) 36900 个 +16MB≈55–61KB/帧 无界、Dispose 后回落；③本地 pet.cs（698,006B 2026-12-18 22:15）静态 newSB=74 newPen=49 usingDiscard=123 newGP=8 newFont=7 newCM=1 newIA=1 hasBrushPool=0 hasGeoPool=0 | 踩坑：测量区间内首次 Process.GetCurrentProcess() ~510KB 初始化假分配→Priv/Gdi 基线前移+预热 80 帧；去注释正则吃字符串→单遍状态机；空壳类平凡解→真实性闸(热路径方法名+净长≥20000) | 来源 6（learn.microsoft.com gdi-objects / GetGuiResources / Russinovich GDI 上限 / SolidBrush flat / SolidBrush 类 / MSDN 2006-03 Practical Tips）| 文档 乐谱学习_第1类十四轮_GDI+池化对象资源归属与生命周期.md | 归档 第1类十四轮_20261222 | 未改 pet.cs/exe/apk 未发版 | 下一轮 第1类十五轮：取云端十一轮 patch，按 十一→十二→十三 落本地 pet.cs，csc 编译+/diag，复跑 三判据（笔刷缓存 9/0/2、几何对象复用 13/0/2、池资源归属 11/0）\n"
append(r"F:\Daodao\学习台账.txt", ledger)

today = "2026-12-22 学习轮 | 第1类十四轮 GDI+ 池化对象资源归属与生命周期：判据 池资源归属判据.py 11 项 9 PASS/2 FAIL（P9/P10 静态如实 FAIL，本地 pet.cs 仍是补丁前基线）；实测 GDI+ 对象不占 GDI 句柄（123 个 Δ0 vs HBRUSH 123），默认每进程 GDI 配额 10000（9997 失败触顶），池化改色 0B/帧 vs 新建+Dispose 7872B/帧 vs 新建不Dispose 峰值 7.7–10.2×；文档 乐谱学习_第1类十四轮_GDI+池化对象资源归属与生命周期.md\n"
append(r"F:\Daodao\今日所学.txt", today)

todo = "\n[2026-12-22 21:58 第1类十四轮 池资源归属判据] 已完成：tools\\界面\\池资源归属判据.py v1.0（P1–P12，内嵌 csc 微基准）+ 学习文档 乐谱学习_第1类十四轮_GDI+池化对象资源归属与生命周期.md + 归档 学习归档\\第1类十四轮_20261222。实测结论：GDI+ 对象（SolidBrush/Pen/GraphicsPath/Font/ColorMatrix/ImageAttributes）是 Gdiplus 原生对象，不占 GDI 句柄（123 个 GDI+ 对象 ΔGDI=0；123 个 HBRUSH Δ=123；HBRUSH 泄漏第 9997 个失败、总量 10000 触顶=默认每进程 GDI 配额）；池化改色 0 B/帧 0 GC0 36µs；新建+Dispose 7872 B/帧 5 GC0 原生峰+1.9MB 88µs；新建不Dispose(drop) 7872 B/帧 峰+15–23MB(7.7–10.2×) 140µs；keep 真泄漏 55–61KB/帧。本轮约束只学不改 exe/apk，pet.cs 未动 → P9/P10 静态如实 FAIL。\n\n[2026-12-22 21:58 第1类十四轮 待办/下一轮] ①【Q-311】十二轮文档（云端）与 tools\\界面\\笔刷缓存判据.py 说明中「常驻 GDI 句柄 = 槽数」措辞改为「常驻 GDI+ 原生对象 = 槽数，不占 GDI 句柄配额（默认每进程 10,000）」；②本地 pet.cs 已落后四轮（十/十一/十二/十三轮补丁仅在云端/归档）：下一轮第1类十五轮先补齐云端缺失的 第1类十一轮_20261219\\pet_第1类十一轮.patch，按 十一→十二→十三 顺序落本地 pet.cs，本机 csc 编译 + /diag 看 alloc2/allocS，再复跑 三份判据（笔刷缓存 9/0/2、几何对象复用 13/0/2、池资源归属 11/0）；③池对象（DaoBrushPool 74+49、DaoGeoPool 8 GP+2 Font+1 CM+1 IA）在进程/窗口关闭时统一 Dispose 一次（保持有界常驻）；④后续若新增每帧对象，先跑本判据的归属实验（ΔGDI 应为 0）再决定进槽池。\n"
append(r"F:\Daodao\待优化.txt", todo)

print("appended ok")