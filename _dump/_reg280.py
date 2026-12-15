# -*- coding: utf-8 -*-
import importlib.util, os
p = r"F:\Daodao\tools\问题库.py"
spec = importlib.util.spec_from_file_location("qk", p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r1 = m.register(title="判据末行格式不统一，解析只能靠猜",
    来源="并行判据.py 修结论解析时发现", 严重度="P3",
    说明="八条判据末行三种写法：NAME|...|PASS/FAIL、SUMMARY PASS、SUMMARY|7/7|bad=0。并行器只能取末段词做启发式，新增判据容易误判。统一成 NAME|checks=n|pass=|fail=|PASS/FAIL。",
    key="judge-tail-format")
r2 = m.register(title="多模型建议没有自动验证闸，只能人工挑",
    来源="多模型诊断.py 白名单改造后", 严重度="P3",
    说明="三模型已能给参数级改法（8 条候选/1 条共识），但采纳与否仍靠人判。下一步：把每条建议按白名单参数写进临时分支，跑并行判据对比 before/after，数字变好才合并。",
    key="mmodel-autoverify")
print(r1, r2)
