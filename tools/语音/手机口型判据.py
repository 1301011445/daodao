# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-18 第35类八轮：M1/M2 不再写死 320ms 与 40ms，改读源码实际值
"""手机口型判据 M1-M6

M1 dao.html 暴露 __daoMouthEnv，watchdog <185ms 无更新闭嘴，14 张 MOUTH_X/Y/W 数组齐全并按 species 绘制
M2 DaoBridge.java 用 Visualizer 采集播放波形，RMS 归一 0-100，节流 ≤ 一帧，evaluateJavascript 推给页面
M3 speakEdge 与 sayOne 两条 MediaPlayer 路径都调用 attachMouthVis(mp)
M4 生命周期：stopAudio/onCompletion 释放 Visualizer 并推 0；页面过 2/100 门槛才画
M5 dao.html 内联脚本 node --check 语法错误 0
M6 已打出的 Dao.apk 内 assets/dao.html 含 __daoMouthEnv 且包可读

用法：python -X utf8 手机口型判据.py
输出末行：MOBILE_MOUTH|n=6|pass=X|fail=Y|PASS/FAIL
"""
import io
import os
import re
import sys
import zipfile
import subprocess
import tempfile

ROOT = r"F:\Daodao"
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")
JAVA = os.path.join(ROOT, "src", "_apk", "src", "com", "daodao", "pet", "DaoBridge.java")
APK = os.path.join(ROOT, "src", "_apk", "Dao.apk")


def _wd(html):
    m = re.search(r"performance\.now\(\)\s*-\s*mouthAt\)\s*<\s*(\d+)", html)
    return int(m.group(1)) if m else -1

def _push(java):
    m = re.search(r"now - mouthPushAt\s*<\s*(\d+)", java)
    return int(m.group(1)) if m else -1

def _fps():
    pet = io.open(os.path.join(ROOT, "src", "桌面分身", "pet.cs"), encoding="utf-8", errors="replace").read()
    m = re.search(r"MouthFps\s*=\s*(\d+)", pet)
    return float(m.group(1)) if m else 24.0

def node_exe():
    import shutil
    p = shutil.which("node")
    if p:
        return p
    fallback = r"C:\Users\LDY\AppData\Local\Doubao\User Data\sandbox_runtime\bases\443d029cf52a32ab98529bf54f395ce1\node\node.exe"
    return fallback if os.path.exists(fallback) else None


def main():
    html = io.open(HTML, encoding="utf-8", errors="replace").read()
    java = io.open(JAVA, encoding="utf-8", errors="replace").read()
    res = {}

    # M1 2026-12-18 全量重测后：14 张内嵌立绘共用 MOUTH_X/Y/W 数组，不再写死 10 号
    def arr_len(name):
        m = re.search(r"var\s+%s\s*=\s*\[([^\]]*)\]" % name, html)
        return len([x for x in m.group(1).split(",") if x.strip()]) if m else 0

    res["M1"] = (
        "window.__daoMouthEnv" in html
        and "mouthAt = performance.now()" in html
        and 0 < _wd(html) < 185
        and "species >= 0 && species < MOUTH_X.length" in html
        and ("mouthShow > 0.02" in html or "mouthLevel > 2" in html)
        and arr_len("MOUTH_X") == 14
        and arr_len("MOUTH_Y") == 14
        and arr_len("MOUTH_W") == 14
    )

    res["M2"] = (
        "android.media.audiofx.Visualizer" in java
        and "onWaveFormDataCapture" in java
        and "rms * 2.2" in java
        and 0 < _push(java) <= (1000.0 / _fps()) + 0.5
        and "window.__daoMouthEnv&&window.__daoMouthEnv(" in java
    )

    res["M3"] = java.count("attachMouthVis(mp)") >= 2

    res["M4"] = (
        "stopMouthVis();" in java
        and "mouthVis.setEnabled(false)" in java
        and "pushMouth(0)" in java
        and java.count("stopMouthVis();") >= 3
    )

    # M5 内联脚本文法：去掉 src= 的外链 script，逐段 node --check
    errs = 0
    node = node_exe()
    scripts = re.findall(r"<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>", html, flags=re.S | re.I)
    if node and scripts:
        for i, sc in enumerate(scripts):
            if len(sc.strip()) < 20:
                continue
            fd, path = tempfile.mkstemp(suffix=".js", text=True)
            os.close(fd)
            try:
                io.open(path, "w", encoding="utf-8").write(sc)
                r = subprocess.run([node, "--check", path], capture_output=True, text=True, timeout=30)
                if r.returncode != 0:
                    errs += 1
                    print("JS_ERR_%d|%s" % (i, (r.stderr or "")[:300].replace("\n", " ")))
            finally:
                try:
                    os.remove(path)
                except OSError:
                    pass
        res["M5"] = errs == 0
    else:
        res["M5"] = False

    # M6 APK 内资产检查
    try:
        with zipfile.ZipFile(APK) as z:
            data = z.read("assets/dao.html").decode("utf-8", "replace")
        res["M6"] = "__daoMouthEnv" in data and os.path.getsize(APK) > 10 * 1024 * 1024
    except Exception:
        res["M6"] = False

    fails = [k for k in sorted(res) if not res[k]]
    print("MOBILE_MOUTH_DETAIL|" + "|".join(
        "%s=%s" % (k, "PASS" if res[k] else "FAIL") for k in sorted(res)))
    print("MOBILE_MOUTH|n=%d|pass=%d|fail=%d|%s" % (
        len(res), len(res) - len(fails), len(fails), "PASS" if not fails else "FAIL"))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())