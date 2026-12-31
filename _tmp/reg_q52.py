# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, r"F:\Daodao\tools")
import 问题库

items = [
    ("pet.cs Forms.Timer 关闭路径不释放：4 个在用字段未停未释、5 个循环局部计时器够不着、tclose 停而未释（TIMERCHK D2/D4/D5）",
     "2026-12-31 第52类学习", "P2",
     "第52类 定时器释放判据.py 真跑 TIMERCHK 1/6 FAIL：D2 closed=0/4（anim/noteTimer/modeWatch/slideTimer 未在 OnFormClosing Stop/Dispose）；D5 循环局部 5 个（hg:L3711/aut:L3744/wk:L3758/st2:L3797/sv:L3814）挂局部变量关闭路径够不着；D4 tclose:L8378 Tick 内只 Stop 未 Dispose。D1 pump.Dispose()+PumpTick 双守卫 PASS。",
     "timer_release_close_path"),
    ("pet.cs 声明未用 Timer 死字段 3 个（memTimer/briefTimer/learnTimer）（TIMERCHK D3）",
     "2026-12-31 第52类学习", "P3",
     "第52类 定时器释放判据.py D3 dead=3：System.Windows.Forms.Timer memTimer(L349)/briefTimer(L350)/learnTimer(L351) 仅声明 refs=1，从未 new 也未使用。",
     "timer_dead_fields"),
    ("pet.cs 17 个 Forms.Timer Tick 委托 16 个未整体 try/catch（TIMERCHK D6）",
     "2026-12-31 第52类学习", "P2",
     "第52类 定时器释放判据.py D6：ticks=17 unwrapped=16（仅 wk:L3760 内层 try 包裹）；Tick 抛异常算 untrapped，走 Application.ThreadException，官方称此时应用可能处于未知状态。",
     "timer_tick_unwrapped"),
]
for title, src, sev, note, key in items:
    r = 问题库.register(title, 来源=src, 严重度=sev, 说明=note, key=key)
    print(r.get("id"), r.get("新建"), r.get("说明"), title[:30])
