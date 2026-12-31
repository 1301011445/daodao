# 乐谱学习 · 第50类：WinForms 输入对话框的 IME 与高 DPI 判据

- 学习日期：2026-12-31
- 类型：技术学习 + 真判据（只学不改产品；未改 pet.cs / exe / apk / 线上）
- 判据脚本：`F:\Daodao\tools\界面\输入法判据.py` v1.0（I1–I6）
- 被检查对象：`F:\Daodao\src\桌面分身\pet.cs`、`pet.manifest`、`app.config`（不存在）
- 涉及问题：Q-341（新登记，P2，open）

## 一、学到的可验证结论

1. **中文输入不是应用自己画候选窗，IME 走系统 TSF 中介**：Windows 在应用启动时把用户当前选中的 IME DLL 加载进同一进程/应用容器，IME 按进程的 DPI 感知级别运行；应用必须把自身 DPI 感知声明正确，才能让输入框和 IME 候选窗缩放一致。来源：Microsoft Learn《输入法编辑器 (IME) 要求》《Windows 上的高 DPI 桌面应用程序开发》。
2. **System DPI 感知在多屏混合缩放下会被位图拉伸**：`dpiAware=true` 只是系统 DPI 感知，应用移到不同缩放比例的显示器时 Windows 对整窗做位图拉伸，输入框与候选窗都发糊；官方推荐 Per-Monitor V2。来源：Microsoft Learn《Windows 上的高 DPI 桌面应用程序开发》。
3. **WinForms 普通中文输入框不需要强行 `ImeMode.On`**：`Form` 的 `ImeMode` 默认是 `NoControl`，用户可自行切换除非程序设成 `Disable`；只有纯数字等特殊输入框才建议 `Off`。所以判据只卡 `Off`/`Disable` 违规，不把“没写 On”判失败。来源：Microsoft Learn《Control.ImeMode Property》《ImeMode 枚举》。
4. **Enter 提交应交给 `Form.AcceptButton`，不要在输入框 `KeyDown`/`KeyPress` 里抢**：`KeyDown` 对应物理键、`KeyPress` 对应字符输入；`AcceptButton` 是窗体标准提交路径，且多行/`AcceptsReturn=true` 文本框才会截获 Enter。输入对话框保持单行 + `AcceptButton`，可让 IME 组合阶段先由输入法处理回车。来源：Microsoft Learn《Form.AcceptButton 属性》《键盘输入概述》。
5. **提交后读 `TextBox.Text` 整串即可拿到已上屏文本**：不需要用 `KeyChar` 手工拼串（那会漏掉 IME 组合提交的汉字）；在 `ShowDialog() == DialogResult.OK` 后直接读 `tb.Text`。来源：Microsoft Learn《TextBox 类》《Control.ImeMode Property》。
6. **.NET Framework 4.7+ 的 WinForms 高 DPI 要 opt-in**：在 app.config 加 `<System.Windows.Forms.ApplicationConfigurationSection><add key="DpiAwareness" value="PerMonitorV2" /></...>`，并在 manifest 声明 Windows 10 `supportedOS`；旧式只写 manifest 的做法官方已不推荐（会覆盖 app.config）。来源：Microsoft Learn《高 DPI 支持 - Windows Forms》。

## 二、判据设计（I1–I6）

| 编号 | 判据 | 通过条件（阈值写清） | 当前结果 |
|---|---|---|---|
| I1 | 输入框可编辑且不做密码掩码 | 输入对话框中 `new TextBox()` ≥1；TextBox 上 `ReadOnly=true`、`Enabled=false`、`UseSystemPasswordChar`/`PasswordChar` 违规=0 | PASS：输入框 2，违规 0 |
| I2 | 未显式禁用/关闭 IME | 全部输入对话框与 pet.cs 中 `ImeMode.Off`/`ImeMode.Disable` 违规=0；未写时按 Form 默认 `NoControl` 继承计 | PASS：违规 0，显式 0，继承默认 2 |
| I3 | 回车提交走 AcceptButton 且不抢键 | 2/2 输入对话框设置 `AcceptButton`；输入框上 `KeyDown +=`/`KeyPress +=` 处理=0 处 | PASS：AcceptButton 2/2，按键处理 0 |
| I4 | 单行输入不拦截 Enter | `Multiline=true`、`AcceptsReturn=true` 违规=0 处 | PASS：违规 0 |
| I5 | 按 Text 整体取串 | 2/2 在 `DialogResult.OK` 分支读 `TextBox.Text`；`KeyChar` 手工拼串=0 处 | PASS：2/2，KeyChar 0 |
| I6 | 声明 PerMonitorV2（IME 候窗高 DPI） | `pet.manifest` 的 `<dpiAwareness>` 或 `app.config` 的 `DpiAwareness` 至少一处含 `PerMonitorV2` | **FAIL**：只有 `dpiAware=true`，`dpiAwareness=无`，`app.config=无` → 系统 DPI 感知（System） |

判定门槛：6/6 PASS 才算输入对话框 IME/高 DPI 合格；任一 FAIL 退出码 1，并保留真实输出与问题登记。

## 三、权威来源

- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.imemode?redirectedfrom=MSDN&view=windowsdesktop-10.0
- https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.control.imemode?view=windowsdesktop-3.1
- https://learn.microsoft.com/zh-cn/windows/apps/develop/input/input-method-editor-requirements
- https://learn.microsoft.com/zh-cn/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows
- https://learn.microsoft.com/zh-cn/dotnet/desktop/winforms/high-dpi-support-in-windows-forms
- https://learn.microsoft.com/zh-cn/dotnet/desktop/winforms/input-keyboard/overview?redirectedfrom=MSDN&view=netframeworkdesktop-4.8
- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.form.acceptbutton?view=windowsdesktop-10.0

## 四、真跑输出

命令：`E:\Python313\python.exe -X utf8 F:\Daodao\tools\界面\输入法判据.py`

```
PASS I1 输入框可编辑且不做密码掩码 | 输入框=2 违规=0 无
PASS I2 未显式设 ImeMode.Off/Disable | 违规=0 显式=0 继承默认=2
PASS I3 回车走 AcceptButton 且输入框无按键拦截 | AcceptButton=2/2 缺=无 按键处理=0
PASS I4 单行文本不设 Multiline/AcceptsReturn | 违规=0 无
PASS I5 OK 后按 Text 整体取串且无 KeyChar 拼串 | 有=2/2 缺=无 KeyChar=0
FAIL I6 PerMonitorV2 声明（IME 候选窗高 DPI） | dpiAware=true|dpiAwareness=无|app.config=无
IMECHK|checks=6|pass=5|fail=1|FAIL|inputs=2|dpi=System
rc=1
```

## 五、查出的问题与处理

1. **Q-341（P2，open）**：`pet.manifest` 只有 `<dpiAware>true</dpiAware>`，属于 System DPI 感知；没有 `<dpiAwareness>PerMonitorV2</dpiAwareness>`，`src\桌面分身` 下也没有 `app.config`。按 Microsoft Win32 高 DPI 文档，窗口跨不同缩放比显示器时会被位图拉伸，输入对话框里的文字和 IME 候选窗会糊。已通过 `问题库.py` 登记（Q-341），本轮按“只做学习与判据”不改 manifest / app.config / pet.cs / exe / apk / 线上。
   - **可执行第一步**：新增 `src\桌面分身\app.config`（`DpiAwareness=PerMonitorV2`），在 `pet.manifest` 补 Windows 10 `supportedOS` 与 `<dpiAwareness>PerMonitorV2</dpiAwareness>`，编译脚本把 app.config 复制为 `道.exe.config`；重编后在 100%+150% 混合缩放双屏实测输入框和候选窗，再上线。
2. **现有两个输入对话框的 IME 行为本身是安全的**：`AskText(string,string)`（翻译等）与 `AskText(string)`（对话）都用单行 `TextBox`、`AcceptButton=ok`、`ActiveControl=tb`、`DialogResult.OK` 后读 `tb.Text`，没有 `KeyDown/KeyPress` 抢回车，也没设 `ImeMode.Off/Disable`。所以 I1–I5 全 PASS，唯一缺口是 I6 高 DPI 声明。

## 六、没做的

- 没改 `pet.manifest`、没新增 `app.config`、没改 `pet.cs`、没重编 exe/APK、没发线上版本（本轮边界是只学与判据）。
- 没在真机 100% + 150% 混合缩放双屏上抓图验证 IME 候选窗缩放，I6 只是静态清单检查。
- 没做真实中文输入法组合过程的自动化测试（IME 组合键/候选窗截屏）；I1–I5 是静态判据。
- 没把 `ImeMode.On` 设为硬指标：按官方文档普通中文输入框保持默认（NoControl）即可，强行 On 反而可能干扰英文输入。
- 没给 `输入法判据.py` 做变异自检（正/负夹具），也未接入每日自动跑。

## 七、下一轮

- 产品轮优先修 **Q-341**（PerMonitorV2 配置 + 混合 DPI 真机复测）后再改高 DPI 相关代码。
- 若仍只学与判据，排 **第51类：WinForms 跨线程更新 UI（InvokeRequired/BeginInvoke 与窗体关闭竞态）**，检查 `pet.cs` 后台线程回调是否直接碰控件、关闭时是否 `Invoke` 死锁/句柄已释放。
- 第49类遗留候选仍可做：把 `判据变异自检.py` 扩到 `歌词判据.py` 与 `结构判据.py`。
