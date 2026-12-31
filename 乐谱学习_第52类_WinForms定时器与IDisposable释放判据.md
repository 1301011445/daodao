# 乐谱学习 · 第52类：WinForms 定时器与 IDisposable 释放判据

- 学习日期：2026-12-31
- 类型：技术学习 + 真判据（只学不改产品；未改 pet.cs / exe / apk / 线上）
- 判据脚本：`F:\Daodao\tools\界面\定时器释放判据.py` v1.0（D1–D6，带 `--selftest`）
- 被检查对象：`F:\Daodao\src\桌面分身\pet.cs`
- 涉及问题：Q-347、Q-348、Q-349（新登记；Q-347 P2、Q-348 P3、Q-349 P2，均 open）
- 真跑输出存档：`F:\Daodao\学习归档\定时器释放判据_20261231.txt`

## 一、学到的可验证结论

1. **`System.Windows.Forms.Timer` 是 `Component`（`IDisposable`）+ 单线程**：它专为「UI 线程执行处理」的单线程环境设计，要求用户代码有可用的 UI 消息泵，并且**始终从同一线程运行**（或把调用封送到另一个线程）；「Windows 窗体 Timer 组件是单线程的，精度限制为 55 毫秒」。它的 `Dispose(Boolean)` 填的是「释放计时器使用的内存以外的资源」，`Dispose()` 继承自 `Component`（释放该组件使用的所有资源）。来源：Microsoft Learn《Timer 类 (System.Windows.Forms)》《Component.Dispose 方法》。
2. **`Start()`＝开、`Stop()`＝关、`Enabled` 是同一件事的开关**：`Enabled` 为 `true` 且 `Interval` > 0 时按 `Interval` 触发 `Tick`；类文档原话「提供用于设置间隔以及启动和停止计时器的方法」。只 `Stop()` 只是不触发，不等于释放（`Component` 仍持有窗口句柄/委托链），**既停必释**才不留句柄。来源：Microsoft Learn《Timer 类 (System.Windows.Forms)》《Timer.Stop 方法》。
3. **`System.Threading.Timer` 的 `Dispose()` 返回后仍可能有回调在跑**：官方备注「不再需要计时器时，请使用 Dispose 方法释放计时器持有的资源。请注意，调用 Dispose() 方法重载后，可能会发生回调，因为计时器队列回调由线程池线程执行。可以使用 Dispose(WaitHandle) 方法重载等待所有回调完成」；`Dispose(WaitHandle)`「计时器在当前排队的所有回调完成之前不会释放」。另外「只要使用 Timer，就必须保留对它（Timer）的引用……Timer 仍然处于活动状态的事实不会阻止收集它」——所以 `pump` 必须挂字段而不是局部变量。来源：Microsoft Learn《Timer 类 (System.Threading)》《Timer.Dispose 方法 (System.Threading)》。
4. **`Dispose` 必须幂等、可重复调用**：官方 Dispose 模式要求「Dispose 方法应是幂等的，这样可以多次调用该方法，而不会引发异常。此外，Dispose 的后续调用不应执行任何操作」；`IDisposable.Dispose` 警告也说「对象必须忽略第一次调用后的所有调用……不得导致异常」。落到代码上：`if (x != null) x.Dispose()` 外面再套 `try/catch` 的写法是对的（本项目 `pump` 就是这么写的）。来源：Microsoft Learn《实现 Dispose 方法》《IDisposable.Dispose 方法》。
5. **`Threading.Timer` 回调必须可重入**：同一条文档说「计时器执行的回调方法应重新进入，因为它在 ThreadPool 线程上调用。如果计时器间隔小于执行回调所需的时间……可以在两个线程池线程上同时执行回调」。本项目 `PumpTick` 用 `pumpBusy` 忙标志 + `IsDisposed || !IsHandleCreated` 守卫，正是对这条的落实（D1 PASS）。来源：Microsoft Learn《Timer 类 (System.Threading)》。
6. **关闭路径的释放顺序**：先停线程池泵（`pump.Dispose()`，它不再排新回调）→ 再交 `base.OnFormClosing(e)` 让窗体走 `Dispose` 释放子控件/句柄（`Form.Dispose(bool)` 会释放 `components` 容器里的组件）。注意：`new Timer()` 不挂 `components` 容器就不会被窗体自动释放，必须在关闭路径自己 `Stop()+Dispose()`。来源：Microsoft Learn《Timer 类 (System.Windows.Forms)》（`Timer(IContainer)` 构造才是挂容器）、《Component.Dispose 方法》。
7. **WinForms `Timer.Tick` 里抛出的异常算 untrapped**：它会走 `Application.ThreadException`（第51类已引：官方说此时应用可能处于未知状态）。所以每个 `Tick` 委托体应整体 `try/catch`，而不是指望全局 handler 兜底。来源：Microsoft Learn《Application.ThreadException 事件》（第51类文档已引）。

## 二、对 `pet.cs` 的真静态审计

- **Forms.Timer 字段 7 个**（`L157 anim`、`L349 memTimer`、`L350 briefTimer`、`L351 learnTimer`、`L352 noteTimer`、`L368 modeWatch`、`L369 slideTimer`）：
  - 在用 4 个：`anim`（`anim = new Timer()` L3620，`anim.Tick += new EventHandler(OnTick)` L3628，`anim.Start()` 已注释停用、改由 `pump` 驱动）、`noteTimer`（L3669，60000ms）、`slideTimer`（L4334，16ms，滑动用）、`modeWatch`（L4394，900ms，防抖探头）。
  - **死声明 3 个**：`memTimer`、`briefTimer`、`learnTimer` 全文 `refs=1`（只有声明那一行），从未 `new`、从未挂 `Tick`。
- **`OnFormClosing`（L13501）只释放了 `pump`**：`timeEndPeriod(1)` → `pump.Dispose()` → `wakeOn=false; StopWakeProc()` → `SavePos()` → `base.OnFormClosing(e)`。**4 个在用 Forms.Timer 字段一个都没 `Stop()`/`Dispose()`**（`closed=0/4`）；`anim.Stop()` 只在右键退出 `MenuExit`（L9164）里出现过，`Application.Exit()` 之前停一下，未 `Dispose`。
- **`System.Threading.Timer pump`**：`pump = new System.Threading.Timer(PumpTick, null, 10, 10)`（L3638，字段 L206），`OnFormClosing` 里 `if (pump != null) pump.Dispose()`，`PumpTick` 入口 `if (IsDisposed || !IsHandleCreated) return;` → **D1 PASS**。
- **局部 Forms.Timer 13 个**（`bmTimer` L3604、`ut` L3654、`gt` L3681、`wk` L3696、`hg` L3711、`gh` L3729、`aut` L3744、`wk` L3758、`st1` L3782、`st2` L3797、`sv` L3814、`sv0` L3822、`tclose` L8378）：
  - 一次性 8 个：7 个 Tick 里 `Stop()`+`Dispose()` 齐全（`bmTimer`、`ut`、`gt`、`wk`、`gh`、`st1`、`sv0`）；**`tclose`（L8378，12 秒自动关简报窗）Tick 里只 `tclose.Stop()` 没 `Dispose()`** → D4 1 处 FAIL。
  - 循环 5 个：`hg`（L3711，40 分钟招呼）、`aut`（L3744，4 小时查更新）、`wk`（L3758，1 小时学习）、`st2`（L3797，52 分钟讲故事）、`sv`（L3814，5 分钟音量复查）——Tick 里既不 `Stop()` 也不 `Dispose()`，且**只挂在局部变量上，关闭路径够不着**（`loopLocals=5`）→ D5 FAIL。
- **Tick 订阅共 17 处**（13 个局部 + `anim`/`noteTimer`/`modeWatch`/`slideTimer` 4 个字段）：**仅 1 处**（`wk` L3760，内层自己带 `try`）整体 `try/catch` 包裹，**16 处裸奔**（`bmTimer:L3606、anim:L3628、ut:L3656、noteTimer:L3672、gt:L3683、wk:L3698、hg:L3713、gh:L3731…`）→ D6 FAIL。

## 三、判据设计（D1–D6）

| 编号 | 判据 | 通过条件（阈值写清） | 当前结果 |
|---|---|---|---|
| D1 | `Threading.Timer pump` 关闭释放 + 回调守卫 | `new System.Threading.Timer(PumpTick…)` 存在；`OnFormClosing` 含 `pump.Dispose()`；`PumpTick` 体含 `IsDisposed` 且含 `IsHandleCreated` | PASS：`created=1 dispose=1 guard=1` |
| D2 | Forms.Timer 在用字段在 `OnFormClosing` 停/释 | 每个在用字段（`anim/noteTimer/modeWatch/slideTimer`）在 `OnFormClosing` 内有 `Stop()` 或 `Dispose()`（或 `Enabled=false`）；未停未释 = 0 | **FAIL**：`closed=0/4`（未停：anim,noteTimer,modeWatch,slideTimer） |
| D3 | Timer 字段无死声明 | 声明的 Timer 字段引用数 >1（被 `new` 或被使用）；死声明 = 0 | **FAIL**：`dead=3`（memTimer,briefTimer,learnTimer） |
| D4 | 一次性局部 Timer「既停必释」 | Tick 内含 `X.Stop()` 的局部 Timer，Tick 内必须同时有 `X.Dispose()`；停而未释 = 0 | **FAIL**：`oneShot=8 ok=7`，停而未释 = `tclose:L8378` |
| D5 | 循环型局部 Timer 不得只挂局部变量 | Tick 内既无 `Stop` 也无 `Dispose` 的局部 Timer（关闭路径够不着）= 0 | **FAIL**：`loopLocals=5`（hg:L3711,aut:L3744,wk:L3758,st2:L3797,sv:L3814） |
| D6 | Tick 委托体整体 `try/catch` 包裹 | 每个 `X.Tick +=` 的委托体（或 `EventHandler` 指向的方法体）整体以 `try { … } catch` 开头；未包裹 = 0 | **FAIL**：`ticks=17 unwrapped=16` |

判定门槛：6/6 PASS 才算定时器资源生命周期合格；任一 FAIL 退出码 1，并保留真实输出与问题登记。`--selftest`：好夹具 6/6 PASS、坏夹具 0/6 PASS（`SELFTEST|PASS`），证明判据不是空转。

## 四、权威来源

- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.timer?view=windowsdesktop-9.0
- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.timer?redirectedfrom=MSDN&view=windowsdesktop-10.0
- https://learn.microsoft.com/zh-cn/dotnet/api/system.threading.timer?view=net-9.0
- https://learn.microsoft.com/fil-ph/dotnet/api/system.threading.timer.dispose?view=net-6.0
- https://learn.microsoft.com/zh-cn/dotnet/standard/garbage-collection/implementing-dispose?redirectedfrom=MSDN
- https://learn.microsoft.com/zh-cn/dotnet/api/system.idisposable.dispose?view=net-10.0
- https://learn.microsoft.com/EN-us/dotnet/standard/design-guidelines/dispose-pattern

## 五、真跑输出

自检（`--selftest`，好夹具 6/6，坏夹具 0/6）：

```
SELFTEST good=6/6 bad=0/6 ok
-- GOOD
PASS D1 Threading.Timer pump 关闭释放 + PumpTick 双守卫 | created=1 dispose=1 guard=1
PASS D2 Forms.Timer 在用字段在 OnFormClosing 停/释 | closed=2/2 closed=anim,slideTimer 未停=无
PASS D3 Timer 字段无死声明 | dead=0 无
PASS D4 一次性局部 Timer 既停必释（Tick 内 Stop 且 Dispose） | oneShot=1 ok=1 停而未释=无
PASS D5 循环型局部 Timer 不得只挂局部变量（关闭路径须够得着） | loopLocals=0 无
PASS D6 Tick 委托体整体 try/catch 包裹 | ticks=3 unwrapped=0
-- BAD
FAIL D1 … created=1 dispose=0 guard=0
FAIL D2 … closed=0/1 未停=anim
FAIL D3 … dead=1 memTimer
FAIL D4 … oneShot=1 ok=0 停而未释=tc:L13
FAIL D5 … loopLocals=1 hg:L10
FAIL D6 … ticks=3 unwrapped=3 anim:L8,hg:L11,tc:L14
SELFTEST|PASS
```

真跑命令：`E:\Python313\python.exe -X utf8 F:\Daodao\tools\界面\定时器释放判据.py`

```
PASS D1 Threading.Timer pump 关闭释放 + PumpTick 双守卫 | created=1 dispose=1 guard=1
FAIL D2 Forms.Timer 在用字段在 OnFormClosing 停/释 | closed=0/4 closed=无 未停=anim,noteTimer,modeWatch,slideTimer
FAIL D3 Timer 字段无死声明 | dead=3 memTimer,briefTimer,learnTimer
FAIL D4 一次性局部 Timer 既停必释（Tick 内 Stop 且 Dispose） | oneShot=8 ok=7 停而未释=tclose:L8378
FAIL D5 循环型局部 Timer 不得只挂局部变量（关闭路径须够得着） | loopLocals=5 hg:L3711,aut:L3744,wk:L3758,st2:L3797,sv:L3814
FAIL D6 Tick 委托体整体 try/catch 包裹 | ticks=17 unwrapped=16 bmTimer:L3606,anim:L3628,ut:L3656,noteTimer:L3672,gt:L3683,wk:L3698,hg:L3713,gh:L3731…
TIMERCHK|checks=6|pass=1|fail=5|FAIL|formsFields=7|usedFields=4|closedFields=0|deadFields=3|locals=13|oneShot=8|oneShotOk=7|loopLocals=5|ticks=17|tickUnwrapped=16|pumpDispose=1|pumpGuard=1
rc=1
```

## 六、查出的问题与处理

1. **Q-347（P2，open）**：Forms.Timer 关闭路径不释放——D2 在用字段 `closed=0/4`；D5 循环局部 5 个（`hg/aut/wk/st2/sv`）挂局部变量、关闭路径够不着；D4 `tclose`（L8378）停而未释。可执行第一步：`OnFormClosing` 里在 `pump.Dispose()` 之前逐个 `try { anim.Stop(); anim.Dispose(); } catch { }` 同样处理 `noteTimer/modeWatch/slideTimer`；把 5 个循环局部提升为字段并在关闭路径停/释；`tclose` Tick 里 `Stop()` 后补 `Dispose()`；下一产品轮复跑期望 D2/D4/D5 = 0。
2. **Q-348（P3，open）**：D3 死字段 3 个 `memTimer/briefTimer/learnTimer`（`refs=1`，只声明未用）。可执行第一步：直接删掉三行声明；复跑 D3 期望 `dead=0`。
3. **Q-349（P2，open）**：D6 Tick 委托 17 处中 16 处未整体 `try/catch`（仅 `wk:L3760` 内层带 try）。可执行第一步：给 4 个字段级 Tick（`anim` 的 `OnTick` 体、`noteTimer`、`modeWatch`、`slideTimer`）与高频局部 Tick 各包一层 `try { … } catch { }`；下一产品轮复跑期望 `tickUnwrapped=0`。
4. **D1 现有优点**：线程池泵 `pump` 是字段（有引用、不会被误回收），关闭路径 `if (pump != null) pump.Dispose()` 幂等+try 包裹，`PumpTick` 入口 `IsDisposed || !IsHandleCreated` 双守卫。按第51类 T6「关闭路径不阻塞」的口径，**不**建议在 UI 线程用 `Dispose(WaitHandle)` 去等回调（会阻塞关闭），靠双守卫挡即可。

## 七、没做的

- 没改 `pet.cs`、没重编 exe/APK、没发线上版本（本轮边界是只学与判据）；Q-347/Q-348/Q-349 只登记未修。
- 没做运行时动态复现（需起 WinForms 主程序，统计关闭时 `Tick` 是否还进、句柄数是否回落）；D1–D6 目前是静态源码判据。
- 没检查 `System.Timers.Timer`（`pet.cs` 没有用它）与 `Stopwatch`（`animClock` 非 IDisposable、无句柄，不在本类范围）。
- 没查 `Tick` 事件解绑（`Tick -=`）：`pet.cs` 里全部是闭包/方法组直接挂，窗体 `Dispose` 后随委托链释放；如需严格解绑可留作后续类。
- 没把 `定时器释放判据.py` 接入每日自动跑；没动 `跨线程判据.py`、`输入法判据.py`、`焦点判据.py`。

## 八、下一轮

- 产品轮优先修 **Q-341**（PerMonitorV2）、**Q-342/Q-343**（跨线程 UI 封送与 BeginInvoke 三层守卫）、**Q-347/Q-349**（Forms.Timer 关闭停/释、Tick 整体 try/catch）、**Q-348**（删死字段）后再动界面线程代码。
- 若仍只学与判据，排 **第53类候选**：① WinForms `Form.Dispose(bool)` 与嵌套控件/画刷/字体释放顺序（接第1类池化对象 Q-310）；② `FileStream`/`RegistryKey`/`Process` 句柄的 `using`/Dispose 判据（pet.cs 里 `RegistryKey k` 有 `k.Close()`，可做静态审计）；③ `async/await` 缺失下的 `Task`/`ThreadPool` 异常观测（接第51类）。
- 第49类遗留候选仍保留：把 `tools\学习\判据变异自检.py` 扩到 `歌词判据.py` 与 `结构判据.py`。
