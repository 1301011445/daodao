# 第 1 类 · 六轮 · 微软 dotnet/winforms —— 双缓冲三旗与重绘代价

日期：2026-12-14（18:24 更新轮）
主攻：第 1 类 微软官方 dotnet/winforms（六轮）

## 与已学五轮的分界（不撞题）

排班第 1 项覆盖「窗口双缓冲、脏矩形重绘、DPI 缩放、输入事件与拖动、帧调度」，前五轮实际落的子题是：
一轮 基础窗口、二轮 帧调度 Interval/dt 归一、三轮 计时器量子与 GC、四轮 GDI+ 预乘 alpha、五轮 分层窗口 UpdateLayeredWindow 参数契约。
**「双缓冲三旗 + 脏矩形重绘」这条一直没做成判据**（五轮 L6/L7 也不是它），本轮补的就是这个空档。
五轮遗留的 L6/L7（日志缺资源绝对路径与 rect、失败 3 次后静默）本轮未动，见文末「没做的」。

## 来源（可复核）

1. Microsoft Learn · ControlStyles Enumeration
   https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.controlstyles
   关键原话：`DoubleBuffer` 为 true 时「you should also set UserPaint and AllPaintingInWmPaint to true」；
   `OptimizedDoubleBuffer` 只等价于「先画到缓冲区」，同样要求 `AllPaintingInWmPaint`。
2. Microsoft Learn · MSDN Magazine 2006/03 · Practical Tips For Boosting The Performance Of Windows Forms Apps
   https://learn.microsoft.com/en-us/archive/msdn-magazine/2006/march/practical-tips-for-boosting-the-performance-of-windows-forms-apps
   两条可用结论：① 双缓冲要 `OptimizedDoubleBuffer | AllPaintingInWmPaint` 一起开；
   ② 双缓冲会让绘制内存显著上升，所以「只失效需要重画的那一小块」（invalidate small parts）才是配套做法。
3. Moo ICT · Bouncing animation in C#（工程侧交叉验证）
   https://www.mooict.com/wp-content/uploads/2016/03/Bouncing-animation-in-C.pdf
   实测结论与官方一致：只设 `OptimizedDoubleBuffer` 而不设 `UserPaint`/`AllPaintingInWmPaint`，看不出减少闪烁。

## 判据表（全部静态可扫，脚本 `F:\Daodao\tools\界面\重绘判据.py`）

| 编号 | 判据 | 阈值 | 依据 |
| --- | --- | --- | --- |
| W1 | SetStyle 里三旗同现：UserPaint + OptimizedDoubleBuffer(或 DoubleBuffer) + AllPaintingInWmPaint | 三位都为真 | ControlStyles 文档「should also set」 |
| W2 | OnPaint / OnPaintBackground 内不得调 Invalidate / Update | 次数 = 0 | 自我重入会让一帧画两遍 |
| W3 | 无参 `Invalidate()` 占全部 Invalidate 的比例 | ≤30% | MSDN 2006「invalidate small parts」 |
| W4 | 每千行 Invalidate 次数 | ≤6 | 防抖：乱刷等于白画 |
| W5 | 自定义处理 WM_ERASEBKGND / 0x14 时 AllPaintingInWmPaint 必须为真 | 一致 | 否则擦底把整帧盖掉 |

## 落地（真的改到自身了）

`F:\Daodao\src\桌面分身\pet.cs` 第 3198 行附近，v230：

改前：
```csharp
SetStyle(ControlStyles.OptimizedDoubleBuffer | ControlStyles.AllPaintingInWmPaint, true);
```
改后：
```csharp
SetStyle(ControlStyles.UserPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.AllPaintingInWmPaint, true);
```

实测对照（同一脚本，只差这一行）：

```
改前 REDRAW|...|checks=5|pass=3|fail=2|FAIL   （W1 FAIL）
改后 REDRAW|lines=13798|invall=23|invarg=0|ratio=100|perK=1.67|checks=5|pass=4|fail=1|FAIL
```
W1 由 FAIL 转 PASS；剩下的唯一 FAIL 是 W3。

## 没做的（不掩饰）

1. **W3 全窗失效仍是 100%**：23 处全是无参 `Invalidate()`，动画每帧重画整个窗。这是真实缺陷，本轮登记 **Q-270**，第一步：在渲染 tick 里改成 `Invalidate(角色矩形外扩 4px)`，气泡与托盘各自单独失效；先只改「站立/走路」两态，跑 3 帧对比 CPU 占用再推广。
2. **五轮遗留 L6/L7 已不算欠账**：本轮自检里「分层窗口契约 L1-L7」实测 `pass=7/7 fail=0`，五轮那两条（日志缺资源绝对路径与 rect、失败 3 次后静默）已经修完，本轮没有再动它们。
3. **没量到运行时收益**：UserPaint 这一位减少的是「偶发擦底闪白」，只能肉眼在跨窗口拖动时看出来；本轮没有做 A/B 录屏，属于「代码对齐文档、肉眼未取证」。
4. **文档名沿用旧名**：文件名是 `乐谱学习_第1类_dotnet_winforms.md`（沿用既有归档命名），内容已标明六轮，归档脚本按标题归类到「第 1 类」，缺口仍为 0。

## 一句结论

双缓冲不是「开一个开关」，是三旗同真 + 只失效脏区；只开一半（我们之前缺 UserPaint）看着像开了，其实擦底那条路还留着。


### 2026-12-14 21:44 继续轮（v231 · 第1类七轮：帧耗时归因与泵周期拍频）

**这一轮把上一轮登记的 Q-270 判了死刑，方法不是辩论，是量。**

先给 OnTick 拆了三段采样（logic / paint / total），再读 /diag 真数：

| 指标 | 真跑值（v231，稳定后 300 样本） | 结论 |
|---|---|---|
| paint | avg 1.5 ms / p95 2.6 ms / max 3.0 ms | 整窗重画只要 1.5 ms，占 16 ms 预算的 10% |
| logic | avg 0.0 ms / p95 0.1 ms | 逻辑本身几乎不花时间 |
| total | avg 0.8 ms / p95 3.2 ms | 一跳全做完不到 1 ms |
| iv | avg 15.6 / p50 11.4 / p95 21.9，fps 87.7 | 出帧节奏在 11～22 ms 之间跳 |
| gc0perK | 1.96 | 每千帧 2 次 gen0，不是抖动源 |
| 空闲 CPU | 1.15% 单核（30 s 采样） | 没有可省的浪费 |

所以「每帧全窗 Invalidate」这条罪状不成立：热路径是 RequestPaint -> PaintAlphaLayer（画进 32bpp 缓冲再 UpdateLayeredWindow），23 处无参 Invalidate 全在事件/DPI/降级路径，低频。**脏矩形每帧最多省不到 1 ms，属于伪优化，Q-270 关闭。**

真瓶颈是泵的敲门节奏。同一份代码只改 PumpTick 周期，真做 A/B：

| 泵周期 | iv p50 | iv p95 | fps |
|---|---|---|---|
| 10 ms | 11.4 | 21.9 | 87.7 |
| 16 ms（贴着目标） | 29.1 | 32.3 | 34.4 |

越贴合目标反而越差，因为 PumpTick 用 busy 标志丢点：周期一旦贴近 16 ms，丢一次就是整整一帧。**结论：泵周期必须显著小于目标帧间隔**，这条写进了源码注释和判据 W7（周期 ≤ 目标 × 0.7），防止以后有人"顺手优化"回去。

判据同时升级 v0.2，按三层分开：
- 单元层：W3 只判热路径（还要求 alpha 分支 eturn 在 Invalidate 之前）、W6 直接读 /diag 判 paint ≤4 / total ≤6 / logic ≤2 / gc0perK ≤20，取不到数据记 SKIP 不假 PASS
- 结构层：W1 三旗同现、W2 OnPaint 不自刷、W7 泵周期约束
- 成品层：W4 抖动密度、W5 WM_ERASEBKGND 契约

真跑：REDRAW|lines=13829|hotall=1|hotratio=100|invall=23|ratio=100|perK=1.66|checks=7|pass=7|fail=0|skip=0|PASS

顺带排掉一个内存疑云：新增 /gc 端点（GC.Collect 前后各取一次）。三轮 60 秒：ws=170->170、priv=131->131->132、heap=3->2。**托管堆只有 2 MB，126 MB 是非托管的资源位图缓存，恒定不涨，不是泄漏**（Q-271 关闭）。占用偏大记 P3，下一步先加 GetGuiResources 计数再谈改。

来源（本轮未做新检索，沿用已归档官方文档 + 自测）：
- https://learn.microsoft.com/dotnet/api/system.windows.forms.controlstyles
- https://learn.microsoft.com/dotnet/api/system.threading.timer

#### 没做的
- 双缓冲减少"偶发擦底闪白"的肉眼收益仍无 A/B 录屏，只有代码与文档对齐。
- PaintAll 每帧小分配未优化（gc0perK 1.96，暂时不构成抖动，故不动）。
- 非托管 131 MB 的构成未逐项拆（缺 GDI 对象计数）。
- 手机真机仍是 222，五处同号仍差一处，需插 USB。