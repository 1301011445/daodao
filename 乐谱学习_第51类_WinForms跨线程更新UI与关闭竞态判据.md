# 乐谱学习 · 第51类：WinForms 跨线程更新 UI 与窗体关闭竞态判据

- 学习日期：2026-12-31
- 类型：技术学习 + 真判据（只学不改产品；未改 pet.cs / exe / apk / 线上）
- 判据脚本：`F:\Daodao\tools\界面\跨线程判据.py` v1.0（T1–T6，带 `--selftest`）
- 被检查对象：`F:\Daodao\src\桌面分身\pet.cs`
- 涉及问题：Q-342、Q-343（新登记，均 P2，open）

## 一、学到的可验证结论

1. **WinForms 控件绑定在创建它的线程，控件不是线程安全的**：从其他线程调用控件方法，必须用 `Invoke`/`BeginInvoke`/`EndInvoke`（以及在句柄已创建时的 `CreateGraphics`）封送到控件线程；其余属性/方法/事件都不应跨线程直接碰。来源：Microsoft Learn《Control.InvokeRequired 属性》《Control.Invoke 方法》。
2. **`InvokeRequired` 本身不能单独当守卫**：如果控件的句柄尚未创建，`InvokeRequired` 会沿父链查找，找不到时返回 `false`；此时在后台线程直接访问控件属性可能让句柄在后台线程创建，应用会不稳定。官方建议同时检查 `IsHandleCreated`。来源：Microsoft Learn《Control.InvokeRequired 属性》。
3. **`BeginInvoke` 是非阻塞异步投递，`Invoke` 是同步阻塞**：`BeginInvoke` 在创建底层句柄的线程上异步执行委托；找不到合适句柄时抛异常。`Invoke` 会阻塞调用线程，UI 线程若同时等待后台线程会死锁（本项目当前没有同步 `Invoke`，T1 PASS）。来源：Microsoft Learn《Control.BeginInvoke 方法》《Control.Invoke 方法》。
4. **`BeginInvoke` 委托内抛出的异常不会被调用点的 `try/catch` 接住**：它们算 untrapped，送应用程序的未处理异常处理链；挂 `Application.ThreadException` 虽能兜底，但官方明确指出此时应用可能处于未知状态，能用结构化异常处理就应在委托内部 `try/catch`。来源：Microsoft Learn《Application.ThreadException 事件》《Control.BeginInvoke 方法》。
5. **全局 UI/非 UI 异常要分开接**：`Application.ThreadException` 处理 WinForms UI 线程未处理异常；其他线程用 `AppDomain.CurrentDomain.UnhandledException`（后者只能记录，不能阻止进程终止）。本项目两者都已挂 `LogCrash`，但它们不能代替本地 `try/catch`。来源：Microsoft Learn《Application.ThreadException 事件》《Application.SetUnhandledExceptionMode 方法》。
6. **窗口关闭是跨线程调用的高发竞态点**：关闭/释放后，已排队的 `BeginInvoke` 回调或仍在跑的后台线程若再碰 UI，会撞上已释放句柄/控件。稳妥做法是关闭路径停掉定时器与后台驱动、置关闭标志、不要在关闭路径同步 `Invoke`/等待，并在回调入口检查 `IsDisposed`/`Disposing`/`IsHandleCreated`。来源：Microsoft Learn《Control.InvokeRequired 属性》《Control.BeginInvoke 方法》及 `Application.ThreadException` 关于未知状态的说明。

## 二、对 `pet.cs` 的真静态审计

- `BeginInvoke` 调用点共 **37** 处；同步 `Invoke(` **0** 处；`InvokeRequired` **0** 处（代码统一直接 `BeginInvoke`，不靠 `InvokeRequired` 判断）。
- HTTP `Handle(...)` 后台线程直接调用的静态入口共 **30** 个；其中 3 个入口直接在非 UI 线程写 UI 状态，共 **20 行**：
  - `PoseCmd` 12 行（L2419、L2420、L2422、L2424–L2431、L2433）：直接改 `lieHold/idleTicks/moodKind/moodTicks/hopPend/hopWait/actKind/actHold`。
  - `SetSpecies` 3 行（L2393–L2395）：直接改 `species` 后直接 `ApplyPose(n)`、`Invalidate()`。
  - `MusicPlay` 5 行（L3330–L3333、L3354）：直接改 `lieHold/actKind/actHold`、`Invalidate()`；L3354 还在 `ThreadPool.QueueUserWorkItem` 回调里直接写 `m2.actHold`。
- **T3 调用点防护**：37 处里 35 处在 `try/catch` 范围内；另有 2 处附近有 `IsHandleCreated/IsDisposed` 守卫（`PumpTick`、`Update`）。缺口 2 处：`LearnCmd`（L2452）、`StoryCmd`（L2460），调用 `BeginInvoke` 前无 try/catch，也无句柄/销毁判断。
- **T4 回调销毁守卫**：37/37 个 `BeginInvoke` 委托体内部均未检查 `IsDisposed`/`Disposing`/`IsHandleCreated`（`cbGuard=0/37`）。
- **T5 委托内本地异常处理**：37/37 个委托体均未整体包在 `try/catch` 中（`localCatch=0/37`）；全局 `Application.ThreadException` 与 `AppDomain.CurrentDomain.UnhandledException` 已挂 `LogCrash`（`globalHandler=1`），仅作兜底。
- **T6 关闭路径**：`OnFormClosing` 内 `pump.Dispose()`、`wakeOn=false`、`StopWakeProc()` 均有，内部无同步 `Invoke`/`Join`/`.Wait`/`Sleep`；`PumpTick` 入口有 `IsDisposed || !IsHandleCreated` 守卫。整体 PASS。

## 三、判据设计（T1–T6）

| 编号 | 判据 | 通过条件（阈值写清） | 当前结果 |
|---|---|---|---|
| T1 | 无同步 `Invoke` 阻塞 | 源码中 `Invoke(`（排除 `BeginInvoke`/`EndInvoke`）= 0 | PASS：`syncInvoke=0` |
| T2 | 后台/网络线程不直接写 UI 状态 | HTTP `Handle` 线程直接调用的入口中，`DesktopPet` 实例字段赋值、`Invalidate()`、`ApplyPose()` 等直接 UI 写 = 0 行；`BeginInvoke` 委托体内不计 | **FAIL**：`bgWriteLines=20`（PoseCmd×12、SetSpecies×3、MusicPlay×5） |
| T3 | `BeginInvoke` 调用点有句柄/异常防护 | 37 个调用点每个都在 `try...catch` 内，或前 15 行有 `IsHandleCreated`/`IsDisposed`/`Disposing` 守卫；未防护 = 0 | **FAIL**：`tryGuarded=35`，`handleGuarded=2`，`unguarded=2`（LearnCmd:L2452、StoryCmd:L2460） |
| T4 | `BeginInvoke` 回调入口销毁守卫 | 37/37 个委托体内含 `IsDisposed`/`Disposing`/`IsHandleCreated` 检查；缺 = 0 | **FAIL**：`cbGuard=0/37` |
| T5 | `BeginInvoke` 委托体本地 `try/catch` 包裹 | 37/37 个委托体整体以 `try { ... } catch` 包裹；缺 = 0（全局 handler 只作兜底，不能替代） | **FAIL**：`localCatch=0/37`（`globalHandler=1`） |
| T6 | 关闭路径不阻塞且停泵/守卫 | `OnFormClosing` 含 `pump.Dispose()`、`wakeOn=false`、`StopWakeProc()`，内部无同步 `Invoke`/`Join`/`.Wait`/`Sleep`；`PumpTick` 含 `IsDisposed` 且含 `IsHandleCreated` | PASS：`pump=True wake=True stopwake=True block=False pumpGuard=True` |

判定门槛：6/6 PASS 才算跨线程 UI 合格；任一 FAIL 退出码 1，并保留真实输出与问题登记。

## 四、权威来源

- https://learn.microsoft.com/zh-cn/dotnet/desktop/winforms/controls/how-to-make-thread-safe-calls?view=netdesktop-9.0
- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.control.invokerequired?view=windowsdesktop-9.0
- https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.control.invoke?view=windowsdesktop-9.0
- https://learn.microsoft.com/en-us/dotNet/api/system.windows.forms.control.begininvoke?view=windowsdesktop-10.0
- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.application.threadexception?view=windowsdesktop-9.0
- https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.application.setunhandledexceptionmode?view=windowsdesktop-8.0

## 五、真跑输出

自检（`--selftest`，好夹具 6/6 PASS，坏夹具全 FAIL）：

```
SELFTEST good=6/6 bad=passed-fail=ok
-- GOOD
PASS T1 无同步 Invoke 阻塞 | syncInvoke=0
PASS T2 后台/网络线程不直接写 UI 状态 | bgWriteLines=0 threads=0 无
PASS T3 BeginInvoke 调用点有句柄/异常防护 | total=2 tryGuarded=2 handleGuarded=2 unguarded=0 无
PASS T4 BeginInvoke 回调入口检查 IsDisposed/Disposing | guarded=2/2 无
PASS T5 BeginInvoke 委托体本地 try/catch 包裹 | localCatch=2/2 全局兜底=1(ThreadException=True,UnhandledException=True) 缺=无
PASS T6 关闭路径不阻塞且停泵/守卫 | pump=True wake=True stopwake=True block=False pumpGuard=True
...
SELFTEST|PASS
```

真跑命令：`E:\Python313\python.exe -X utf8 F:\Daodao\tools\界面\跨线程判据.py`

```
PASS T1 无同步 Invoke 阻塞 | syncInvoke=0
FAIL T2 后台/网络线程不直接写 UI 状态 | bgWriteLines=20 threads=30 MusicPlay×5行,PoseCmd×12行,SetSpecies×3行
FAIL T3 BeginInvoke 调用点有句柄/异常防护 | total=37 tryGuarded=35 handleGuarded=2 unguarded=2 LearnCmd:L2452,StoryCmd:L2460
FAIL T4 BeginInvoke 回调入口检查 IsDisposed/Disposing | guarded=0/37 PumpTick:L216,Push:L1568,NoteApiCore:L1911,PushChat:L2351,SetChatMode:L2367,ThinkCmd:L2407…
FAIL T5 BeginInvoke 委托体本地 try/catch 包裹 | localCatch=0/37 全局兜底=1(ThreadException=True,UnhandledException=True) 缺=PumpTick:L216,Push:L1568,NoteApiCore:L1911,PushChat:L2351,SetChatMode:L2367,ThinkCmd:L2407…
PASS T6 关闭路径不阻塞且停泵/守卫 | pump=True wake=True stopwake=True block=False pumpGuard=True
THREADCHK|checks=6|pass=2|fail=4|FAIL|beginInvoke=37|syncInvoke=0|unguarded=2|cbGuard=0|bgWriteLines=20|localCatch=0|globalHandler=1
rc=1
```

连续两次真跑输出完全一致（`SAME=True`，rc 均为 1），确定性通过。

## 六、查出的问题与处理

1. **Q-342（P2，open）**：HTTP/后台线程直接写 UI 状态 `bgWriteLines=20`。`PoseCmd`（12 行）、`SetSpecies`（3 行）、`MusicPlay`（5 行，含 ThreadPool 回调 `m2.actHold`）在 HTTP `Handle` 线程被直接调用时绕过 `BeginInvoke`。可执行第一步：新增 `UiPost(Action)` 帮助函数（入口先查 `IsDisposed/!IsHandleCreated`，再 `BeginInvoke` 并包 `try/catch`），把 `PoseCmd` 状态赋值、`SetSpecies`、`MusicPlay` 的 UI 写入与 `m2.actHold` 全部收进 `BeginInvoke` 委托；下一产品轮复跑 T2 期望 0 行。
2. **Q-343（P2，open）**：`BeginInvoke` 关闭竞态与异常三层缺守卫。T3 `unguarded=2`（`LearnCmd`、`StoryCmd` 无 try/句柄守卫）；T4 `cbGuard=0/37`（所有委托入口未查 `IsDisposed/Disposing/IsHandleCreated`）；T5 `localCatch=0/37`（所有委托体未整体 `try/catch`；`Application.ThreadException` 全局兜底虽在，但官方称此时应用处于未知状态）。可执行第一步：统一用 `UiPost` 封装/替换 37 处 `BeginInvoke`，入口检查 `IsDisposed || Disposing || !IsHandleCreated` 返回，外层 `try/catch`，委托体整体 `try/catch`；至少先补 `LearnCmd`/`StoryCmd` 与 `PumpTick` 回调。
3. **T1/T6 现有优点**：全项目没有同步 `Invoke` 阻塞（无死锁型 Invoke）；`OnFormClosing` 已释放 `pump`、置 `wakeOn=false`、停 wake 子进程；`PumpTick` 已有 `IsDisposed || !IsHandleCreated` 守卫，关闭路径本身无阻塞等待。

## 七、没做的

- 没改 `pet.cs`、没重编 exe/APK、没发线上版本（本轮边界是只学与判据）；Q-342、Q-343 只登记未修。
- 没做运行时动态复现（需要起 WinForms 主程序，用多线程高频打 `/pose`、`/species`、`/music`，并在请求中途 `Close()` 复现竞态/异常对话框）；T1–T6 目前是静态源码判据。
- 没检查 `noteTimer` 等 `System.Windows.Forms.Timer` 的 `Stop()/Dispose()`（`OnFormClosing` 只处理了 `pump`；Forms.Timer 依赖消息循环，关闭后不再 tick，但作为句柄/资源释放项留待第52类）。
- 没覆盖 `async/await` 上下文捕获与 `ConfigureAwait(false)`（`pet.cs` 目前没有 `async`/`await`，本类未设相关判据）。
- 没修改 `输入法判据.py`、`焦点判据.py` 或归档脚本；T1–T6 未接入每日定时自动跑。
- 没验证 `Q-341` 高 DPI 方案（仍留给产品轮）。

## 八、下一轮

- 产品轮优先修 **Q-341**（PerMonitorV2 配置与混合 DPI 实测）、**Q-342/Q-343**（跨线程 UI 封送、BeginInvoke 三层守卫）后再动界面线程代码。
- 若仍只学与判据，排 **第52类：WinForms 定时器与 IDisposable 释放判据**：核查 `System.Windows.Forms.Timer`（`memTimer/briefTimer/learnTimer/noteTimer/modeWatch/slideTimer`）与 `System.Threading.Timer pump`、局部 `Timer` 的 `Stop()/Dispose()`、事件解绑及 `OnFormClosing/Dispose` 释放顺序（与第51类关闭竞态相邻但不重复）。
- 第49类遗留候选仍保留：把 `tools\学习\判据变异自检.py` 扩到 `歌词判据.py` 与 `结构判据.py`。
