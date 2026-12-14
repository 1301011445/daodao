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
