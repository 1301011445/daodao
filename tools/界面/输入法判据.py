# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | 第50类首版：WinForms 中文输入法（IME）与输入对话框高 DPI 判据
"""第50类 桌面端 WinForms 输入法（IME）与高 DPI 判据（静态核对 pet.cs / pet.manifest / app.config）

判据（来源：Microsoft Learn WinForms / Win32 官方文档）：
  I1 输入控件可编辑且不做密码掩码（IME 组合串可见）：每个输入对话框至少 1 个 new TextBox，
     不得对一个 TextBox 设 ReadOnly/Enabled=false 或 UseSystemPasswordChar/PasswordChar
  I2 不得显式禁用或强制关闭 IME：输入对话框与源码中 ImeMode.Off / ImeMode.Disable 违规 0；
     未写 ImeMode 时按 WinForms 默认继承（Form 默认 NoControl）视为可用
  I3 回车提交走 Form.AcceptButton，输入框上 KeyDown/KeyPress 抢 Enter 的处理 0 处
  I4 单行输入不拦截 Enter：Multiline=true / AcceptsReturn=true 均 0 处
  I5 提交后从 TextBox.Text 整体取串：DialogResult.OK 分支读取 Text，且 KeyChar 手工拼串 0 处
  I6 高 DPI：manifest 的 <dpiAwareness> 或 app.config 的 DpiAwareness 至少一处声明 PerMonitorV2
     （否则混合缩放显示器上 IME 候选窗与输入框会被系统位图拉伸）

用法：python 输入法判据.py [pet.cs路径] [pet.manifest路径] [app.config路径]
输出末行：IMECHK|checks=6|pass=x|fail=y|PASS/FAIL|inputs=n|dpi=...
"""
import io
import os
import re
import sys

PET = sys.argv[1] if len(sys.argv) > 1 else r"F:\Daodao\src\桌面分身\pet.cs"
MANIFEST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(PET), "pet.manifest")
APPCONFIG = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(PET), "app.config")

METHOD_RE = re.compile(
    r"^\s{4}(?:public\s+|private\s+|protected\s+|static\s+)*"
    r"(?:void|string|int|bool|double|float|long|Form|string\[\]|List<[^>]+>|RichTextBox|TextBox|Button|Label)\s+"
    r"(\w+)\s*\([^;]*\)\s*$"
)


def split_methods(lines):
    marks = []
    for i, ln in enumerate(lines):
        m = METHOD_RE.match(ln)
        if m and not ln.rstrip().endswith(";"):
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


def read_if(path):
    if path and os.path.isfile(path):
        return io.open(path, encoding="utf-8-sig").read()
    return ""


def main():
    text = io.open(PET, encoding="utf-8-sig").read()
    lines = text.splitlines()
    methods = split_methods(lines)
    modal = [(n, s, t) for n, s, t in methods if "ShowDialog()" in t]
    inputs = [(n, s, t) for n, s, t in modal if re.search(r"\bnew\s+TextBox\s*\(\s*\)", t)]

    # 收集每个输入对话框里的 TextBox 变量名（通常就是 tb），未声明的按 tb 兜底
    def tb_vars(block):
        vs = re.findall(r"(?:TextBox|var)\s+(\w+)\s*=\s*new\s+TextBox\s*\(\s*\)", block)
        return vs or ["tb"]

    # I1 输入控件可编辑且不掩码
    i1_bad = []
    for n, s, t in inputs:
        for v in tb_vars(t):
            if re.search(r"\b" + re.escape(v) + r"\.ReadOnly\s*=\s*true\b", t):
                i1_bad.append("%s:%s.ReadOnly" % (n, v))
            if re.search(r"\b" + re.escape(v) + r"\.Enabled\s*=\s*false\b", t):
                i1_bad.append("%s:%s.Enabled" % (n, v))
            if re.search(r"\b" + re.escape(v) + r"\.(?:UseSystemPasswordChar|PasswordChar)\b", t):
                i1_bad.append("%s:%s.Password" % (n, v))
    i1 = len(inputs) > 0 and not i1_bad

    # I2 显式禁用/关闭 IME 违规 0
    bad_ime = re.findall(r"ImeMode\s*=\s*(?:System\.Windows\.Forms\.)?ImeMode\.(Off|Disable)\b", text)
    explicit_ime = re.findall(r"\.ImeMode\s*=\s*(?:System\.Windows\.Forms\.)?ImeMode\.(\w+)", text)
    inherited = max(0, sum(len(tb_vars(t)) for _, _, t in inputs) - len(explicit_ime))
    i2 = len(inputs) > 0 and len(bad_ime) == 0

    # I3 AcceptButton 提交、无 KeyDown/KeyPress 抢 Enter
    i3_ok, i3_bad, i3_keys = [], [], []
    for n, s, t in inputs:
        has_accept = bool(re.search(r"\bAcceptButton\s*=\s*\w+", t))
        keys = re.findall(r"\.(?:KeyDown|KeyPress)\s*\+=", t)
        (i3_ok if has_accept else i3_bad).append(n)
        if keys:
            i3_keys.append("%s×%d" % (n, len(keys)))
    i3 = len(inputs) > 0 and not i3_bad and not i3_keys

    # I4 单行输入不拦截 Enter
    i4_bad = []
    for n, s, t in inputs:
        for v in tb_vars(t):
            if re.search(r"\b" + re.escape(v) + r"\.Multiline\s*=\s*true\b", t):
                i4_bad.append("%s:%s.Multiline" % (n, v))
            if re.search(r"\b" + re.escape(v) + r"\.AcceptsReturn\s*=\s*true\b", t):
                i4_bad.append("%s:%s.AcceptsReturn" % (n, v))
    i4 = len(inputs) > 0 and not i4_bad

    # I5 DialogResult.OK 分支按控件 Text 整体读取，KeyChar 手工拼串 0 处
    i5_ok, i5_bad, i5_keychar = [], [], []
    for n, s, t in inputs:
        tbv = tb_vars(t)
        has_ok = "DialogResult.OK" in t
        has_text = any(re.search(r"\b" + re.escape(v) + r"\.Text\b", t) for v in tbv)
        if has_ok and has_text:
            i5_ok.append(n)
        else:
            i5_bad.append(n)
        if "KeyChar" in t:
            i5_keychar.append(n)
    i5 = len(inputs) > 0 and not i5_bad and not i5_keychar

    # I6 PerMonitorV2（manifest dpiAwareness 或 app.config DpiAwareness）
    man = read_if(MANIFEST)
    cfg = read_if(APPCONFIG)
    dpi_aware = (re.search(r"<dpiAware[^>]*>\s*([^<]+?)\s*<", man) or [None, ""])[1] if man else ""
    dpi_aws = (re.search(r"<dpiAwareness[^>]*>\s*([^<]+?)\s*<", man) or [None, ""])[1] if man else ""
    cfg_pm = bool(re.search(r'<add\s+key=["\']DpiAwareness["\']\s+value=["\']PerMonitorV2["\']', cfg, re.I))
    manifest_pm = "PerMonitorV2" in dpi_aws
    i6 = manifest_pm or cfg_pm
    dpi_desc = "dpiAware=%s|dpiAwareness=%s|app.config=%s" % (
        dpi_aware or "无", dpi_aws or "无",
        ("PerMonitorV2" if cfg_pm else (os.path.basename(APPCONFIG) if os.path.isfile(APPCONFIG) else "无")))

    rows = [
        ("I1", "输入框可编辑且不做密码掩码", i1,
         "输入框=%d 违规=%d %s" % (sum(len(tb_vars(t)) for _, _, t in inputs), len(i1_bad), ",".join(i1_bad) or "无")),
        ("I2", "未显式设 ImeMode.Off/Disable", i2,
         "违规=%d 显式=%d 继承默认=%d" % (len(bad_ime), len(explicit_ime), inherited)),
        ("I3", "回车走 AcceptButton 且输入框无按键拦截", i3,
         "AcceptButton=%d/%d 缺=%s 按键处理=%s" % (len(i3_ok), len(inputs), ",".join(i3_bad) or "无", ",".join(i3_keys) or "0")),
        ("I4", "单行文本不设 Multiline/AcceptsReturn", i4,
         "违规=%d %s" % (len(i4_bad), ",".join(i4_bad) or "无")),
        ("I5", "OK 后按 Text 整体取串且无 KeyChar 拼串", i5,
         "有=%d/%d 缺=%s KeyChar=%s" % (len(i5_ok), len(inputs), ",".join(i5_bad) or "无", ",".join(i5_keychar) or "0")),
        ("I6", "PerMonitorV2 声明（IME 候选窗高 DPI）", i6,
         dpi_desc),
    ]
    for code, name, ok, note in rows:
        print("%s %s %s | %s" % ("PASS" if ok else "FAIL", code, name, note))
    p = sum(1 for _, _, ok, _ in rows if ok)
    f = len(rows) - p
    dpi_tag = "PerMonitorV2" if i6 else ("System" if (dpi_aware or "").lower() == "true" else "None")
    print("IMECHK|checks=%d|pass=%d|fail=%d|%s|inputs=%d|dpi=%s"
          % (len(rows), p, f, "PASS" if f == 0 else "FAIL", len(inputs), dpi_tag))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
