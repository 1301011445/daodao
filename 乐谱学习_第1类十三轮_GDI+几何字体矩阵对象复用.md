# 乐谱学习 · 第1类十三轮：GDI+ 几何/字体/矩阵对象的按调用点复用（GraphicsPath.Reset / Font 常驻 / ColorMatrix+ImageAttributes 单例）

学习日期：2026-12-21｜类别：第1类 微软官方 dotnet/winforms（GDI+ 资源生命周期与每帧分配）｜承接：第1类十二轮（笔刷/画笔按调用点槽位缓存）
状态：**本地 DAO 完成学习 + 判据（只做学习与判据，未改 pet.cs、未编 exe/apk、未升版本）**；判据真跑如实 FAIL。

## 1. 为什么学这个

十二轮把 SolidBrush(74) / Pen(49) 做成了按调用点分槽的 DaoBrushPool（改 .Color/.Width 复用）。剩下的热路径 GDI+ 对象还有 6 类，本轮先看它们的**可复用性**不是「一刀切都缓存」：

- 2026-12-21 本机 csc.exe 微基准实测（GC.GetAllocatedBytesForCurrentThread，2000 次均值）：SolidBrush 64B、Pen 64B、**LinearGradientBrush 40B、GraphicsPath 32B、Font 368B**、Matrix 32B、**ColorMatrix 424B、ImageAttributes 144B**、Graphics.FromImage 64B、Stopwatch 40B。
- 本机 `F:\Daodao\src\桌面分身\pet.cs`（609,121 字符，mtime 2026-12-18 22:15）热路径 20 个函数实测计数：`new GraphicsPath(` **8**、`new LinearGradientBrush(` **9**、`new Font(` **3**、`new ColorMatrix(` **1**、`new ImageAttributes(` **1**、`Graphics.FromImage(` **4**、`new SolidBrush(` **74**、`new Pen(` **49**、`new Matrix(` **0**。
- 若 8+3+1+1 全走一遍：8×32 + 3×368 + 424 + 144 = **1,928 B/帧**，其中 Font 一类就占 1,104B（57%）；不可复用的 LGB 9×40 + FromImage 4×64 = **616B/帧** 保留。当前合计 2,544B/帧。
- 另发现：8 处 GraphicsPath 全是裸 `new GraphicsPath()`，既不 `using` 也不 `Dispose`——每帧 8 个带原生句柄的路径对象走终结器；`ia.Dispose()` 在热路径里有 1 处（DrawBmpAlpha L10502）。所以「复用 + 常驻」同时省托管分配和终结器压力。

## 2. 来源（权威，均可复核）

1. Microsoft Learn《GraphicsPath 类 (System.Drawing.Drawing2D)》：Reset() 方法说明「Empties the PathPoints and PathTypes arrays and sets the FillMode to Alternate.」——重置后路径为空、填充模式回到 Alternate，可安全再 AddBezier/AddArc/AddPolygon。https://learn.microsoft.com/en-us/dotnet/api/system.drawing.drawing2d.graphicspath?view=windowsdesktop-9.0
2. Microsoft Learn《GraphicsPath Functions (Win32 GDI+)》：`GdipResetPath` 对应 `GraphicsPath::Reset`——「Empties the path and sets the fill mode to FillModeAlternate.」；`GdipDeletePath` 对应析构/Dispose，原生路径对象需释放。https://learn.microsoft.com/en-us/windows/win32/gdiplus/-gdiplus-graphicspath-flat
3. Microsoft Learn《Font 类 (System.Drawing)》：`public sealed class Font : MarshalByRefObject, ICloneable, IDisposable…`，字体名/字号/样式均为只读属性（get-only），创建后不可改 → 只能常驻复用，不能像 Brush 那样改属性。https://learn.microsoft.com/en-us/dotnet/api/system.drawing.font?view=net-8.0
4. Microsoft Learn《ImageAttributes.SetColorMatrix 方法 (netframework-4.8.1)》：注解「ImageAttributes 对象维护五个调整类别…」；官方示例即 new ColorMatrix → new ImageAttributes → SetColorMatrix → Graphics.DrawImage(image,…, imageAttributes)——同一实例可承载新的矩阵反复用于 DrawImage。https://learn.microsoft.com/zh-cn/dotnet/api/system.drawing.imaging.imageattributes.setcolormatrix?view=netframework-4.8.1
5. Microsoft Learn《ColorMatrix 类》：`public sealed class ColorMatrix`，5×5 RGBAW 矩阵。https://learn.microsoft.com/fil-ph/DOTNET/api/system.drawing.imaging.colormatrix?view=net-8.0-pp
6. Microsoft Learn《LinearGradientBrush 类 (System.Drawing.Drawing2D)》：属性表里 `Rectangle` 为只读（获取一个矩形区域，它定义渐变的起点和终点），只有 LinearColors / InterpolationColors / Transform / WrapMode 可写 → 每帧矩形不同的渐变刷不能靠槽复用。https://learn.microsoft.com/zh-cn/dotnet/api/system.drawing.drawing2d.lineargradientbrush?redirectedfrom=MSDN&view=net-11.0-pp
7. MSDN Magazine（2006-03）《Practical Tips For Boosting The Performance Of Windows Forms Apps》：「Graphics objects such as brushes, pens, and fonts implement IDisposable as well, since they hold onto GDI handles.」「If you need to create a Brush for drawing, you could cache it instead of recreating it repeatedly.」——字体/笔刷在 OnPaint 里反复新建是官方点名的问题。https://learn.microsoft.com/en-us/archive/msdn-magazine/2006/march/practical-tips-for-boosting-the-performance-of-windows-forms-apps
8. Microsoft Learn《System.Drawing 命名空间》：Font「定义特定的文本格式，包括字体、字号和样式特性。此类不能被继承。」Graphics「封装一个 GDI+ 绘图图面」。https://learn.microsoft.com/zh-cn/dotnet/api/system.drawing?view=windowsdesktop-9.0

## 3. 结论（可验证）

- **结论 1（三类分开判，不搞一刀切）**：① 有 `Reset()` 的 `GraphicsPath` → 槽位池复用（冷分支 new、复用前 Reset，仿十二轮）；② 只读的 `Font` → static readonly 常驻常量（12f Bold 一枚、15f Bold 一枚；后两处同参共用，热路径 new Font 从 3 → 0）；③ `ColorMatrix` + `ImageAttributes` → 各 1 个 static readonly 单例，每帧只改 `Matrix33`、重调 `SetColorMatrix`、不 Dispose。三件事的复用机制不同，判据也要分开写（C2–C7）。
- **结论 2（Reset 语义要写死）**：GraphicsPath.Reset() 清空 PathPoints/PathTypes 并把 FillMode 设回 Alternate——所以 `Path(slot)` 每次租出前调用 `.Reset()`，调用点原有 AddBezier/AddPolygon/AddArc 序列不用改；若某调用点依赖 `FillMode.Winding`，必须在 Reset 之后重设。本轮 8 处（DrawPicture 1、DrawScenery 1、DrawActProps 6：cp/band/sp/bp2/cupb/tpath）均未显式设 FillMode，走 Alternate 默认。
- **结论 3（常驻对象不能进 using）**：`using (Font fz = DaoGeoPool.F12B)` 会在块尾 Dispose 常驻字体（Font.Dispose 释放 GDI 句柄），下一帧拿到已释放对象；同理 `ia.Dispose()` 不能留（基线 L10502 的 1 处，C7 专门查）。C7 在模拟补丁上真的抓到过：3 处 `using (Font x = DaoGeoPool.F…)` 没剥掉 → C7 FAIL（using池=3），剥掉后才 PASS。
- **结论 4（两类不能复用，只做守恒）**：LinearGradientBrush 的 Rectangle 只读、每个调用点每帧的矩形随角色坐标/尺寸/呼吸变化（PaintBall 的 r 还在按 sin 脉动），无法按槽复用；Graphics.FromImage 绑定具体位图、目标位图每帧不同，不能共享。判据 C8 只守「LGB 仍 9、FromImage 仍 4、Matrix 0、残余 ≤700B/帧（实测 616B）」。
- **结论 5（字节账实测驱动）**：所有阈值来自本机真跑：可复用 1,928B/帧（GP 256 + Font 1104 + CM 424 + IA 144），白名单 616B/帧；完成后残余 ≤700B/帧（C10），相当于把本组热路径构造字节砍掉 75.8%。注意这笔账小于十二轮的笔刷池（74×64+49×64=7,872B/帧）——所以 C9 把「十二轮前置」单列：本机 pet.cs 目前 SolidBrush 74 / Pen 49 / DaoBrushPool 0，说明**十二轮补丁只在云端，从未落到 F 盘**（文档写着云端静态完成，未落 F 盘，今天实测印证）。
- **结论 6（真语法不验，只做粗语法）**：本地无完整工程编译条件给本判据自动编（需依赖文件），C13 只做去注释去字符串后的括号配对，C15 实机（编译 exe + 截帧 A/B + /diag alloc2）本轮 SKIP。
- **结论 7（平凡解排除写进模板）**：JEPA 专题给判据模板补的两条（平凡解排除 + 反刷分）本轮第一次用在新判据上：C1 守卫绘制调用数（防删调用/注释掉骗过清零），C14 用三种退化解（空源、只有签名的空壳、把热路径 new 全删的伪造源）必须 FAIL。C14 的 `删掉热路径 new 的伪造源` 在真实源上真的被拦下（FAIL）。

## 4. 判据表（`tools/界面/几何对象复用判据.py` v1.0，C1–C15）

| 编号 | 判据（脚本可判） | 阈值 | 本机基线实数 | 模拟补丁样本 | 结果 |
|---|---|---|---|---|---|
| C1 | 热函数齐全 20/20 + 绘制调用守恒（热路径+池类：FillPath≥8/FillPolygon≥11/DrawString≥4/DrawImage≥17/AddBezier≥15/AddArc≥4/AddPolygon≥2/DrawPath≥7） | 全真 | 缺=无 守卫不足=无 | 全过 | PASS（沿用） |
| C2 | 热路径 `new GraphicsPath(` 计数 | =0 | 8 | 0 | FAIL→PASS |
| C3 | `DaoGeoPool.Path(` 槽号 0..7 唯一连续 | 8 个齐整 | 0（类不存在） | 8（max=7） | FAIL→PASS |
| C4 | `Path(int slot)` 冷分支 new 恰 1 次、复用前 `.Reset()`、数组/常量 PATH_SLOTS≥8、池内 `.Dispose(`=0 | 全真 | 类不存在 | 冷分支new=True Reset=True 数组=True 常量=True Dispose=0 | FAIL→PASS |
| C5 | 热路径 `new Font(`=0 且 DaoGeoPool 两枚 static readonly Font（12f Bold / 15f Bold）、引用 F12B≥1、F15B≥2 | 全真 | newFont=3 常量数=0 | newFont=0 用12=1 用15=2 | FAIL→PASS |
| C6 | 热路径 `new ColorMatrix(`=0 且 `new ImageAttributes(`=0；池内各 1 个 static readonly + 方法含 `.Matrix33 =`、`SetColorMatrix(`、`DrawImage(` | 全真 | newCM=1 newIA=1 CM/IA常驻=False | 全真 | FAIL→PASS |
| C7 | 复用对象不被 Dispose：池体 `.Dispose(`=0、热路径 ImageAttributes 局部 `.Dispose()`=0、无 `using(… = DaoGeoPool.…)` | =0 | IA局部Dispose=1（L10502） | 0/0/0 | FAIL→PASS |
| C8 | 白名单守恒：热路径 LGB=9、FromImage=4、Matrix=0；残余字节 ≤700B/帧 | 守恒 | 9/4/0，616B | 9/4/0，616B | PASS（沿用） |
| C9 | 十二轮前置：热路径 new SolidBrush=0、new Pen=0；DaoBrushPool.Solid 74 槽、PenOf 49 槽 | 齐整 | newSB=74 newPen=49 槽 0/0 | 0/0，74/49 | FAIL（前置未落）→PASS |
| C10 | 复用后热路径残余构造字节 ≤700B/帧 | ≤700B | 当前 2,544B（白名单 616 + 可复用 1,928） | 616B | FAIL→PASS |
| C11 | 槽位复用模型自检（纯 Python）：300 帧×22 槽 6,600→22 次、elim≥99%、帧 2+ 新分配 0、Reset 后残留点数 0 | 全真 | elim=99.67% | 同 | PASS（数学自检） |
| C12 | 本机 csc 微基准实测字节（GC.GetAllocatedBytesForCurrentThread）落在区间 | 区间 | GP=32 Font=368 CM=424 IA=144 LGB=40 | 同 | PASS（实测） |
| C13 | 粗语法自检：去注释去字符串后 `{}`/`()`/`[]` 配对平衡 | balanced | True | True | PASS（沿用） |
| C14 | 平凡解排除：空源 / 只有签名的空壳 / 把热路径 new 全删的伪造源 三种退化解必须 FAIL | 全 FAIL | 三退化全 FAIL，真实源=FAIL | 三退化全 FAIL，真实源=PASS | PASS |
| C15 | 实机验证：编译 exe + 截帧 A/B + /diag alloc2 p50 | — | 无 | 无 | SKIP（本轮不改 exe/apk） |

汇总行（本机基线，真跑）：`GEOREUSE|checks=15|pass=6|fail=8|skip=1|FAIL|gp=8|lgb=9|font=3|cm=1|ia=1|gfi=4|matrix=0|solid=74|pen=49|poolSolid=0|poolPen=0|bytesNow=2544|bytesReusable=1928|bytesWhite=616|elim=99.67%|slots=0`
模拟补丁样本（`%TEMP%\pet_mock13.cs`，仅验证判据可翻转、非真实改动）：`GEOREUSE|checks=15|pass=13|fail=0|skip=2|SKIP|gp=0|…|bytesNow=616|bytesReusable=0|bytesWhite=616|elim=99.67%|slots=8`

## 5. 真跑输出（2026-12-21，本地 DAO，E:\Python313\python.exe -X utf8）

```
PASS | C1 热函数齐全 20/20 + 绘制调用守恒（热路径+池类）（缺=无 守卫不足=无）
FAIL | C2 热路径 new GraphicsPath( = 0（当前 8 处（基线 8））
FAIL | C3 DaoGeoPool.Path 槽号 0..7 齐整（8 处）（类存在=False 调用 0 个）
FAIL | C4 DaoGeoPool.Path 冷分支 new + 复用前 Reset + 不 Dispose（类不存在）
FAIL | C5 热路径 new Font( = 0 且两枚常驻 Font 被引用（newFont=3 F12B=False F15B=False 常量数=0 用12=0 用15=0）
FAIL | C6 热路径 new ColorMatrix(/ImageAttributes( = 0，池内单例 + Matrix33 + SetColorMatrix + DrawImage（newCM=1 newIA=1 CM常驻=False IA常驻=False 复用方法=False）
FAIL | C7 复用对象不被 Dispose（池内 .Dispose(=0、热路径 ImageAttributes.Dispose()=0、无 using 池对象）（池Dispose=0 IA局部Dispose=1 using池=0）
PASS | C8 不可/不宜复用白名单守恒（LGB=9、FromImage=4、Matrix=0；残余≤700B/帧）（LGB=9 FromImage=4 Matrix=0 残余=616B）
FAIL | C9 十二轮前置：笔刷池已落（Solid 74 槽 / PenOf 49 槽，热路径 new SolidBrush/Pen = 0）（newSB=74 newPen=49 Solid槽=0 Pen槽=0）
FAIL | C10 复用后热路径残余构造字节 ≤700B/帧（当前 2544B（白名单 616 + 可复用 1928））
PASS | C11 槽位复用模型自检（300 帧×22 槽：6600→22，elim≥99%，帧2+ 新分配 0，Reset 残留 0）（base=6600 pooled=22 elim=99.67% 帧2+新分配=0 残留=0）
PASS | C12 csc 微基准实测字节落在预算区间（GP=32 Font=368 CM=424 IA=144 LGB=40）
PASS | C13 粗语法自检：去注释去字符串后括号配对平衡（ok=True ）
PASS | C14 平凡解排除：空源/空壳/删 new 伪造源 三种退化解必须 FAIL（空源:FAIL；只有签名没有热函数:FAIL；删掉热路径 new 的伪造源:FAIL；真实源判定=FAIL）
SKIP | C15 实机验证（编译 exe + 截帧 A/B + /diag alloc2 p50）（SKIP（本轮只做学习与判据，不改 exe/apk、不落补丁））
GEOREUSE|checks=15|pass=6|fail=8|skip=1|FAIL|gp=8|lgb=9|font=3|cm=1|ia=1|gfi=4|matrix=0|solid=74|pen=49|poolSolid=0|poolPen=0|bytesNow=2544|bytesReusable=1928|bytesWhite=616|elim=99.67%|slots=0
exit=1
```

附带真跑（同轮用于字节表的微基准，`tools\界面\每帧分配判据.py --nodiag`）：
`静态上界：SolidBrush=74 Pen=49 LGB=9 GraphicsPath=8 Font=3 Matrix=2 ColorMatrix=1 ImageAttributes=1 Bitmap=5 Save=13`；
`微基准：SolidBrush=64 Pen=64 LGB=40 GraphicsPath=32 Font=368 Matrix=32 ColorMatrix=424 ImageAttributes=144 Graphics.FromImage=64 Stopwatch=40 FromHtml=136 sigExact=392 缓存改色=0B`；
`FRAMEALLOC|checks=15|pass=5|fail=4|skip=6|FAIL|…|idleSave=9|inv=0/6|invRes=2.84e-14`。

## 6. 本轮改了什么 / 应用到自身

| 经验 | 应用方式 | 改动位置 | 验证结果 | 生效日期 |
|---|---|---|---|---|
| 三类对象分开判：Path 槽池 Reset / Font 常驻 / CM+IA 单例 | 改判据（新增脚本） | `F:\Daodao\tools\界面\几何对象复用判据.py` C1–C15 | 真跑 checks=15 pass=6 fail=8 skip=1 FAIL；模拟补丁 13/0/2 SKIP | 2026-12-21 |
| 字节阈值必须实测驱动 | 改判据阈值 | 同脚本 BYTES / BYTES_RANGE（GP 32/Font 368/CM 424/IA 144/LGB 40/GFI 64） | C12 真跑本机 csc 实测全落区间 PASS | 2026-12-21 |
| 判据模板加平凡解排除（JEPA 待办 P2 第一条落地） | 改检查流程 | 同脚本 C14：空源/空壳/删 new 伪造源必须 FAIL | 三种退化解全 FAIL PASS | 2026-12-21 |
| 热路径 ImageAttributes 每帧 Dispose 会废掉单例 | 改判据（守卫） | 同脚本 C7（含 `using(… = DaoGeoPool.…)` 检查） | 模拟补丁首版 3 处 using 被 C7 抓出 FAIL，剥掉后 PASS | 2026-12-21 |

未应用（还没改代码）：pet.cs 落十二轮 + 十三轮补丁并重编 exe 验收——本轮明令只做学习与判据，未动 pet.cs/exe/apk，已登记问题 Q-310 并写进待优化 P1。

## 7. 没做的

- 未改 `pet.cs`、未编 exe/APK、未升版本、未上线（本轮红线「只做学习与判据」）。
- 未生成十三轮正式补丁文件（`_gen_十三轮.py` / `.patch`）；只在 `%TEMP%` 做了一次模拟补丁样本验证判据可翻转，样本已说明非真实改动、未入库。
- C15 实机验证（编译、截帧 A/B、/diag alloc2 p50）未做。
- LGB 9 处与 FromImage 4 处明确不做复用（理由见结论 4），没写替代方案（如把 LGB 换成静态 1×1 + Transform 会改渐变坐标口径，未验证不做）。
- 十二轮前置（DaoBrushPool）本机仍是 0：十二轮文档写「云端静态完成、未落 F 盘」，今天实测确认，本地要按 P1 补落。
- 下一轮：先按待优化 P1 把十→十二轮补丁落本地 `pet.cs`（`DaoBrushPool` + 显式逆变换 + 显式分配清零），复跑 `笔刷缓存判据.py`（期望 9/0/2）与 `每帧分配判据.py`；然后再做本轮十三轮的真实补丁 `DaoGeoPool`（8 Path 槽 + 2 Font + CM/IA 单例）并复跑本判据期望 `pass=13 fail=0 skip=2 SKIP`，C15 留到编 exe 那一轮。