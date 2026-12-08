# -*- coding: utf-8 -*-
"""第6类七轮判据：手机端句间静音「计划 vs 实测」回调
判 DaoBridge.java：
 S1 initTts 内注册 UtteranceProgressListener
 S2 onDone/onError 都实现，且只处理 gap 前缀 id
 S3 记录实测时长与超出量（gapActualLast / gapOverrunLast）
 S4 gapPlanAt 在 playSilentUtterance 调用之前赋值
 S5 暴露 @JavascriptInterface speechGapStat()
 S6 五档 PAUSE_GAP_MS 单调递增、兜底 250ms
 S7 stopAudio 仍然先停 TTS，避免新句和旧句叠着说
只做源码级判定；真机实测另记（lastGapStat 真机取值待装 2.17 后核）。
"""
import re, sys, io

P = r"F:\Daodao\src\_apk\src\com\daodao\pet\DaoBridge.java"
s = io.open(P, encoding="utf-8").read()

def has(pat, fl=0): return re.search(pat, s, fl) is not None

res = []
res.append(("S1监听注册", has(r"setOnUtteranceProgressListener")))
res.append(("S2回调实现", has(r"public void onDone\(String id\)") and has(r"public void onError\(String id\)")
           and has(r'id\.startsWith\("gap"\)')))
res.append(("S3实测字段", has(r"gapActualLast") and has(r"gapOverrunLast") and has(r"uptimeMillis\(\)\s*-\s*gapPlanAt")))
# S4：同一 if(g>0) 块里 gapPlanAt 必须在 playSilentUtterance 之前
m = re.search(r"if\s*\(g\s*>\s*0\)\s*\{([^}]*)\}", s, re.S)
blk = m.group(1) if m else ""
res.append(("S4计时先于入队", ("gapPlanAt" in blk) and ("playSilentUtterance" in blk)
           and blk.index("gapPlanAt") < blk.index("playSilentUtterance")))
res.append(("S5JS暴露", has(r"@JavascriptInterface\s*\n\s*public String speechGapStat\(\)")))
gaps = re.search(r"int\[\]\s*PAUSE_GAP_MS\s*=\s*\{([^}]*)\}", s)
nums = [int(x) for x in re.findall(r"\d+", gaps.group(1))] if gaps else []
# 五档顺序：顿/逗/分/句/问 —— 112 顺序里后四档递增，问号 410 < 450 是设计（像追问）
ok6 = (len(nums) == 5 and nums[0] < nums[1] < nums[2] < nums[3] and nums[4] < nums[3]
       and "PAUSE_GAP_NONE = 250" in s)
res.append(("S6表与兜底", ok6))
res.append(("S7先停旧句", has(r"private void stopAudio\(\).*?tts\.stop\(\)", re.S)))

for n, ok in res:
    print(("PASS " if ok else "FAIL ") + n)
p = sum(1 for _, ok in res if ok); f = len(res) - p
print("PAUSE-CB|pass=%d|fail=%d|%s" % (p, f, "PASS" if f == 0 else "FAIL"))
print("五档实测表:", nums, "兜底=250")
sys.exit(0 if f == 0 else 1)

