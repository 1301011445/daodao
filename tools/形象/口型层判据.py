# 程序版本：v0.1 | 2026-12-03 | 口型层判据：查"说话时嘴到底有没有动"，Q-209 专用
# 用法：python 口型层判据.py [pet.cs路径]
# 输出末行：MOUTH_LAYER|p1|p2|p3|PASS/FAIL
import io
import os
import re
import sys

DEFAULT = r"F:\Daodao\src\桌面分身\pet.cs"


def read(path):
    with io.open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    if not os.path.exists(path):
        print("MOUTH_LAYER|p1=NA|p2=NA|p3=NA|FAIL")
        print("找不到源码：%s" % path)
        return 2
    src = read(path)

    # P1：嘴位数组 speakMouthDY 除了声明之外，必须真的被某处绘制/计算用到
    decl = len(re.findall(r"float\[\]\s*speakMouthDY\s*=", src))
    use = len(re.findall(r"speakMouthDY\s*\[", src))
    p1 = (decl == 1 and use >= 1)
    p1s = "use=%d" % use

    # P2：说话时间窗必须由音频真实时长驱动（durMs 或 estMs 参与），不能只有写死的窗口
    dur_drive = len(re.findall(r"speakMouthUntil\s*=\s*speakMouthStart\s*\+\s*\(?[^;\n]*(durMs|estMs)", src))
    p2 = dur_drive >= 1
    p2s = "dur_drive=%d" % dur_drive

    # P3：必须存在专门的嘴部绘制函数（人形立绘说话时叠一层嘴，或整脸按口型重绘）
    draw_fn = len(re.findall(r"void\s+DrawMouth|DrawMouthLayer|DrawMouthPatch", src))
    p3 = draw_fn >= 1
    p3s = "draw_fn=%d" % draw_fn

    ok = p1 and p2 and p3
    print("MOUTH_LAYER|p1=%s|p2=%s|p3=%s|%s" % (p1s, p2s, p3s, "PASS" if ok else "FAIL"))
    if not p1:
        print("P1 不通过：speakMouthDY 只有声明，没有任何绘制点——嘴位算出来了却没人用")
    if not p3:
        print("P3 不通过：没有嘴部绘制函数，人形说话时脸上不会出现张嘴")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
