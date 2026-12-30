# -*- coding: utf-8 -*-
import io
p = r"F:\Daodao\学习复现台账.txt"
rows = [
 "2026-12-30|第46类|F:\\Daodao\\tools\\界面\\文字可读性判据.py|+1天复现：READABILITY|checks=6|pass=6|fail=0|PASS（Q-323 修复后口径未漂移）",
 "2026-12-30|第46类|F:\\Daodao\\tools\\界面\\文字可读性判据.py|+3天复现：READABILITY|checks=6|pass=6|fail=0|PASS",
 "2026-12-30|第47类|F:\\Daodao\\tools\\界面\\无障碍状态判据.py|+1天复现：首跑 1/4 FAIL(旧口径)；当日修 Q-324 后 A11YSTATE|checks=4|pass=4|fail=0|PASS",
 "2026-12-30|第47类|F:\\Daodao\\tools\\界面\\无障碍状态判据.py|+3天复现：A11YSTATE|checks=4|pass=4|fail=0|PASS（Q-324 已修，K1–K4 全过）",
 "2026-12-30|第44类|F:\\Daodao\\tools\\音乐\\歌词学习\\副歌钩子判据.py|+3天复现：HOOKSUM|songs=3|fail=4|FAIL（Q-320/Q-321 仍在册，口径未漂移）",
 "2026-12-30|第45类|F:\\Daodao\\tools\\语音\\tts文本归一判据.py|+3天复现：TTSTN|checks=6|pass=6|fail=0|PASS",
 "2026-12-30|第40类|F:\\Daodao\\tools\\语音\\运行时自还判据.py|+7天复现：VOICERUNTIME|checks=7|pass=7|fail=0|PASS|restored=1|idem=0",
 "2026-12-30|第41类|F:\\Daodao\\tools\\界面\\err87日志判据.py|+7天复现：ERR87LOG|checks=7|pass=7|fail=0|PASS|err=1|res=1|rect=1|dec=1|guard=1|selftest=1",
 "2026-12-30|第42类|F:\\Daodao\\tools\\语音\\语音档案判据.py|+7天复现：VOICEPROFILE|checks=8|pass=8|fail=0|PASS（V8 3次=1144/18/4ms 中位18ms）",
 "2026-12-30|第43类|F:\\Daodao\\tools\\学习\\原子写判据.py|+7天复现：ATOMICWRITE|checks=12|pass=12|fail=0|PASS（A12 200/200 丢0）",
]
with io.open(p, "ab") as f:
    data = ("\r\n" if not open(p,'rb').read().endswith(b'\n') else "")
    f.write((data + "\r\n".join(rows) + "\r\n").encode("utf-8"))
print("appended", len(rows))
