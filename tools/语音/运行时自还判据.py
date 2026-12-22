# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-22 | 第40类：临时目录清理下语音运行时自还判据（R1-R7）
"""第40类判据：道的声音运行时脚本存放在 %TEMP%\\daovoice（可被 Storage Sense 清掉）。
判据：源在 -> pet.cs 懒创建在 -> daily_sync 自还函数在 -> 运行时就位 -> 删掉后能一次还原 -> 还原幂等 -> 27 项体检缺 0。
独立运行：E:\\Python313\\python.exe -X utf8 F:\\Daodao\\tools\\语音\\运行时自还判据.py
末行：VOICERUNTIME|checks=7|pass=n|fail=n|PASS|FAIL|restored=n|idem=n
"""
import hashlib
import os
import re
import subprocess
import sys
import tempfile

ROOT = r"F:\Daodao"
SRC = os.path.join(ROOT, "src", "桌面分身", "play_mp3.py")
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
SYNC = os.path.join(ROOT, "tools", "daily_sync.ps1")
CHK = os.path.join(ROOT, "tools", "check_features.ps1")
VOICE = os.path.join(tempfile.gettempdir(), "daovoice")
PS = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
RUNTIME = ["say.py", "sayd.py", "play.ps1", "play_mp3.py"]


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def last_restored():
    # daily_sync 把自还结果写进 同步日志.txt（函数返回值被 $null 吃掉，stdout 为空）
    lp = os.path.join(ROOT, "同步日志.txt")
    try:
        txt = open(lp, "r", encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return -1
    for ln in reversed(txt):
        m = re.search(r"语音运行时自还:\s*restored=(\d+)", ln)
        if m:
            return int(m.group(1))
    return -1


def run_ps(args, timeout=120):
    r = subprocess.run([PS, "-NoProfile", "-ExecutionPolicy", "Bypass"] + args,
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def main():
    res = []

    def chk(name, ok, detail):
        res.append((name, bool(ok), detail))

    # R1 源文件在且确实是 miniaudio 播放器
    ok1, d1 = False, "missing"
    if os.path.isfile(SRC):
        b = open(SRC, "rb").read()
        ok1 = len(b) > 200 and b"miniaudio" in b and b"sounddevice" in b
        d1 = "src=%dB" % len(b)
    chk("R1", ok1, d1)

    # R2 pet.cs 保留懒创建 play_mp3.py 的逻辑（临时目录被清后首句会自动补）
    pet = open(PET, "r", encoding="utf-8", errors="replace").read() if os.path.isfile(PET) else ""
    ok2 = ('play_mp3.py' in pet) and ('miniaudio.mp3_read_file_s16' in pet)
    chk("R2", ok2, "lazy_create=%s" % ok2)

    # R3 daily_sync.ps1 里有自还函数 + 调用 + -VoiceOnly 开关
    sync = open(SYNC, "r", encoding="utf-8-sig", errors="replace").read() if os.path.isfile(SYNC) else ""
    ok3 = bool(re.search(r"function\s+Ensure-VoiceRuntime", sync)) and len(re.findall(r"Ensure-VoiceRuntime", sync)) >= 2 and "-VoiceOnly" in sync
    chk("R3", ok3, "def+call=%d" % len(re.findall(r"Ensure-VoiceRuntime", sync)))

    # R4 运行时目录四件套齐全，play_mp3.py 与源同哈希
    miss = [n for n in RUNTIME if not os.path.isfile(os.path.join(VOICE, n))]
    same = os.path.isfile(os.path.join(VOICE, "play_mp3.py")) and os.path.isfile(SRC) and sha(SRC) == sha(os.path.join(VOICE, "play_mp3.py"))
    chk("R4", (not miss) and same, "miss=%s|hash_same=%s" % (",".join(miss) or "0", same))

    # R5 删掉 play_mp3.py 后跑一次自还，应还原并同哈希
    restored, wrote_ok, mt1 = 0, False, 0.0
    if ok3:
        tgt = os.path.join(VOICE, "play_mp3.py")
        if os.path.isfile(tgt):
            os.remove(tgt)
        rc, out = run_ps(["-File", SYNC, "-VoiceOnly"], timeout=60)
        restored = last_restored()
        wrote_ok = os.path.isfile(tgt) and os.path.isfile(SRC) and sha(tgt) == sha(SRC)
        mt1 = os.path.getmtime(tgt) if os.path.isfile(tgt) else 0.0
        chk("R5", wrote_ok and restored == 1, "rc=%d|restored=%d|hash_same=%s" % (rc, restored, wrote_ok))
    else:
        chk("R5", False, "skip: R3 fail")

    # R6 幂等：再跑一次不应重写（restored=0 且 mtime 不变）
    mt2, r2 = mt1, -1
    if ok3 and wrote_ok:
        rc, out = run_ps(["-File", SYNC, "-VoiceOnly"], timeout=60)
        r2 = last_restored()
        mt2 = os.path.getmtime(os.path.join(VOICE, "play_mp3.py"))
        chk("R6", r2 == 0 and mt2 == mt1, "restored=%d|mtime_same=%s" % (r2, mt2 == mt1))
    else:
        chk("R6", False, "skip: R5 fail")

    # R7 27 项功能体检缺 0
    rc, out = run_ps(["-File", CHK, "-Quiet"], timeout=180)
    m = re.search(r"缺\s*(\d+)\s*项", out)
    lack = int(m.group(1)) if m else -1
    chk("R7", lack == 0, "miss=%d|rc=%d" % (lack, rc))

    p = sum(1 for _, ok, _ in res if ok)
    f = len(res) - p
    for n, ok, d in res:
        print("%s | %s %s" % ("PASS" if ok else "FAIL", n, d))
    print("VOICERUNTIME|checks=%d|pass=%d|fail=%d|%s|restored=%d|idem=%d" % (len(res), p, f, "PASS" if f == 0 else "FAIL", restored, r2))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())