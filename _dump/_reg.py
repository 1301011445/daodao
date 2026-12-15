import sys
sys.path.insert(0, r"F:\Daodao\tools")
import 问题库
r1 = 问题库.register("手机端 canvas 采样档改成 high 后没有真机复看（无 adb 设备，与 Q-007 同源）", 来源="学习应用-第2类", 严重度="P2", key="warn:html_smoothing_unverified")
print("R1", r1)
r2 = 问题库.register("曲库混音件 true peak -0.97 dBTP 越界，母带限幅件合格，导出链没统一走母带", 来源="渲染能力检查", 严重度="P2", key="audio:truepeak_mix")
print("R2", r2)
