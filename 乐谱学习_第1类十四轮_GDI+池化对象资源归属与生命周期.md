# 第1类十四轮 · GDI+ 池化对象的资源归属与生命周期（真机 csc 微基准）

- 日期：2026-12-22 ｜ 环境：本地 DAO（Windows / .NET Framework 4.0.30319.42000，csc /platform:x64 /optimize+）
- 范围：**只做学习与判据，未改 pet.cs / exe / apk / 线上版本**
- 判据脚本：`tools\界面\池资源归属判据.py` v1.0（P1–P12，内嵌 C# 微基准，本机 csc 现编现跑）
- 实跑结果：`学习归档\第1类十四轮_20261222\判据_十四轮.txt`
  `POOLLIFE|checks=11|pass=9|fail=2|skip=0|FAIL|newSB=74|newPen=49|usingDiscard=123|newGP=8|newFont=7|newCM=1|newIA=1|hasBrushPool=0|hasGeoPool=0|gdipD=0|gdiCtrl=123|gdiTop=9997|poolAlloc=0|dispAlloc=7872|dropAlloc=7872|dropPeak/disp=7.7|keepPerFrame=54736`
  （P1–P8 动态 + P11 平凡解排除 全 PASS；P9/P10 静态如实 FAIL：本地 pet.cs 仍是十二/十三轮补丁前基线）

## 一、为什么要学这一轮

十二轮把 74 个 SolidBrush + 49 个 Pen 改成「按调用点槽位的常驻池、热路径只改 .Color/.Width」，
十三轮把 GraphicsPath（Reset）、Font（static readonly）、ColorMatrix/ImageAttributes 单例也常驻。
把这种「永不 Dispose、跨帧常驻、原地改属性」的写法落进本地 pet.cs 之前，必须先把一笔账核清：

1. 这些 `System.Drawing` 对象占的到底是什么？—— **GDI 句柄**（每进程默认 10,000 个，耗尽即画不出来）
   还是 **GDI+ 原生对象**（GpSolidFill / GpPen，Gdiplus.dll 自己的堆）？
2. 槽位池「永不 Dispose」会不会把 GDI 句柄撑爆？真正的代价记在哪个账上（托管堆？原生堆？GC？耗时？）？
3. 三种不复用的写法（新建+Dispose / 新建不 Dispose 交给终结器 / 新建并保留=真泄漏）各自代价多大？

十二轮文档（云端静态）曾写「常驻 GDI 句柄 = 槽数」，**本轮实测证明该措辞不准确，需更正为「常驻 GDI+ 原生对象 = 槽数，不占 GDI 句柄配额」**。

## 二、权威来源（2026-12-22 检索，逐字引用）

| # | 来源 | 关键句 |
|---|---|---|
| 1 | Microsoft Learn《GDI Objects》 https://learn.microsoft.com/windows/win32/sysinfo/gdi-objects | GDI 对象每对象一个句柄、按进程私有；会话理论上限 65,536；默认每进程上限由注册表 `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Windows\GDIProcessHandleQuota`（256–65,536）控制 |
| 2 | Microsoft Learn《GetGuiResources (winuser.h)》 https://learn.microsoft.com/windows/win32/api/winuser/nf-winuser-getguiresources | `GR_GDIOBJECTS=0` 返回该进程当前 GDI 对象数；`GR_GDIOBJECTS_PEAK=2`（Win7+）为峰值 |
| 3 | Microsoft Learn（Mark Russinovich 归档）《Pushing the Limits of Windows: USER and GDI Objects – Part 2》 https://learn.microsoft.com/archive/blogs/markrussinovich/pushing-the-limits-of-windows-user-and-gdi-objects-part-2 | 用一个进程把 GDI 对象一直创建到失败，可实测每进程默认上限 **10,000** |
| 4 | Microsoft Learn《SolidBrush 函数（GDI+ 平面 API）》 https://learn.microsoft.com/windows/win32/gdiplus/-gdiplus-solidbrush-flat | `GdipCreateSolidFill` / `GdipSetSolidFillColor` / `GdipGetSolidFillColor`——SolidBrush 只是 `GpSolidFill` 的托管包装，返回的是 GDI+ 对象而非 GDI 句柄 |
| 5 | Microsoft Learn《SolidBrush 类》 https://learn.microsoft.com/dotnet/api/system.drawing.solidbrush | `public sealed class SolidBrush : Brush`，`Dispose()` 释放其包装的 GDI+ 画笔对象（派生类设置了指向 GDI+ 画笔对象的引用） |
| 6 | MSDN Magazine 2006-03《Practical Tips For Boosting The Performance Of Windows Forms Apps》 https://learn.microsoft.com/archive/msdn-magazine/2006/march/practical-tips-for-boosting-the-performance-of-windows-forms-apps | 建议 brushes/pens/fonts「cache instead of recreating」；该文把 brush/pen/font 一律称作 "GDI handles"，**本轮实测按 GDI+ 对象 / GDI 句柄两类区分，措辞以实测为准** |

## 三、本机真机实测（csc 微基准，N=1500 帧、NK=300 帧，每帧 123 个 = 74 SolidBrush + 49 Pen）

### 3.1 归属：GDI+ 对象不占 GDI 句柄

| 实验 | 结果 | 判据 |
|---|---|---|
| 预热后创建 74 SolidBrush + 49 Pen + 8 GraphicsPath = 123 个 GDI+ 对象，`GetGuiResources(GR_GDIOBJECTS)` 增量 | **0** | P2 PASS |
| 对照：`CreateSolidBrush` 123 个 HBRUSH → 增量 | **123**（`DeleteObject` 123 个全成功，删除后 −113，回落到基线 ±10 背景噪声） | P3 PASS |
| 连续 `CreateSolidBrush` 泄漏到失败 | 第 **9997** 个失败（`FAILAT=9997`），此刻句柄数 **10000** 触顶；全部释放后回到 13 | P4 PASS（实证默认每进程 GDI 配额 = 10,000） |

⇒ 结论 1：SolidBrush / Pen / GraphicsPath / Font / ColorMatrix / ImageAttributes 这些 `System.Drawing` 对象是 GDI+ 原生对象（GpXXX，在 Gdiplus.dll 自己的堆上），**不计入 GDI 句柄配额**。槽位池常驻 123 个对象不会动 10,000 的 GDI 配额；它们在原生堆上的占用是一次性的、有界的（123 个）。

### 3.2 三种用法 × 复用：生命周期四模式对照（每帧 123 个，1500 帧）

| 模式 | 托管分配/帧 | gen0 GC | 原生私有内存 Δ | 每帧耗时 µs | 说明 |
|---|---|---|---|---|---|
| **池化改色**（常驻池，热路径只改 .Color/.Width） | **0 B** | **0** | +64 KB（噪声） | **36** | P5 PASS |
| **新建 + Dispose**（每帧 123 个 using） | **7872 B**（= 123 × 64 B 托管包装） | 5 | 峰 +1.9 MB | 88 | P6 PASS |
| **新建不 Dispose（drop）**（交给终结器） | 7872 B（同 dispose） | 5 | 峰 **+15–23 MB**（≈ dispose 的 **7.7–10.2 倍**）；`FullCollect()` 后回落 | **140**（最慢） | P7 PASS |
| **新建并保留（keep，真泄漏）** | 9068 B/帧 | — | 36900 个对象 → +16 MB，≈ **55–61 KB/帧** 无界增长；手工 Dispose 后回落 | — | P8 PASS |

⇒ 结论 2：
- 「不复用」的代价首先是**托管分配**（123 个包装对象 64 B/个 = 7872 B/帧，与是否 Dispose 无关——`Dispose()` 只还原生对象，不省托管分配）。
- 「不 Dispose 也不复用（drop）」把 123 个 GpXXX 的释放推给终结器：托管分配与 Dispose 相同，但**原生内存峰值高一个量级**、**每帧耗时最慢**（终结器积压）。
- 「常驻池」与「真泄漏」的差别只在**数量是否无界**：池化是固定 123 个一次性，keep 是 123 个/帧无界累积（55–61 KB/帧）。
- ⇒ 槽位池写法是四者中唯一 0 分配 / 0 GC / GDI 句柄安全 / 最快的路径；池对象永不 Dispose 的代价是有界的常驻 GDI+ 堆内存，可接受。

### 3.3 调试踩坑（可复用）

1. **假分配 339 B/帧**：首版把 `Process.GetCurrentProcess()` 首次调用放在测量区间内（一次性初始化 ~510 KB），且循环体未预热 JIT。修法：`PoolFrame` 提成 static 方法预热 80 帧，`Priv()` / `Gdi()` 基线取在 `GC.Collect()` + `Alloc()` 之前 → `POOL_ALLOC_PER_FRAME=0`（独立小样本复验亦为 0）。
2. **GDI 句柄计数有 ±3~10 背景噪声**（首次预热前 Δ=3；删 123 个后 Δ=−113）。判据容差取 ±4 / ±12 / ±16。
3. **drop 模式私有内存峰值波动**（15.4 MB ↔ 22.7 MB，dispose 1.7 ↔ 2.2 MB）：比值 7.7–10.2 倍，判据门槛取「≥ 3 倍 dispose」保稳。
4. **静态扫描正则**：先去 `//` 行注释再删字符串，会把 `"http://..."` 里的 `//` 当注释吃掉半份源码（本轮第一次跑出 newSB=0 的假象）。改为单遍状态机（行注释/块注释/逐字串/普通串/字符字面量）后计数回到真值 newSB=74 / newPen=49。
5. **平凡解**：空壳 `class DaoBrushPool{}` 无 new 会平凡满足静态判据 → 加「真实性闸」：去注释去字符串后须含热路径方法名（DrawPicture 等）且净长 ≥ 20000 才算 pet.cs。

## 四、判据脚本 `tools\界面\池资源归属判据.py`（P1–P12）

- 用法：`python 池资源归属判据.py [pet.cs 路径] [--nobench]`；内嵌 C# 微基准源码，写临时目录 `%TEMP%\daodao_poollife\bench.cs` 用本机 csc 现编现跑，输出解析为 key=value。
- 门：P1 编译运行成功 / P2 GDI+ 123 对象 GDI Δ=0 / P3 HBRUSH 123 对照 Δ=123 且删除回落 / P4 默认每进程 GDI 配额实测 ≈ 10,000 / P5 池化 0 B/帧 + 0 GC0 + GDI Δ0 / P6 Dispose ∈[7380,9840] B/帧 / P7 drop 峰值 ≥3×dispose 且终结器后回落 / P8 keep 每帧 ≥20 KB 且 Dispose 回落 / P9–P10 本地 pet.cs 静态落补丁情况（如实 FAIL）/ P11 平凡解排除 / P12 耗时为信息项。
- 本轮基线运行（两次一致）：**9 PASS / 2 FAIL（P9、P10）/ 0 SKIP**；P9 详情 `newSB=74 newPen=49 usingDiscard=123 hasBrushPool=0`，P10 详情 `newGP=8 newFont=7 newCM=1 newIA=1 hasGeoPool=0`——本地 pet.cs（698,006 B，2026-12-18 22:15:27）是十二/十三轮补丁前基线，补丁只在云端静态产物/归档里。**期望下一轮补丁落本地后复跑转 11/0。**

## 五、发现的问题与下一轮

- **更正十二轮文档措辞**：把「常驻 GDI 句柄 = 槽数」改为「常驻 GDI+ 原生对象 = 槽数；不占 GDI 句柄配额（实测 123 个 GDI+ 对象 ΔGDI=0，123 个 HBRUSH Δ=123，默认每进程配额 10,000）」。同步修工具 `tools\界面\笔刷缓存判据.py` 里 B 系列说明与桌面分身文档中同类措辞（登记待优化）。
- **本地 pet.cs 落后四轮**：十轮（归因+固定分配）、十一轮（GraphicsState 显式逆变换）、十二轮（DaoBrushPool 74/49 槽位）、十三轮（DaoGeoPool GraphicsPath/Font/ColorMatrix/ImageAttributes）补丁只在云端/归档，本地缺 `第1类十一轮_20261219\pet_第1类十一轮.patch`（云端 /home/user/道/学习归档/第1类十一轮_20261219/ 有），十二轮 patch 本地有（67,967 B），十三轮无独立 patch 文件（云端待核）。→ 下一轮第一件事：从云端取十一轮 patch，按 十一→十二→十三 顺序落本地 pet.cs，本机 csc 编译 + `/diag` 跑 alloc2/allocS 与三份判据（笔刷缓存 9/0/2、几何对象复用 13/0/2、本判据 11/0）。
- **本轮未做（按任务约束）**：未改 pet.cs / exe / apk / 线上版本；未落补丁。
## 六、没做的（2026-12-22 22:58 归档自检补）

- 没改 pet.cs / 道.exe / 道.apk，也没发网页、没升 versionCode（本轮只做学习与判据）。
- 判据 P9 / P10 两条静态检查如实 FAIL：本地 pet.cs 仍是十二、十三轮补丁落地前的基线（newSB=74 / newPen=49 / newGP=8 / newFont=7），对应改进未落进本地源码。
- 没把十/十一/十二/十三轮云端补丁取回本地合并，Q-310 仍开着。
- 没把本轮改动推到 GitHub（本地 main 与 origin/main 已分叉，push 未成，见 待优化.txt 22:20 条）。
- 没做成品侧复测：曲库 3 首、形象与表情、两端版本这轮没按新判据跑（P 系列只看源码与微基准）。