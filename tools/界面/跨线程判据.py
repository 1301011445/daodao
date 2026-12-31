# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | 第51类首版：WinForms 跨线程更新 UI 与窗体关闭竞态判据
"""第51类 WinForms 跨线程更新 UI 判据（静态核对 pet.cs）

判据（来源：Microsoft Learn WinForms 跨线程/Control.BeginInvoke/UnhandledException 文档）：
  T1 同步 Invoke 阻塞：源码中不出现 Control.Invoke(...)，只用非阻塞 BeginInvoke（syncInvoke=0）
  T2 后台/网络线程不直接写 UI 状态：HTTP Handle 线程直接调用的静态入口里，
     对 DesktopPet 实例字段直接赋值、直接 Invalidate()/ApplyPose() 的行数=0；
     BeginInvoke 委托体内（UI 线程执行）不计
  T3 BeginInvoke 调用点防护：37 个调用点每个都必须有句柄/销毁守卫（附近含 IsHandleCreated/IsDisposed）
     或处在 try...catch 范围内；未防护=0
  T4 BeginInvoke 回调销毁守卫：每个委托体入口必须检查 IsDisposed/Disposing/IsHandleCreated，
     防止窗体关闭后已排队的回调再碰 UI；无守卫=0
  T5 BeginInvoke 委托内结构化异常处理：每个委托体整体由 try...catch 包住（官方：委托内异常为 untrapped，
     挂 ThreadException 会使程序处于未知状态，应优先用结构化异常处理）；无包裹=0。全局 ThreadException/UnhandledException 仅作兜底
  T6 关闭路径：OnFormClosing 释放 pump 定时器、置 wakeOn=false、停 wake 子进程，且内部无同步 Invoke/Join/Wait/Sleep；
     PumpTick 入口含 IsDisposed 且含 IsHandleCreated 守卫

用法：python 跨线程判据.py [pet.cs路径] [--selftest]
输出末行：THREADCHK|checks=6|pass=x|fail=y|PASS/FAIL|beginInvoke=n|syncInvoke=0|unguarded=0|cbGuard=0|bgWriteLines=0|localCatch=0|globalHandler=1
"""
import io
import os
import re
import sys

PET = r"F:\Daodao\src\桌面分身\pet.cs"

UI_FIELD_WRITE_RE = re.compile(
    r"\b(?:me|m2|m|self|this)\.[A-Za-z_]\w*\s*(?:[+\-*/]?=)(?!=)"
)
UI_CALL_WRITE_RE = re.compile(
    r"\b(?:me|m2|m|self|this)\.(?:Invalidate|ApplyPose|ResetChatTimer|SetModeWindow)\s*\("
)
HANDLE_GUARD_RE = re.compile(r"\bIsHandleCreated\b|\bIsDisposed\b|\bDisposing\b")
SIG_RE = re.compile(
    r"(?m)^[ \t]*(?:(?:public|private|protected|internal)\s+)?(?:static\s+)?"
    r"(?:override\s+|virtual\s+|sealed\s+|unsafe\s+)?"
    r"(?:void|string|int|bool|double|float|long|object|Form|IAsyncResult|"
    r"string\[\]|bool\[\]|Bitmap\[\]|List<[^>]+>)\s+(\w+)\s*\([^;\n]*\)\s*(?:\{|$)"
)


def strip_cs(text):
    """把注释和字符串内容替换为空格，保留换行与源码位置，避免正则误命中。"""
    out = []
    i, n = 0, len(text)
    state = "code"
    while i < n:
        c = text[i]
        nx = text[i + 1] if i + 1 < n else ""
        if state == "code":
            if c == "/" and nx == "/":
                out.append("  "); i += 2; state = "line"
            elif c == "/" and nx == "*":
                out.append("  "); i += 2; state = "block"
            elif c == "@" and nx == '"':
                out.append("  "); i += 2; state = "vstr"
            elif c == '"':
                out.append(" "); i += 1; state = "str"
            elif c == "'":
                out.append(" "); i += 1; state = "char"
            else:
                out.append(c); i += 1
        elif state == "line":
            if c == "\n":
                out.append("\n"); state = "code"
            else:
                out.append(" ")
            i += 1
        elif state == "block":
            if c == "*" and nx == "/":
                out.append("  "); i += 2; state = "code"
            else:
                out.append("\n" if c == "\n" else " "); i += 1
        elif state in ("str", "char"):
            if c == "\\" and i + 1 < n:
                out.append("  "); i += 2
            elif (state == "str" and c == '"') or (state == "char" and c == "'"):
                out.append(" "); i += 1; state = "code"
            else:
                out.append("\n" if c == "\n" else " "); i += 1
        else:  # vstr
            if c == '"' and nx == '"':
                out.append("  "); i += 2
            elif c == '"':
                out.append(" "); i += 1; state = "code"
            else:
                out.append("\n" if c == "\n" else " "); i += 1
    return "".join(out)


def match_brace(s, open_pos):
    depth = 0
    for k in range(open_pos, len(s)):
        if s[k] == "{":
            depth += 1
        elif s[k] == "}":
            depth -= 1
            if depth == 0:
                return k
    return -1


def match_paren(s, open_pos):
    depth = 0
    for k in range(open_pos, len(s)):
        if s[k] == "(":
            depth += 1
        elif s[k] == ")":
            depth -= 1
            if depth == 0:
                return k
    return -1


def line_of(s, pos):
    return s.count("\n", 0, pos) + 1


def method_spans(s):
    spans = {}
    for m in SIG_RE.finditer(s):
        name = m.group(1)
        brace = s.find("{", m.end() - 1)
        if brace < 0:
            continue
        # 方法体必须在同一行或紧邻行开始，避免把字段/调用当方法
        between = s[m.end() - (1 if s[m.end() - 1:m.end()] == "{" else 0):brace]
        if ";" in between or "\n\n" in between:
            continue
        close = match_brace(s, brace)
        if close > brace:
            spans[name] = (m.start(), brace, close)
    return spans


def try_ranges(s):
    out = []
    for m in re.finditer(r"\btry\b", s):
        k = m.end()
        while k < len(s) and s[k].isspace():
            k += 1
        if k >= len(s) or s[k] != "{":
            continue
        close = match_brace(s, k)
        if close < 0:
            continue
        k2 = close + 1
        while k2 < len(s) and s[k2].isspace():
            k2 += 1
        if s.startswith("catch", k2) or s.startswith("finally", k2):
            out.append((m.start(), close))
    return out


def begininvoke_sites(s):
    sites = []
    for m in re.finditer(r"\bBeginInvoke\s*\(", s):
        op = m.end() - 1
        cp = match_paren(s, op)
        if cp < 0:
            continue
        args = s[op + 1:cp]
        delegate_start = delegate_end = -1
        dm = re.search(r"\bdelegate\b[^{]*\{", args)
        if dm:
            rel = dm.end() - 1
            close_rel = match_brace(args, rel)
            if close_rel > rel:
                delegate_start = op + 1 + rel
                delegate_end = op + 1 + close_rel
        sites.append(dict(pos=m.start(), line=line_of(s, m.start()),
                          args_start=op + 1, args_end=cp,
                          delegate_start=delegate_start, delegate_end=delegate_end))
    return sites


def nearest_method(spans, pos):
    best = ("?", -1)
    for name, (start, _b, _c) in spans.items():
        if start <= pos and start > best[1]:
            best = (name, start)
    return best[0]


def analyze(text):
    s = strip_cs(text)
    spans = method_spans(s)
    trs = try_ranges(s)
    sites = begininvoke_sites(s)
    lines = s.splitlines()

    # T1 同步 Invoke
    sync = [m.start() for m in re.finditer(r"(?<!Begin)(?<!End)\bInvoke\s*\(", s)]

    # T2 HTTP Handle 线程直接调用的静态入口中的 UI 直接写
    handle_range = spans.get("Handle")
    direct_names = []
    if handle_range:
        hb = s[handle_range[1]:handle_range[2]]
        for m in re.finditer(r"(?:DesktopPet|dao)\.(\w+)\s*\(", hb):
            nm = m.group(1)
            if nm not in direct_names:
                direct_names.append(nm)
    # 也扫描 Async handler? 保持 Handle 为 HTTP 线程入口
    begin_call_ranges = [(x["pos"], x["args_end"]) for x in sites]
    bg_write_lines = {}
    direct_check = []
    for nm in direct_names:
        if nm not in spans:
            continue
        bstart, bb, bclose = spans[nm]
        body = s[bb:bclose]
        for rx in (UI_FIELD_WRITE_RE, UI_CALL_WRITE_RE):
            for m in rx.finditer(body):
                gpos = bb + m.start()
                if any(a <= gpos <= b for a, b in begin_call_ranges):
                    continue
                ln = line_of(s, gpos)
                bg_write_lines.setdefault(ln, []).append("%s:%s" % (nm, m.group(0).strip()))
    # MusicPlay 内部 ThreadPool 回调里的 m2.actHold 属于后台线程直接写
    if "MusicPlay" in spans:
        bstart, bb, bclose = spans["MusicPlay"]
        body = s[bb:bclose]
        for m in UI_FIELD_WRITE_RE.finditer(body):
            gpos = bb + m.start()
            if any(a <= gpos <= b for a, b in begin_call_ranges):
                continue
            ln = line_of(s, gpos)
            if ln not in bg_write_lines:
                bg_write_lines.setdefault(ln, []).append("MusicPlay:" + m.group(0).strip())
    # 以行去重也按方法汇总
    by_method = {}
    for ln, items in sorted(bg_write_lines.items()):
        for it in items:
            mn = it.split(":", 1)[0]
            by_method.setdefault(mn, set()).add(ln)
    bg_detail = ",".join("%s×%d行" % (k, len(v)) for k, v in sorted(by_method.items()))

    # T3 调用点防护
    unguarded = []
    guarded_try = guarded_handle = 0
    for site in sites:
        pos = site["pos"]
        in_try = any(a <= pos <= b for a, b in trs)
        lo = max(0, site["line"] - 16)
        window = "\n".join(lines[lo:site["line"] - 1]) if site["line"] > 1 else ""
        near_guard = bool(HANDLE_GUARD_RE.search(window))
        if in_try:
            guarded_try += 1
        if near_guard:
            guarded_handle += 1
        if not in_try and not near_guard:
            unguarded.append("%s:L%d" % (nearest_method(spans, pos), site["line"]))

    # T4 回调委托体入口销毁守卫；T5 委托体整体 try/catch 包裹
    cb_guarded = 0
    cb_missing = []
    local_catch = 0
    catch_missing = []
    for site in sites:
        if site["delegate_start"] >= 0:
            body = s[site["delegate_start"]:site["delegate_end"] + 1]
            if re.search(r"\bIsDisposed\b|\bDisposing\b|\bIsHandleCreated\b", body):
                cb_guarded += 1
            else:
                cb_missing.append("%s:L%d" % (nearest_method(spans, site["pos"]), site["line"]))
            inner = body[body.find("{") + 1:body.rfind("}")].strip()
            wrapped = bool(re.match(r"^try\s*\{", inner)) and ("catch" in inner)
            if wrapped:
                local_catch += 1
            else:
                catch_missing.append("%s:L%d" % (nearest_method(spans, site["pos"]), site["line"]))
        else:
            cb_missing.append("%s:L%d(no-delegate)" % (nearest_method(spans, site["pos"]), site["line"]))
            catch_missing.append("%s:L%d(no-delegate)" % (nearest_method(spans, site["pos"]), site["line"]))

    # 全局异常兜底（信息项；不作为本地 catch 的替代）
    has_ui = bool(re.search(r"Application\.ThreadException\s*\+=", s)) and ("LogCrash" in s)
    has_domain = bool(re.search(r"AppDomain\.CurrentDomain\.UnhandledException\s*\+=", s)) and ("LogCrash" in s)
    global_handler = 1 if (has_ui and has_domain) else 0

    # T6 关闭路径
    close_ok = False
    close_detail = "missing OnFormClosing"
    if "OnFormClosing" in spans:
        cs, cb, cc = spans["OnFormClosing"]
        cb_body = s[cb:cc]
        has_pump = bool(re.search(r"pump\s*\.\s*Dispose\s*\(", cb_body))
        has_wake = "wakeOn = false" in cb_body
        has_stopwake = "StopWakeProc" in cb_body
        has_block = bool(re.search(r"\b(?:Join|Sleep)\s*\(|\.Wait\s*\(|(?<!Begin)Invoke\s*\(", cb_body))
        pump_tick_ok = False
        if "PumpTick" in spans:
            ps, pb, pc = spans["PumpTick"]
            pb_body = s[pb:pc]
            pump_tick_ok = ("IsDisposed" in pb_body and "IsHandleCreated" in pb_body)
        close_ok = has_pump and has_wake and has_stopwake and not has_block and pump_tick_ok
        close_detail = "pump=%s wake=%s stopwake=%s block=%s pumpGuard=%s" % (
            has_pump, has_wake, has_stopwake, has_block, pump_tick_ok)

    rows = [
        ("T1", "无同步 Invoke 阻塞", len(sync) == 0, "syncInvoke=%d" % len(sync)),
        ("T2", "后台/网络线程不直接写 UI 状态", len(bg_write_lines) == 0,
         "bgWriteLines=%d threads=%d %s" % (len(bg_write_lines), len(direct_names),
                                           bg_detail or "无")),
        ("T3", "BeginInvoke 调用点有句柄/异常防护", len(unguarded) == 0,
         "total=%d tryGuarded=%d handleGuarded=%d unguarded=%d %s" % (
             len(sites), guarded_try, guarded_handle, len(unguarded),
             ",".join(unguarded) or "无")),
        ("T4", "BeginInvoke 回调入口检查 IsDisposed/Disposing", len(cb_missing) == 0,
         "guarded=%d/%d %s" % (cb_guarded, len(sites), ",".join(cb_missing[:6]) + ("…" if len(cb_missing) > 6 else "") if cb_missing else "无")),
        ("T5", "BeginInvoke 委托体本地 try/catch 包裹", len(catch_missing) == 0,
         "localCatch=%d/%d 全局兜底=%d(ThreadException=%s,UnhandledException=%s) 缺=%s" % (
             local_catch, len(sites), global_handler, has_ui, has_domain,
             ",".join(catch_missing[:6]) + ("…" if len(catch_missing) > 6 else "") if catch_missing else "无")),
        ("T6", "关闭路径不阻塞且停泵/守卫", close_ok, close_detail),
    ]
    return rows, dict(sites=len(sites), sync=len(sync), unguarded=len(unguarded),
                      cb_guarded=cb_guarded, bg_lines=len(bg_write_lines),
                      local_catch=local_catch, global_handler=global_handler,
                      bg_by_method=bg_detail, unguarded_list=unguarded, cb_missing=cb_missing)


def selftest():
    good = r'''
class DesktopPet : Form {
    static DesktopPet Self;
    void PumpTick(object o) {
        if (IsDisposed || !IsHandleCreated) return;
        try { BeginInvoke(new MethodInvoker(delegate() { try { if (IsDisposed) return; Say("x"); } catch { } })); } catch { }
    }
    static void PoseCmd(string cmd) {
        try { DesktopPet me = Self; if (me == null) return; if (me.IsHandleCreated) me.BeginInvoke(new MethodInvoker(delegate() { try { if (me.IsDisposed) return; me.lieHold = 1; } catch { } })); } catch { }
    }
    protected override void OnFormClosing(FormClosingEventArgs e) { try { if (pump != null) pump.Dispose(); } catch { } wakeOn = false; StopWakeProc(); base.OnFormClosing(e); }
    static void Main() {
        AppDomain.CurrentDomain.UnhandledException += delegate(object s, UnhandledExceptionEventArgs e) { LogCrash("U", (Exception)e.ExceptionObject); };
        Application.ThreadException += delegate(object s, ThreadExceptionEventArgs e) { LogCrash("UI", e.Exception); };
    }
    static void Handle(TcpClient c) { PoseCmd("lie"); }
}
'''
    bad = r'''
class DesktopPet : Form {
    static DesktopPet Self;
    void PumpTick(object o) { BeginInvoke(new MethodInvoker(delegate() { Say("x"); })); }
    static void PoseCmd(string cmd) { DesktopPet me = Self; me.lieHold = 2; me.Invalidate(); me.BeginInvoke(new MethodInvoker(delegate() { Say("x"); })); }
    void Foo() { Invoke(new Action(delegate() { Invalidate(); })); }
    static void Handle(TcpClient c) { DesktopPet.PoseCmd("lie"); }
}
'''
    rg, mg = analyze(good)
    rb, mb = analyze(bad)
    ok = all(r[2] for r in rg) and (not rb[0][2]) and (not rb[1][2]) and (not rb[3][2])
    print("SELFTEST good=%d/6 bad=passed-fail=%s" % (
        sum(1 for r in rg if r[2]),
        "ok" if ok else "bad"))
    for tag, rows in (("GOOD", rg), ("BAD", rb)):
        print("-- " + tag)
        for code, name, passed, note in rows:
            print("%s %s %s | %s" % ("PASS" if passed else "FAIL", code, name, note))
    print("SELFTEST|%s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--selftest" in sys.argv:
        return selftest()
    path = args[0] if args else PET
    text = io.open(path, encoding="utf-8-sig").read()
    rows, meta = analyze(text)
    for code, name, ok, note in rows:
        print("%s %s %s | %s" % ("PASS" if ok else "FAIL", code, name, note))
    p = sum(1 for _, _, ok, _ in rows if ok)
    f = len(rows) - p
    print("THREADCHK|checks=%d|pass=%d|fail=%d|%s|beginInvoke=%d|syncInvoke=%d|unguarded=%d|cbGuard=%d|bgWriteLines=%d|localCatch=%d|globalHandler=%d"
          % (len(rows), p, f, "PASS" if f == 0 else "FAIL", meta["sites"], meta["sync"],
             meta["unguarded"], meta["cb_guarded"], meta["bg_lines"], meta["local_catch"], meta["global_handler"]))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
