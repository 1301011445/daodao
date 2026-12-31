# 乐谱学习 · 第48类：桌面端 WinForms 焦点判据

- 学习时间：2026-12-31
- 类型：技术学习·只读判据（未改 `pet.cs` / exe / apk / 线上版本）
- 判据脚本：`F:\Daodao\tools\界面\焦点判据.py` v1.0（F1–F6）
- 扫描对象：`F:\Daodao\src\桌面分身\pet.cs`

## 一、学到的可验证结论

1. **对话框要有默认按钮与取消按钮**：WinForms `Form.AcceptButton` 是 Enter 触发的按钮，`Form.CancelButton` 是 Esc 触发的按钮；两者必须是窗体上可见的 `IButtonControl`，否则按键不生效。来源：Microsoft Learn《Form.CancelButton Property》《Form Class》。
2. **对话框是安全的退出路径**：Windows 应用设计规范要求每个对话框至少有安全的 CloseButton 动作，可用 Esc 关闭；`CancelButton` 可让用户在任意控件有焦点时按 Esc 取消而不提交。来源：Microsoft Learn《对话框控件》。
3. **初始焦点不要靠 ShowDialog 前的 Focus()**：`Control.Focus()` 是面向自定义控件作者的低层方法，官方建议应用代码用 `Select()` 或 `ActiveControl` 给子控件设焦点；控件需可见且句柄已建，`ShowDialog` 前调用常返回 false。来源：Microsoft Learn《Control.Focus Method》。
4. **顶层提示窗不得抢焦点**：`Form.ShowWithoutActivation` 返回 true 时显示不激活窗口，适合信息弹窗/工具浮窗；默认 false 会抢走当前窗口输入焦点，只能通过在自定义 Form 子类中重写该属性来改。来源：Microsoft Learn《Form.ShowWithoutActivation Property》《Win32 Activation and Focus》。
5. **激活与焦点是两件事**：激活是当前顶层窗口，焦点是接收键盘的控件；标题栏颜色只反映激活。避免抢焦点应尽量不改焦点，而是阻止窗口激活。来源：Microsoft Learn《Win32 Activation and Focus》。

可复用阈值：输入对话框 `AcceptButton` 覆盖 100%；模态窗体 Esc 路径覆盖 100%；输入对话框 `ActiveControl/Shown` 覆盖 100%；`ShowDialog` 前单独 `Focus()` 违规 0；`TopMost+Show()` 未防抢焦点 0；主窗口 `SW_SHOWNOACTIVATE` 使用 ≥1 且 `this.Activate()` = 0。

## 二、判据设计（F1–F6）

| 编号 | 判据 | 通过条件 | 当前结果 |
|---|---|---|---|
| F1 | 输入对话框设 AcceptButton | 每个含 TextBox 的 ShowDialog 方法有 `AcceptButton =` | PASS：有 2/2，缺 无 |
| F2 | 模态窗体 Esc 可关 | 每个 ShowDialog 方法有 `CancelButton =` 或 `KeyPreview = true` + `Keys.Escape` | FAIL：有 1/3，缺 MenuNotes、AskText |
| F3 | 输入对话框初始焦点明确 | 每个输入对话框有 `ActiveControl =` 或 `Shown +=` | FAIL：有 0/2，缺 AskText、AskText |
| F4 | 不得只靠 ShowDialog 前 Focus() | 输入对话框内 `.Focus()` 且无 `ActiveControl` 的数量 = 0 | FAIL：违规 1（AskText） |
| F5 | 顶层非模态弹窗不抢焦点 | `TopMost = true` 且 `.Show()` 的方法内必须有 `ShowWithoutActivation` 或 `SW_SHOWNOACTIVATE` | FAIL：TopMost+Show=2，违规 2（QuickInfo、SyncBubbleWindow） |
| F6 | 主窗口不抢焦点 | `ShowWindow(...SW_SHOWNOACTIVATE)` ≥1 且 `this.Activate()` = 0 | PASS：uses=3，this.Activate=0 |

## 三、权威来源

- https://learn.microsoft.com/zh-cn/dotnet/api/system.windows.forms.form.cancelbutton?redirectedfrom=MSDN&view=windowsdesktop-9.0
- https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.form?view=net-11.0
- https://learn.microsoft.com/en-us/dotnet/api/system.windows.forms.control?view=windowsdesktop-10.0
- https://learn.microsoft.com/zh-cn/windows/apps/design/controls/dialogs-and-flyouts/dialogs
- https://learn.microsoft.com/en-us/archive/blogs/jfoscoding/win32-activation-and-focus
- https://learn.microsoft.com/ja-jp/dotnet/api/system.windows.forms.form.showwithoutactivation?view=windowsdesktop-10.0

## 四、真跑输出

命令：`E:\Python313\python.exe -X utf8 F:\Daodao\tools\界面\焦点判据.py`

```
PASS F1 输入对话框设 AcceptButton | 有=2/2 缺=无
FAIL F2 模态窗体 Esc 可关 | 有=1/3 缺=MenuNotes,AskText
FAIL F3 输入对话框 ActiveControl/Shown 定初始焦点 | 有=0/2 缺=AskText,AskText
FAIL F4 不得只靠 ShowDialog 前 Focus() | 违规=1 AskText
FAIL F5 顶层非模态弹窗不抢焦点 | TopMost+Show=2 违规=2 QuickInfo,SyncBubbleWindow
PASS F6 主窗口 SW_SHOWNOACTIVATE 不抢焦点 | uses=3 this.Activate=0
FOCUSCHK|checks=6|pass=2|fail=4|FAIL|modal=3|input=2|popups=2
```

## 五、查出的问题与第一步改法

1. **F2/F3/F4 模态对话框键盘体验缺口（Q-332）**：`AskText(tip)` 没有取消按钮和 `CancelButton`，Esc 关不掉；`AskText(title,tip)` 在 `ShowDialog` 前只调 `tb.Focus()`，未设 `ActiveControl`；`MenuNotes` 没有 Esc 路径。第一步：`AskText(tip)` 加「取消」按钮并设 `f.CancelButton`、`f.ActiveControl = tb`；`MenuNotes` 设 `f.KeyPreview = true` 并在 KeyDown 里对 Escape 调 `f.Close()`。
2. **F5 顶层弹窗抢焦点（Q-333）**：`QuickInfo` 与 `SyncBubbleWindow` 都用 `new Form()` + `TopMost = true` + `f.Show()`。第一步：新增 `class NoActivateForm : Form { protected override bool ShowWithoutActivation { get { return true; } } }`，两处改用它。

两条已用 `问题库.py register` 登记为 Q-332、Q-333；修完需重编 exe 并复跑 `焦点判据.py` 至 6/6 PASS。

## 六、没做的

- 未改 `pet.cs`、exe、apk、线上版本（本轮只学习、建判据、登记问题；改 WinForms 需 csc 重编并走发版流程）。
- 未做真实键盘/鼠标实机点验：本次桌面工具无法操作用户会话中的「道」窗口（GCU 绑定到的是另一会话进程，已关闭并保持单进程），所以右键菜单/输入框/收起/拖动缩放五项目前只能靠脚本静态核对，未人工点过。
- 未检查 WinForms 的 Tab 顺序、焦点框对比度、屏幕阅读器名称；`焦点判据.py` 只做源码级静态判断。
- 未接入 `daily_sync.ps1` 或能力检查自动巡检。

## 七、下一轮

- 先修 Q-332/Q-333 重编 exe，复跑 `焦点判据.py` 期望 `FOCUSCHK|checks=6|pass=6|fail=0|PASS`。
- 学习排班下一轮可排第 48 类之外的新类（如桌面端 WinForms 输入法/焦点可见性），或补第8类六轮（Q-332/Q-333 正对应）落 `pet.cs`。
