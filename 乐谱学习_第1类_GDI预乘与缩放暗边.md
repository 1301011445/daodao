# 第1类（四轮）· 微软 dotnet / WinForms：GDI+ 预乘 alpha 与「缩放暗边」假说

日期：2026-12-04
类别：第1类 微软 dotnet / winforms（第四轮）
上一轮：第1类三轮·帧调度量子与 GC 停顿（2026-12-01）

---

## 1. 这轮想解决什么

2026-12-03 把 361 张素材的 RGB 杂边清过一遍（`去杂边.py`），立绘边缘仍然有一圈偏深的描边，
肉眼像「锯齿黑边」。当时的怀疑链是：

1. 立绘是 `Format32bppArgb`（非预乘）。
2. `GetDisplay()` 用 `HighQualityBicubic` 把大图缩到 188 高。
3. GDI+ 插值会把**全透明像素的 RGB**（抠图透明区通常是 0/黑）一起算进去 → 轮廓外沿被压暗。
4. 缩放后再过 `Hard()` 把 alpha 二值化成 0/255 → 那圈暗像素变成实心 1px 深色环。

如果成立，这就是「改代码参数」就能修的一档（最高优先级），而且可量化。

---

## 2. 来源

1. Microsoft Learn · PixelFormat 枚举（`Format32bppPArgb`：RGB 分量按 alpha 预乘）
   https://learn.microsoft.com/zh-cn/dotnet/api/system.drawing.imaging.pixelformat?view=net-11.0-pp
2. Microsoft Learn · InterpolationMode（`HighQualityBicubic` = 双三次 + 预过滤，缩放质量最高）
   https://learn.microsoft.com/en-us/windows/win32/api/gdiplusenums/ne-gdiplusenums-interpolationmode
3. Microsoft Learn · Native pixel formats overview（WIC：预乘格式下 RGB 已乘过 alpha，还原需除以 alpha）
   https://learn.microsoft.com/fil-ph/windows/win32/wic/-wic-codec-native-pixel-formats
4. 二手补充：GDI+ 课程讲义（Alpha 混合公式 `src*a/255 + bg*(255-a)/255`）
   http://pages.mini.pw.edu.pl/~porterj/mossakow/courses/wp/lecture_slides/GDIPlus.pdf

专业站点：Microsoft Learn 三条（第 1/2/3 条）。

---

## 3. 做了什么改动（真改，可回退）

`F:\Daodao\src\桌面分身\pet.cs` · `GetDisplay()`（原第 8954–8981 行）

改前：

```
dst = new Bitmap(w, h, PixelFormat.Format32bppArgb);
g2.CompositingMode = SourceCopy; g2.InterpolationMode = HighQualityBicubic;
g2.DrawImage(src, new Rectangle(0, 0, w, h));
dst = Hard(dst);
```

改后：

```
pre = new Bitmap(src.W, src.H, PixelFormat.Format32bppPArgb);   // 源先预乘
gp.DrawImage(src, ...);                                          // 1:1 搬运
dst = new Bitmap(w, h, PixelFormat.Format32bppPArgb);            // 目标也预乘
g2.CompositingMode = SourceCopy; g2.InterpolationMode = HighQualityBicubic;
g2.DrawImage(pre, new Rectangle(0, 0, w, h));                    // 在预乘空间插值
argb = new Bitmap(..., Format32bppArgb); ga.DrawImage(dst, ...); // 转回 Argb 交给 Hard()
dst = Hard(argb);
```

同时加了自检开关 `DAO_NOPREMUL=1`（静态只读，读环境变量），置 1 时走旧路径，
用来在同一构建、同一天、同一形象（`PickDailySpecies()` 按日期定）上做 A/B。

---

## 4. 结果：假说被证伪（这是本轮最重要的产出）

同一构建、同一天 A/B 两张 380×235 自检图：

```
_pm_before.png（DAO_NOPREMUL=1，旧路径）  20,949 B
_pm_after.png （预乘路径）                20,949 B
逐像素差：0 个不同像素（RGBA 全通道最大差 0）
```

结论：**GDI+ 在 DrawImage 到 `Format32bppPArgb` 目标位图时会自行预乘**，两条路径输出逐像素一致。
所谓「缩放把透明区黑色插进轮廓」在 .NET Framework 4.x 的这条链路上不成立。

那圈偏深的轮廓来自**素材本身的深色线稿 / 体积阴影**：
今天这张形象轮廓最外 1px 里「比内侧暗 >20 灰度」占 48.0%、中位暗差 17.6 —— 但这是画上去的轮廓线，
不是缺陷。所以「轮廓暗环」只能当记录量，不能当缺陷判据，否则天天误报。

副产品：把「暗环占比」当缺陷的判据写法被自己否掉了；判据改成「代码正确性 + A/B 等价性 + 硬边 + 护栏」四件。

---

## 5. 判据表（`F:\Daodao\tools\形象\预乘合成判据.py` v0.2）

| 编号 | 判据 | 阈值 | 今天实测 |
| --- | --- | --- | --- |
| S1 | GetDisplay 有预乘分支，且保留 `DAO_NOPREMUL` 回退 | 两处都在 | PASS |
| S2 | 预乘路径与旧路径逐像素一致（防回归） | 差 0 px | PASS（0 px） |
| S3 | 自检图 alpha 只取 0/255（逐像素透明模式不该有半透明毛边） | 取值 ≤2 种 | PASS（2 种） |
| S4 | 轮廓最外 1px 中位暗差护栏（只挡「整圈被压黑」） | ≤25 灰度 | PASS（22.9） |

真跑输出：

```
PASS S1 预乘分支 + 回退开关在 — 代码
PASS S2 预乘/旧路径逐像素一致 — 差 0 px
PASS S3 alpha 只取 0/255 — 取值 2 种
PASS S4 轮廓中位暗差 ≤25 — 22.9
PREMUL|ring=623|med=22.9|fail=0|PASS
```

---

## 6. 落到自身（不是笔记）

- 代码：`pet.cs` `GetDisplay()` 改成预乘路径 + A/B 开关，编进 1.88（exe 48,784,896 B）。
- 判据：新建 `tools\形象\预乘合成判据.py`，纳入形象能力检查。
- 流程：以后凡「缩放后边缘异常」先跑这个判据的 S2 做 A/B，再谈改素材——
  本轮证明「先怀疑渲染管线」在这个项目里是低效的，应该先量素材。

## 7. 没做的

- 没有把这条判据接进 `形象评审.py` 的 A 系列（A1–A10 里没有渲染管线这一维），只作为独立脚本跑；下一步可挂到 A11。
- 没有对 154 张素材逐张做 A/B 等价性（只做了今日当日形象这一张）；批量版要跑 154 次 `--dump`，成本高，先记着。
- 没有验证 `Hard()` 直接吃 PArgb 的路径（本轮改成先转回 Argb，绕开了这个不确定性）。
- 轮廓暗环的「素材侧成因」没有拆（线稿 vs 体积阴影），只在观感上确认是画上去的。
