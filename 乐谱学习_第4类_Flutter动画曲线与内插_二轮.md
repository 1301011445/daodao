# 第4类 · Flutter 的动画曲线与内插（二轮 · 错相位与速度自适应）

日期：2026-12-02　落点：走路与转身的手感　判据脚本：`F:\Daodao\tools\界面\缓动内插判据.py`

## 一、这次要解决的问题

上一轮（第4类首轮）已经把 `EaseOutCubic` 铺到了窗口进退场、走路起伏、骑乘俯仰、触地压缩，
步频也换成了阻尼弹簧 `SpringStep(walkFpsCur, walkFpsVel, targetFps, dt, 13.4, 0.85)`。
剩下两块是「曲线对了但编排不对」：

1. **手臂和腿死反相**。代码里 `armPh = ph + π`，左腿抬起时右手前摆，步态是准的，
   但两条胳膊和两条腿永远是精确的 1/2 周期差，看着像机械连杆——真实人走路，手臂是**略滞后**于腿的。
2. **摆幅是常数**。`armAmp` 走路固定 4.7px，慢悠悠挪两像素也在甩 4.7px，快走时又没更大。

这正是 Flutter 里 `Interval` / stagger 那套「同一控制器、错开相位」的思路用在骨架上的地方：
同一条相位轴，不同部位取不同区间。

## 二、来源（3 个，含官方一手）

1. Flutter 官方 API · `Curves` 类（`easeOutCubic` / `easeInOutSine` 的定义与用途）
   https://api.flutter.dev/flutter/animation/Curves-class.html
2. Flutter 框架源码 `packages/flutter/lib/src/animation/curves.dart`（`Cubic(0.215, 0.61, 0.355, 1.0)` 控制点、`Interval` 的 begin/end 语义）
   https://github.com/flutter/flutter/blob/master/packages/flutter/lib/src/animation/curves.dart
3. Flutter 官方文档 · Animations（staggered animation / 交错动画的做法，多属性错开时间轴）
   https://docs.flutter.dev/ui/animations

## 三、判据（6 条，全部脚本可判，真跑输出见下）

| 编号 | 判据 | 阈值 | 依据 |
|---|---|---|---|
| F1 | easeOutCubic 端点精确 | e(0)=0、e(1)=1，误差 ≤1e-6 | Flutter `Cubic` 端点语义 |
| F2 | 半程完成度 | e(0.5) ≥ 0.60 | easeOut 家族起步果断；实测 0.875 |
| F3 | 末段收尾占比 | 最后 10% 时间内的位移 ≤3% | 收干净、不拖泥 |
| F3b | 单调不回退 | 200 点逐点不减 | 曲线不得有回弹 |
| F4 | 手臂错相位 | 走路 `armPh` 的滞后 ∈[0.30,0.45] rad | Flutter stagger 思路；0 = 死反相判 FAIL |
| F5 | 摆幅随速度 | 走路 `armAmp` 含速度项，区间落在 3.6–5.0 | 速度自适应 |
| F6 | 弹簧收束 | 4/(ζω) ∈[0.25,0.50] s 且单步相位 ≤1.1 格 | 阻尼振子收束时间 |

真跑（改代码前）：

```
PASS F1 e(0)=0.000000000 e(1)=1.000000000
PASS F2 e(0.5)=0.875
PASS F3 末10%=0.34%
PASS F3b 单调不回退
FAIL F4 lag=0.00 rad（0 表示死反相）
FAIL F5 含速度项=False 常数=[5.0, 4.7, 1.8]
PASS F6 ω=13.4 ζ=0.85 收束=0.35s 单步上限=1.1格
EASE|n=7|pass=5|fail=2|FAIL
```

真跑（改代码后）：

```
PASS F4 lag=0.39 rad
PASS F5 含速度项=True 区间=3.9-4.7
EASE|n=7|pass=7|fail=0|PASS
```

## 四、落到代码（`F:\Daodao\src\桌面分身\pet.cs`）

- L9354–9360 整块重写：
  - 新增 `armSpd = min(1, max(0.35, moveSpeedPxPerSec / 90))`，
    `armAmp = 3.9f + 0.8f * armSpd`（慢走 4.2、常速 4.7），跑/挥手档不变。
  - `armPh` 走路与跑动都加 `+0.39f`（约 π/8、半帧）滞后，保留反相骨架，去掉机械连杆感。
- 顺带修语音：`SapiSay` 里按字数自适应语速，短句（≤8 字）`Rate=2`、长句仍 `Rate=1`，
  口型估算同步从 200ms/字降到 176ms/字，短句不再脸比声音慢半拍。

## 五、没做的

- **转身的手感没动**。转身目前还是「换帧 + 位置插值」，没有独立的转身曲线（Flutter 里对应
  一个单独的 `AnimationController` + `CurvedAnimation`）。要做得多一条相位轴，本轮没排进去。
- **`elastic` / 惯性衰减**只用了阻尼弹簧的临界阻尼档（ζ=0.85），没有试过欠阻尼的过冲版，
  担心过冲落在像素级会被渲染四舍五入吃掉，需要逐帧截图才能判。
- 判据 F4/F5 是**静态读代码**筛参数，不是逐帧测骨骼角度；真正的滞后角还得靠帧差法量，
  现有 `tools\形象\走路判据.py` 只量裙摆与腿区，没有量手臂。
- 呼吸的吸气/呼气不对称（Flutter 里是两条不同 Curves）还没拆，现在仍是单条正弦。
