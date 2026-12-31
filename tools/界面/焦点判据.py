# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-31 | F5 识别 NoActivateForm（ShowWithoutActivation+WS_EX_NOACTIVATE）不抢焦点
"""第48类 桌面端 WinForms 焦点判据（静态核对 pet.cs，可独立跑）

判据（来源：Microsoft Learn WinForms 官方 API 文档 + Win32 Activation and Focus）：
  F1 输入对话框必须设 AcceptButton（Enter 提交）
  F2 每个模态对话框必须有 Esc 取消路径（CancelButton 或 KeyPreview+Escape）
  F3 输入对话框初始焦点用 ActiveControl/Shown 明确指定
  F4 ShowDialog 前不得只靠 TextBox.Focus()（句柄未建/未显示时 Focus 返回 false）
  F5 顶层非模态提示窗（TopMost+Show）不得抢焦点（需 ShowWithoutActivation 或 SW_SHOWNOACTIVATE）
  F6 主窗口显示用 SW_SHOWNOACTIVATE（不抢当前应用焦点）

用法：python 焦点判据.py [pet.cs路径]
输出末行：FOCUSCHK|checks=6|pass=x|fail=y|PASS/FAIL|...
"""
import io
import os
import re
import sys

PET = sys.argv[1] if len(sys.argv) > 1 else r"F:\Daodao\src\桌面分身\pet.cs"

METHOD_RE = re.compile(
    r"^\s{4}(?:public\s+|private\s+|protected\s+|static\s+)*"
    r"(?:void|string|int|bool|double|float|long|Form|string\[\]|List<[^>]+>)\s+"
    r"(\w+)\s*\([^;]*\)\s*$"
)


def split_methods(lines):
    """按 4 空格缩进的方法签名切块，返回 [(name, start_line, text)]。"""
    marks = []
    for i, ln in enumerate(lines):
        m = METHOD_RE.match(ln)
        if m and not ln.rstrip().endswith(";"):
            # 下一非空行应是 '{'
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].strip() == "{":
                marks.append((m.group(1), i))
    out = []
    for k, (name, i) in enumerate(marks):
        end = marks[k + 1][1] if k + 1 < len(marks) else len(lines)
        out.append((name, i + 1, "\n".join(lines[i:end])))
    return out


def main():
    text = io.open(PET, encoding="utf-8-sig").read()
    lines = text.splitlines()
    methods = split_methods(lines)

    modal = [(n, s, t) for n, s, t in methods if "ShowDialog()" in t]
    input_dialogs = [(n, s, t) for n, s, t in modal if "new TextBox()" in t]

    # F1 输入对话框 AcceptButton
    f1_ok = [n for n, s, t in input_dialogs if re.search(r"\bAcceptButton\s*=", t)]
    f1_bad = [n for n, s, t in input_dialogs if n not in f1_ok]
    f1 = len(input_dialogs) > 0 and not f1_bad

    # F2 模态对话框 Esc 路径
    f2_ok, f2_bad = [], []
    for n, s, t in modal:
        has_cancel = bool(re.search(r"\bCancelButton\s*=", t))
        has_esc = ("KeyPreview = true" in t) and ("Keys.Escape" in t)
        (f2_ok if (has_cancel or has_esc) else f2_bad).append(n)
    f2 = len(modal) > 0 and not f2_bad

    # F3 输入对话框 ActiveControl / Shown 指定初始焦点
    f3_ok, f3_bad = [], []
    for n, s, t in input_dialogs:
        has_active = bool(re.search(r"\bActiveControl\s*=", t))
        has_shown = ("Shown +=" in t) or ("Shown+=" in t)
        (f3_ok if (has_active or has_shown) else f3_bad).append(n)
    f3 = len(input_dialogs) > 0 and not f3_bad

    # F4 ShowDialog 前只靠 Focus() 设焦点（不认 Shown/ActiveControl）
    focus_pre = []
    for n, s, t in input_dialogs:
        if re.search(r"\.Focus\(\)\s*;", t) and not re.search(r"\bActiveControl\s*=", t):
            focus_pre.append(n)
    f4 = not focus_pre

    # F5 TopMost + Show() 的顶层非模态提示窗不得抢焦点
    noact_ready = ("class NoActivateForm" in text) and ("ShowWithoutActivation" in text) and ("0x08000000" in text)
    popups = []
    for n, s, t in methods:
        if ".Show()" in t and "TopMost = true" in t:
            uses_noact = noact_ready and ("new NoActivateForm()" in t)
            if ("ShowWithoutActivation" not in t) and ("SW_SHOWNOACTIVATE" not in t) and not uses_noact:
                popups.append(n)
    f5 = not popups

    # F6 主窗口 SW_SHOWNOACTIVATE 使用处（排除常量定义）
    uses = len(re.findall(r"ShowWindow\([^\n]*SW_SHOWNOACTIVATE", text))
    activates = len(re.findall(r"\bthis\.Activate\(\)", text))
    f6 = (uses >= 1) and (activates == 0)

    rows = [
        ("F1", "输入对话框设 AcceptButton", f1,
         "有=%d/%d 缺=%s" % (len(f1_ok), len(input_dialogs), ",".join(f1_bad) or "无")),
        ("F2", "模态窗体 Esc 可关", f2,
         "有=%d/%d 缺=%s" % (len(f2_ok), len(modal), ",".join(f2_bad) or "无")),
        ("F3", "输入对话框 ActiveControl/Shown 定初始焦点", f3,
         "有=%d/%d 缺=%s" % (len(f3_ok), len(input_dialogs), ",".join(f3_bad) or "无")),
        ("F4", "不得只靠 ShowDialog 前 Focus()", f4,
         "违规=%d %s" % (len(focus_pre), ",".join(focus_pre) or "无")),
        ("F5", "顶层非模态弹窗不抢焦点", f5,
         "TopMost+Show=%d 违规=%d %s" % (len([1 for n, s, t in methods if '.Show()' in t and 'TopMost = true' in t]), len(popups), ",".join(popups) or "无")),
        ("F6", "主窗口 SW_SHOWNOACTIVATE 不抢焦点", f6,
         "uses=%d this.Activate=%d" % (uses, activates)),
    ]
    for code, name, ok, note in rows:
        print("%s %s %s | %s" % ("PASS" if ok else "FAIL", code, name, note))
    p = sum(1 for _, _, ok, _ in rows if ok)
    f = len(rows) - p
    print("FOCUSCHK|checks=%d|pass=%d|fail=%d|%s|modal=%d|input=%d|popups=%d"
          % (len(rows), p, f, "PASS" if f == 0 else "FAIL", len(modal), len(input_dialogs), len(popups)))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
