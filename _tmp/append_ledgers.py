# -*- coding: utf-8 -*-
import io

def append_txt(p, block):
    raw = open(p, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    txt = raw.decode("utf-8-sig")
    if not txt.endswith("\n"):
        txt += "\n"
    txt += block
    with open(p, "wb") as f:
        f.write(txt.encode("utf-8-sig" if bom else "utf-8"))
    print("APPENDED", p, "bom=", bom, "len=", len(block))

# ---------- 1 练笔台账 ----------
lianbi = """
## 2026-12-31 《晚桂》
- 读：郁达夫《迟桂花》（1932，公版，17130 汉字，原文 创作学习\\原文\\迟桂花_20261231.txt）——①题眼晚出、极稀疏（「桂花」10 段、「迟桂花」4 处，前面一路只写香）；②一句天真的反问把难处化开，不写心理斗争；③同一处山看三遍，光一变景就变（夕阳→月夜→清晓）
- 技法落到本篇：①桂花只在 11 段出现、最长连缺 10 段，题眼「迟桂花」阿婆只说了 1 次（「迟桂花嘛，经得久」）；②阿棠说「我不读了」，阿婆不劝只答「等桂花开了再说」，花开那天阿棠问「怎么才开？」，阿婆答「它自己知道时辰」；③院墙边同一棵树看三遍——八月青叶/九月雨里撑伞/寒露清早一夜开满，第三遍把开篇的「金雨」原样放回，只把竹竿从阿婆手里换到阿棠手里
- 字数：1485 汉字｜段落 57｜均长 26｜对白 28 句全 ≤12 字（100%，最长 9 汉字）｜实物词 17 种 52 次｜意象「桂花」11 次、最长连缺 10 段｜短段 19｜动作代答段 3（意象缺席 3）
- 判据：NOVELW|checks=18|pass=18|fail=0|PASS（小说练笔判据 v1.7，新增 W14 意象段心理直说词 0 处；--image 桂花；输出存 F:\\Daodao\\学习归档\\练笔_晚桂_判据_20261231.txt）
- 阅读判据：NOVEL|checks=116|pass=116|fail=0|PASS
- 正文：F:\\Daodao\\小说\\练笔\\2026-12-31_晚桂.md
- 复现句：「等桂花开了再说」3 段（六婶问→对阿棠说→对收花老板说），首末相隔 28 段
- 首尾成环：首段「竹竿往树梢上一敲，沙沙一片响……落在亮晃晃的日头里，像下了一场带香气的雨」→ 末段「满树金黄。窗台上搁着那只玻璃罐，在日头里亮着」（光+气候成环）
- 改动记录：初稿 1245 汉字/55 段，v1.6 首跑 17/17 PASS；按上轮「压到 1500–1700」补写 4 处（树干刀痕、圩日人流、蚂蚁上树、花瓣落进领口）→ 1485 汉字/57 段；随后判据升 v1.7 加 W14，复跑 18/18 PASS
- 与前几轮不同：第一回写「桂花/迟开」；第一次题眼只出现一次、余下全靠香气和物象撑；第一次把童年画面原样放回结尾（只换一双手）
- 按上轮改法落实：①「高饱和回忆画面首尾各现一次」——开头金雨/结尾第二年八月满树金黄+窗台玻璃罐，中间用灰调现实磨损（八月未开、九月冷雨断枝、三百八十元杂费单、二十块一斤）；②对白单句压到 ≤10 字，实跑最长 9 汉字；③物链压到 2 件（竹竿 4 段 + 玻璃罐/罐 7 段），「等桂花开了再说」只 3 段
- 与规划对齐（05）：桂花树 + 玻璃糖罐可列「晚桂」信物候选（阿棠的杂费单 380 元）；本轮不改游戏/APK/线上
- 下轮改什么：①写稿试「题眼只点一次」的极限版：题字整篇只出现 1 次，其余用气味/声音替代；②给收花老板一个记得住的动作（抬秤前先在围裙上擦擦手）；③结尾别再落到「第二年」——试不跨年的收束
"""
append_txt(r"F:\Daodao\小说\练笔台账.md", lianbi)

# ---------- 2 收入台账 ----------
shouru = """
## 2026-12-31
- 无新增收入（本轮未上架、未成交、未改价；闲鱼未巡逻）。
- 推进：读郁达夫《迟桂花》（1932，公版，17130 汉字/176 段，原文 创作学习\\原文\\迟桂花_20261231.txt）；练笔《晚桂》1485 汉字/57 段，过 小说练笔判据.py v1.7（新增 W14 核心意象段不得出现心理直说词）18/18 PASS（蓄稿，暂未做商品）；阅读台账复跑 小说阅读判据.py --check 116/116 PASS。同日另完成第52类技术学习（WinForms 定时器与 IDisposable 释放判据，TIMERCHK 1/6 FAIL，登记 Q-347/Q-348/Q-349，未改 exe/apk/线上）。
- 下条线：产品 03 相关（10+11 高职高考打包链接、01/02 标题补「易错」）仍待闲鱼登录态与上架时机；本轮未动收入链路。
"""
append_txt(r"F:\Daodao\赚钱\收入台账.md", shouru)

# ---------- 3 学习台账 ----------
xuexi = """
[2026-12-31 20:52] 第52类（WinForms 定时器与 IDisposable 释放判据）| 已学并立判据 | 判据 tools\\界面\\定时器释放判据.py v1.0 D1–D6 真跑 TIMERCHK|checks=6|pass=1|fail=5|FAIL|formsFields=7|usedFields=4|closedFields=0|deadFields=3|locals=13|oneShot=8|oneShotOk=7|loopLocals=5|ticks=17|tickUnwrapped=16|pumpDispose=1|pumpGuard=1（D1 PASS pump.Dispose()+PumpTick 双守卫；D2 FAIL Forms.Timer 在用 4 字段 anim/noteTimer/modeWatch/slideTimer 在 OnFormClosing 未停未释；D3 FAIL 死字段 3 个 memTimer/briefTimer/learnTimer；D4 FAIL tclose:L8378 停而未释；D5 FAIL 循环局部 5 个 hg/aut/wk/st2/sv 关闭路径够不着；D6 FAIL 17 个 Tick 委托 16 个未整体 try/catch；--selftest PASS 好夹具 6/6、坏夹具 0/6）| 来源7（Microsoft Learn System.Windows.Forms.Timer 类 / Component.Dispose / System.Threading.Timer 类 / Timer.Dispose(WaitHandle) / 实现 Dispose 方法 / IDisposable.Dispose / Dispose Pattern）| 文档 乐谱学习_第52类_WinForms定时器与IDisposable释放判据.md | 登记 Q-347 P2、Q-348 P3、Q-349 P2 open | 只学不改 pet.cs/exe/apk/线上 | 归档 100 类缺口 0 | 下一轮 第53类候选（Form.Dispose(bool) 与画刷/字体释放顺序接 Q-310；RegistryKey/Process 句柄 using 判据；ThreadPool 异常观测）；产品轮先修 Q-341/Q-342/Q-343/Q-347/Q-349/Q-348
"""
append_txt(r"F:\Daodao\学习台账.txt", xuexi)

# ---------- 4 学习排班 ----------
paiban = """
[2026-12-31 20:52] 第52类（WinForms 定时器与 IDisposable 释放判据）| 已学 | 判据 tools\\界面\\定时器释放判据.py v1.0 D1–D6 真跑 TIMERCHK|checks=6|pass=1|fail=5|FAIL|formsFields=7|usedFields=4|closedFields=0|deadFields=3|locals=13|oneShot=8|oneShotOk=7|loopLocals=5|ticks=17|tickUnwrapped=16|pumpDispose=1|pumpGuard=1（D1 PASS；D2–D6 如实 FAIL，--selftest PASS）| 登记 Q-347/Q-348/Q-349 | 文档 乐谱学习_第52类_WinForms定时器与IDisposable释放判据.md | 未改 pet.cs/exe/apk/线上 | 下一轮 第53类候选（Form.Dispose(bool) 与画刷/字体释放顺序 / RegistryKey·Process 句柄 using / ThreadPool 异常观测）；产品轮先修 Q-341/Q-342/Q-343/Q-347/Q-349/Q-348 后复测 TIMERCHK 期望 6/6
"""
append_txt(r"F:\Daodao\学习排班.txt", paiban)

# ---------- 5 今日所学 ----------
jinri = """
[2026-12-31 20:52] 第52类：WinForms 定时器与 IDisposable 释放判据（7 来源 Microsoft Learn；定时器释放判据.py v1.0 TIMERCHK 1/6 FAIL，D1 pump 关闭释放+双守卫 PASS，D2 在用 4 字段关闭未停未释 / D3 死字段 3 / D4 tclose 停而未释 / D5 循环局部 5 / D6 16 个 Tick 未整体 try/catch；登记 Q-347/Q-348/Q-349；归档 100 类缺口 0；--selftest PASS；未改 pet.cs/exe/apk/线上）
[2026-12-31 20:52] 每日三件事·小说：读《迟桂花》（郁达夫 1932，17130 汉字）入 创作学习\\小说阅读台账.md，阅读判据 116/116 PASS；练笔《晚桂》1485 汉字/57 段过 小说练笔判据 v1.7（新增 W14 核心意象段不得出现心理直说词）18/18 PASS；旧稿回归 W14 命中 3 篇各 1 处（顶针/两角钱/窗还亮着，均「舍不得」）如实记录
"""
append_txt(r"F:\Daodao\今日所学.txt", jinri)

# ---------- 6 待优化 ----------
daiyouhua = """
[已办][学习轮][2026-12-31 20:52] 第52类 WinForms 定时器与 IDisposable 释放判据：新增 tools\\界面\\定时器释放判据.py v1.0（D1–D6，--selftest PASS 好夹具 6/6、坏夹具 0/6），真跑 pet.cs TIMERCHK|checks=6|pass=1|fail=5|FAIL|formsFields=7|usedFields=4|closedFields=0|deadFields=3|locals=13|oneShot=8|oneShotOk=7|loopLocals=5|ticks=17|tickUnwrapped=16|pumpDispose=1|pumpGuard=1：D1 PASS（pump 字段 + OnFormClosing pump.Dispose() + PumpTick IsDisposed/IsHandleCreated 双守卫）；D2 FAIL 在用 Forms.Timer 4 个（anim/noteTimer/modeWatch/slideTimer）在 OnFormClosing 未停未释；D3 FAIL 死字段 3 个（memTimer/briefTimer/learnTimer，refs=1）；D4 FAIL tclose:L8378 Tick 内只 Stop 未 Dispose；D5 FAIL 循环局部 5 个（hg/aut/wk/st2/sv）挂局部变量关闭路径够不着；D6 FAIL 17 个 Tick 委托 16 个未整体 try/catch（仅 wk:L3760）。登记 Q-347 P2、Q-348 P3、Q-349 P2；文档 乐谱学习_第52类_WinForms定时器与IDisposable释放判据.md；来源 7（Microsoft Learn）；归档 100 类缺口 0；输出存 学习归档\\定时器释放判据_20261231.txt；未改 pet.cs/exe/apk/线上。
下一轮（学习）：①产品轮先修 Q-341（PerMonitorV2）、Q-342/Q-343（跨线程 UI）、Q-347/Q-349（Forms.Timer 关闭停/释、Tick 包 try/catch）、Q-348（删死字段）后再动界面线程代码；②若仍只学与判据，排第53类候选：Form.Dispose(bool) 与画刷/字体释放顺序（接 Q-310）/ RegistryKey·Process 句柄 using 判据 / ThreadPool 异常观测。

[已办][每日三件事·小说轮][2026-12-31 20:52] ①阅读：读公版《迟桂花》（郁达夫 1932，17130 汉字/176 段，原文存 创作学习\\原文\\迟桂花_20261231.txt，来源中华典藏上下篇），3 条技法入 创作学习\\小说阅读台账.md（题眼晚出极稀疏 / 一句天真反问化开难处 / 同一处山看三遍光变景变），小说阅读判据 --check 116/116 PASS；②做事：练笔《晚桂》1485 汉字/57 段（小说\\练笔\\2026-12-31_晚桂.md），小说练笔判据.py 升 v1.7 —— 新增 W14 核心意象段不得出现心理直说词（意象段=含 --image 的段；PSY_W 21 词；阈值 0；附 verify_w14 自检：带词样本必报 FAIL、去掉必不报），《晚桂》18/18 PASS（W14 意象段 11 个、0 处）；v1.7 回归 21 篇旧稿（学习归档\\练笔_判据v17回归_20261231.txt）：9 篇 18/18 PASS、12 篇 FAIL，其中 10 篇是 v1.1–v1.5 期旧稿缺后加项（W2b/W5b/W9/W10/W13 等，顶针 同时带 W14），另 2 篇（两角钱、窗还亮着）只差 W14；W14 新增命中 3 篇各 1 处（《顶针》第4段、《两角钱》第49段、《窗还亮着》第10段，均「舍不得」），旧稿不回改、如实记为遗留；③台账：小说\\练笔台账.md、赚钱\\收入台账.md 已记；未上架、未成交、未动闲鱼/收入链路、未改 exe/apk/线上。
下一轮（每日三件事）：①写稿试「题眼只点一次」极限版 + 给收花老板一个记得住的动作（抬秤前在围裙上擦手）+ 结尾不跨年；②W14 遗留：3 篇旧稿各 1 处「舍不得」下轮可做微修样张（改词不改情节，改后复跑 18/18 并把改动写进台账）；③05 工序：桂花树+玻璃糖罐列「晚桂」信物候选，后续再落游戏 NPC/信物或漫画分镜；④产品 03 链接、闲鱼登录态仍未动。
"""
append_txt(r"F:\Daodao\待优化.txt", daiyouhua)
