# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | 第52类首版：WinForms 定时器与 IDisposable 释放判据
"""第52类 WinForms 定时器与 IDisposable 释放判据（静态核对 pet.cs）

判据（来源：Microsoft Learn System.Windows.Forms.Timer 类 / System.Threading.Timer 类 /
System.Threading.Timer.Dispose / 实现 Dispose 方法 / IDisposable.Dispose）：
  D1 线程池泵 System.Threading.Timer pump：OnFormClosing 内 pump.Dispose()；
     PumpTick 入口含 IsDisposed 与 IsHandleCreated 双守卫
  D2 Forms.Timer 在用字段（anim/noteTimer/modeWatch/slideTimer）在 OnFormClosing 内
     Stop() 或 Dispose()（或 Enabled=false）；未停未释 = 0
  D3 Timer 字段死声明 = 0（声明了却从未 new、从未使用：memTimer/briefTimer/learnTimer）
  D4 一次性局部 Timer（Tick 内有 Stop）= 必须同时 Dispose（既停必释；缺 = 0）
  D5 循环型局部 Timer（Tick 内既无 Stop 也无 Dispose）= 不得只挂局部变量上
     （关闭路径够不着；须提成字段并在关闭路径停，缺 = 0）
  D6 每个 Tick 委托体整体 try/catch 包裹（Tick 抛异常算 untrapped 走 Application.ThreadException，
     官方：此时应用可能处于未知状态；缺 = 0）

用法：python -X utf8 定时器释放判据.py [pet.cs路径] [--selftest]
输出末行：TIMERCHK|checks=6|pass=x|fail=y|PASS/FAIL|formsFields=n|usedFields=n|closedFields=n|
         deadFields=n|locals=n|oneShot=n|oneShotOk=n|loopLocals=n|ticks=n|tickUnwrapped=n|pumpDispose=n|pumpGuard=n
"""
import io
import re
import sys

PET = r"F:\Daodao\src\桌面分身\pet.cs"

FIELD_DECL_RE = re.compile(r"(?m)^[ \t]*(?:System\.Windows\.Forms\.)?Timer\s+(\w+)\s*;")
LOCAL_NEW_RE = re.compile(
    r"(?m)^[ \t]*(?:System\.Windows\.Forms\.|System\.Threading\.)?Timer\s+(\w+)\s*=\s*new\s+"
    r"(?:System\.Windows\.Forms\.|System\.Threading\.)?Timer\s*\(")
TICK_RE = re.compile(r"\b(\w+)\s*\.\s*Tick\s*\+=")
SIG_RE = re.compile(
    r"(?m)^[ \t]*(?:(?:public|private|protected|internal)\s+)?(?:static\s+)?"
    r"(?:override\s+|virtual\s+|sealed\s+|unsafe\s+)?"
    r"(?:void|string|int|bool|double|float|long|object|Form|IAsyncResult|"
    r"string\[\]|bool\[\]|Bitmap\[\]|List<[^>]+>)\s+(\w+)\s*\([^;\n]*\)\s*(?:\{|$)")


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


def line_of(s, pos):
    return s.count("\n", 0, pos) + 1


def method_spans(s):
    spans = {}
    for m in SIG_RE.finditer(s):
        name = m.group(1)
        brace = s.find("{", m.end() - 1)
        if brace < 0:
            continue
        between = s[m.end() - (1 if s[m.end() - 1:m.end()] == "{" else 0):brace]
        if ";" in between or "\n\n" in between:
            continue
        close = match_brace(s, brace)
        if close > brace:
            spans[name] = (m.start(), brace, close)
    return spans


def tick_bodies(s, spans):
    """返回 [(计时器名, 订阅位置, 委托体(含大括号) 或 None)]"""
    out = []
    for m in TICK_RE.finditer(s):
        name = m.group(1)
        k = m.end()
        while k < len(s) and s[k].isspace():
            k += 1
        body = None
        if s.startswith("new EventHandler", k) or s.startswith("new System.EventHandler", k):
            hm = re.match(r"new\s+(?:System\.)?EventHandler\s*\(\s*(\w+)\s*\)", s[k:])
            if hm and hm.group(1) in spans:
                _a, b, c = spans[hm.group(1)]
                body = s[b:c + 1]
        elif s.startswith("delegate", k):
            b = s.find("{", k)
            if b >= 0 and b - k < 200:
                c = match_brace(s, b)
                if c > b:
                    body = s[b:c + 1]
        out.append((name, m.start(), body))
    return out


def wrapped_try(body):
    if not body:
        return False
    inner = body[body.find("{") + 1: body.rfind("}")].strip()
    return inner.startswith("try") and ("catch" in inner)


def analyze(text):
    s = strip_cs(text)
    spans = method_spans(s)
    ticks = tick_bodies(s, spans)
    decls = [(m.group(1), m.start()) for m in FIELD_DECL_RE.finditer(s)]
    locals_ = [(m.group(1), m.start()) for m in LOCAL_NEW_RE.finditer(s)]

    # ---- 字段
    field_names = [d[0] for d in decls]
    dead_fields = []
    used_fields = []
    for nm, _pos in decls:
        refs = len(re.findall(r"\b%s\b" % re.escape(nm), s))
        if refs <= 1:
            dead_fields.append(nm)
        else:
            used_fields.append(nm)

    # ---- OnFormClosing
    close_body = ""
    if "OnFormClosing" in spans:
        _a, _b, _c = spans["OnFormClosing"]
        close_body = s[_b:_c]
    closed_fields = []
    for nm in used_fields:
        if (re.search(r"\b%s\s*\.\s*(?:Stop|Dispose)\s*\(" % re.escape(nm), close_body)
                or re.search(r"\b%s\s*\.\s*Enabled\s*=\s*false\b" % re.escape(nm), close_body)):
            closed_fields.append(nm)

    # ---- 局部计时器
    tick_by_name = {}
    for nm, pos, body in ticks:
        tick_by_name.setdefault(nm, []).append((pos, body))
    oneShot, oneShotOk, oneShotBad, loopLocals = 0, 0, [], []
    local_detail = []
    for nm, pos in locals_:
        cand = [t for t in tick_by_name.get(nm, []) if t[0] > pos]
        body = cand[0][1] if cand else None
        has_stop = bool(body and re.search(r"\b%s\s*\.\s*Stop\s*\(" % re.escape(nm), body))
        has_disp = bool(body and re.search(r"\b%s\s*\.\s*Dispose\s*\(" % re.escape(nm), body))
        ln = line_of(s, pos)
        if has_stop:
            oneShot += 1
            if has_disp:
                oneShotOk += 1
            else:
                oneShotBad.append("%s:L%d" % (nm, ln))
        elif not has_disp:
            loopLocals.append("%s:L%d" % (nm, ln))
        local_detail.append((nm, ln, has_stop, has_disp))

    # ---- 线程池泵
    pump_dispose = bool(re.search(r"\bpump\s*\.\s*Dispose\s*\(", close_body))
    pump_guard = False
    if "PumpTick" in spans:
        _a, b, c = spans["PumpTick"]
        pb = s[b:c]
        pump_guard = ("IsDisposed" in pb) and ("IsHandleCreated" in pb)
    pump_created = bool(re.search(r"new\s+System\.Threading\.Timer\s*\(\s*PumpTick", s))

    # ---- Tick 委托异常包裹
    tick_unwrapped = []
    for nm, pos, body in ticks:
        if not wrapped_try(body):
            tick_unwrapped.append("%s:L%d" % (nm, line_of(s, pos)))

    rows = [
        ("D1", "Threading.Timer pump 关闭释放 + PumpTick 双守卫",
         pump_created and pump_dispose and pump_guard,
         "created=%d dispose=%d guard=%d" % (pump_created, pump_dispose, pump_guard)),
        ("D2", "Forms.Timer 在用字段在 OnFormClosing 停/释", len(closed_fields) == len(used_fields),
         "closed=%d/%d closed=%s 未停=%s" % (
             len(closed_fields), len(used_fields), ",".join(closed_fields) or "无",
             ",".join(["%s" % x for x in used_fields if x not in closed_fields]) or "无")),
        ("D3", "Timer 字段无死声明", len(dead_fields) == 0,
         "dead=%d %s" % (len(dead_fields), ",".join(dead_fields) or "无")),
        ("D4", "一次性局部 Timer 既停必释（Tick 内 Stop 且 Dispose）", len(oneShotBad) == 0,
         "oneShot=%d ok=%d 停而未释=%s" % (oneShot, oneShotOk, ",".join(oneShotBad) or "无")),
        ("D5", "循环型局部 Timer 不得只挂局部变量（关闭路径须够得着）", len(loopLocals) == 0,
         "loopLocals=%d %s" % (len(loopLocals), ",".join(loopLocals) or "无")),
        ("D6", "Tick 委托体整体 try/catch 包裹", len(tick_unwrapped) == 0,
         "ticks=%d unwrapped=%d %s" % (len(ticks), len(tick_unwrapped),
                                       ",".join(tick_unwrapped[:8]) + ("…" if len(tick_unwrapped) > 8 else ""))),
    ]
    meta = dict(formsFields=len(decls), usedFields=len(used_fields), closedFields=len(closed_fields),
                deadFields=len(dead_fields), locals=len(locals_), oneShot=oneShot, oneShotOk=oneShotOk,
                loopLocals=len(loopLocals), ticks=len(ticks), tickUnwrapped=len(tick_unwrapped),
                pumpDispose=int(pump_dispose), pumpGuard=int(pump_guard))
    return rows, meta


def selftest():
    good = r'''
class P : Form {
    System.Windows.Forms.Timer anim;
    System.Windows.Forms.Timer slideTimer;
    System.Threading.Timer pump;
    void Init() {
        anim = new Timer();
        anim.Tick += new EventHandler(OnTick);
        anim.Start();
        slideTimer = new System.Windows.Forms.Timer();
        slideTimer.Tick += delegate(object s, EventArgs e) { try { slideTimer.Stop(); slideTimer.Dispose(); } catch { } };
        slideTimer.Start();
        try {
            Timer ut = new Timer();
            ut.Interval = 5000;
            ut.Tick += delegate(object u, EventArgs e) { try { ut.Stop(); ut.Dispose(); } catch { } };
            ut.Start();
        } catch { }
        try { pump = new System.Threading.Timer(PumpTick, null, 10, 10); } catch { }
    }
    void OnTick(object s, EventArgs e) { try { t += 0.01f; } catch { } }
    void PumpTick(object o) { if (IsDisposed || !IsHandleCreated) return; try { BeginInvoke(new MethodInvoker(delegate() { })); } catch { } }
    protected override void OnFormClosing(FormClosingEventArgs e) {
        try { anim.Stop(); anim.Dispose(); slideTimer.Stop(); slideTimer.Dispose(); } catch { }
        try { if (pump != null) pump.Dispose(); } catch { }
        base.OnFormClosing(e);
    }
}
'''
    bad = r'''
class P : Form {
    System.Windows.Forms.Timer anim;
    System.Windows.Forms.Timer memTimer;
    System.Threading.Timer pump;
    void Init() {
        anim = new Timer();
        anim.Tick += new EventHandler(OnTick);
        anim.Start();
        Timer hg = new Timer();
        hg.Tick += delegate(object s, EventArgs e) { Say("x"); };
        hg.Start();
        Timer tc = new Timer();
        tc.Tick += delegate(object s, EventArgs e) { tc.Stop(); Close(); };
        tc.Start();
        pump = new System.Threading.Timer(PumpTick, null, 10, 10);
    }
    void OnTick(object s, EventArgs e) { t += 0.01f; }
    void PumpTick(object o) { BeginInvoke(new MethodInvoker(delegate() { })); }
    protected override void OnFormClosing(FormClosingEventArgs e) { base.OnFormClosing(e); }
}
'''
    rg, mg = analyze(good)
    rb, mb = analyze(bad)
    ok = all(r[2] for r in rg) and all(not r[2] for r in rb)
    print("SELFTEST good=%d/6 bad=%d/6 %s" % (
        sum(1 for r in rg if r[2]), sum(1 for r in rb if r[2]), "ok" if ok else "bad"))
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
    print("TIMERCHK|checks=%d|pass=%d|fail=%d|%s|formsFields=%d|usedFields=%d|closedFields=%d|deadFields=%d|"
          "locals=%d|oneShot=%d|oneShotOk=%d|loopLocals=%d|ticks=%d|tickUnwrapped=%d|pumpDispose=%d|pumpGuard=%d"
          % (len(rows), p, f, "PASS" if f == 0 else "FAIL", meta["formsFields"], meta["usedFields"],
             meta["closedFields"], meta["deadFields"], meta["locals"], meta["oneShot"], meta["oneShotOk"],
             meta["loopLocals"], meta["ticks"], meta["tickUnwrapped"], meta["pumpDispose"], meta["pumpGuard"]))
    return 0 if f == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
