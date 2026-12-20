# -*- coding: utf-8 -*-
"""第1类十二轮生成器：把十一轮 pet.cs 热路径里 123 处「用完即弃」的
using (SolidBrush/Pen x = new ...(...)) 机械改写成「按调用点槽位缓存」的
{ SolidBrush/Pen x = DaoBrushPool.Solid/Pen(SLOT, ...); <原块> }
并在文件末尾追加 DaoBrushPool（冷路径按槽 new 一次，热路径只改 .Color/.Width）。
- 不改任何绘制语义：原变量名、原语句/块原样保留，只是作用域外包一层 { }（与 using 作用域等价）。
- Pen 租出时复位 StartCap/EndCap/DashStyle/LineJoin（原文件 2 处改端点帽）。
用法：python3 _gen_十二轮.py <十一轮 pet.cs> <输出 pet.cs>
"""
import re
import sys

HOT = [
    ("PaintAlphaLayer", r"void PaintAlphaLayer\s*\("),
    ("OnPaint", r"protected override void OnPaint\s*\("),
    ("PaintBall", r"void PaintBall\s*\("),
    ("PaintAll", r"public void PaintAll\s*\("),
    ("PaintScene", r"public void PaintScene\s*\("),
    ("DrawWalkFrames", r"void DrawWalkFrames\s*\("),
    ("DrawPosePicture", r"void DrawPosePicture\s*\("),
    ("GetRim", r"Bitmap GetRim\s*\("),
    ("Hard", r"Bitmap Hard\s*\("),
    ("DrawMouthLayer", r"void DrawMouthLayer\s*\("),
    ("DrawBmpAlpha", r"void DrawBmpAlpha\s*\("),
    ("DrawPicture", r"void DrawPicture\s*\("),
    ("DrawSceneLife", r"void DrawSceneLife\s*\("),
    ("DrawScenery", r"void DrawScenery\s*\("),
    ("DrawActProps", r"void DrawActProps\s*\("),
    ("DrawSleepZ", r"void DrawSleepZ\s*\("),
    ("DrawStar", r"void DrawStar\s*\("),
    ("DrawMoodIcon", r"void DrawMoodIcon\s*\("),
    ("DrawBody", r"void DrawBody\s*\("),
    ("DrawFace", r"void DrawFace\s*\("),
]

USING_PAT = re.compile(r"using\s*\(\s*(SolidBrush|Pen)\s+(\w+)\s*=\s*new\s+(SolidBrush|Pen)\s*\(")


def block_span(s, pat):
    """与 每帧分配判据.py 的 block() 同口径（naive 花括号配对）。"""
    m = re.search(pat, s)
    if not m:
        return None
    i = s.find("{", m.end())
    if i < 0:
        return None
    depth, j = 0, i
    while j < len(s):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return i, j + 1
        j += 1
    return None


def skip_ws(s, k):
    while k < len(s) and s[k] in " \t\r\n":
        k += 1
    return k


def scan_balanced(s, k, open_ch, close_ch):
    """从 s[k]==open_ch 起找配对的 close_ch，跳过 // 与 /* */ 注释、字符串、字符字面量。"""
    d = 0
    n = len(s)
    while k < n:
        c = s[k]
        if c == "/" and k + 1 < n and s[k + 1] == "/":
            k = s.find("\n", k)
            if k < 0:
                return n
            continue
        if c == "/" and k + 1 < n and s[k + 1] == "*":
            k = s.find("*/", k + 2)
            k = n if k < 0 else k + 2
            continue
        if c == '"':
            k += 1
            while k < n and s[k] != '"':
                if s[k] == "\\":
                    k += 1
                k += 1
            k += 1
            continue
        if c == "'":
            k += 1
            while k < n and s[k] != "'":
                if s[k] == "\\":
                    k += 1
                k += 1
            k += 1
            continue
        if c == open_ch:
            d += 1
        elif c == close_ch:
            d -= 1
            if d == 0:
                return k
        k += 1
    raise ValueError("unbalanced")


def scan_stmt_end(s, k):
    """s[k] 是非 { 非 using 的语句起点：扫到同层的 ';' 返回其下标。"""
    d = 0
    n = len(s)
    while k < n:
        c = s[k]
        if c == "/" and k + 1 < n and s[k + 1] == "/":
            k = s.find("\n", k)
            if k < 0:
                return n - 1
            continue
        if c == '"':
            k += 1
            while k < n and s[k] != '"':
                if s[k] == "\\":
                    k += 1
                k += 1
            k += 1
            continue
        if c == "'":
            k += 1
            while k < n and s[k] != "'":
                if s[k] == "\\":
                    k += 1
                k += 1
            k += 1
            continue
        if c in "([{":
            d += 1
        elif c in ")]}":
            d -= 1
        elif c == ";" and d == 0:
            return k
        k += 1
    raise ValueError("stmt end not found")


class Conv(object):
    def __init__(self):
        self.sb = 0
        self.pen = 0
        self.log = []

    def conv_using(self, t, p):
        """t[p:] 以 'using (' 起。返回 (替换文本, 结束下标 exclusive)。"""
        m = USING_PAT.match(t, p)
        if not m:
            raise ValueError("not our using at %d: %r" % (p, t[p:p + 60]))
        typ, name, typ2 = m.group(1), m.group(2), m.group(3)
        assert typ == typ2
        # new Ctor( 的左括号
        lp = m.end() - 1
        rp = scan_balanced(t, lp, "(", ")")
        args = t[lp + 1:rp].strip()
        # using 头的右括号
        h = skip_ws(t, rp + 1)
        assert t[h] == ")", "using header close expected at %d: %r" % (h, t[h:h + 20])
        k = skip_ws(t, h + 1)
        if typ == "SolidBrush":
            call = "DaoBrushPool.Solid(%d, %s)" % (self.sb, args)
            self.sb += 1
        else:
            call = "DaoBrushPool.PenOf(%d, %s)" % (self.pen, args)
            self.pen += 1
        decl = "%s %s = %s;" % (typ, name, call)
        if t.startswith("using", k):
            inner, end = self.conv_using(t, k)
            self.log.append((typ, name, args[:60]))
            return "{ " + decl + " " + inner + " }", end
        if t[k] == "{":
            e = scan_balanced(t, k, "{", "}")
            stmt = t[k:e + 1]
            end = e + 1
        else:
            e = scan_stmt_end(t, k)
            stmt = t[k:e + 1]
            end = e + 1
        self.log.append((typ, name, args[:60]))
        return "{ " + decl + " " + stmt + " }", end


POOL_CLASS = r'''

// 2026-12-20（第1类十二轮）：GDI+ 笔刷/画笔按调用点槽位缓存——冷路径按槽建一次，热路径只改 .Color/.Width，不新建、不 Dispose
internal static class DaoBrushPool
{
    // 槽位数 = 热路径里被替换掉的 new SolidBrush(74) / new Pen(49) 调用点数（笔刷缓存判据.py B4 核对）
    internal const int SB_SLOTS = %d;
    internal const int PEN_SLOTS = %d;
    static readonly SolidBrush[] _sb = new SolidBrush[SB_SLOTS];
    static readonly Pen[] _pn = new Pen[PEN_SLOTS];

    internal static SolidBrush Solid(int slot, Color c)
    {
        SolidBrush b = _sb[slot];
        if (b == null)
        {
            b = new SolidBrush(c);
            _sb[slot] = b;
        }
        else
        {
            b.Color = c;
        }
        return b;
    }

    internal static Pen PenOf(int slot, Color c, float w)
    {
        Pen p = _pn[slot];
        if (p == null)
        {
            p = new Pen(c, w);
            _pn[slot] = p;
        }
        else
        {
            p.Color = c;
            p.Width = w;
            // 原文件有 2 处租出后改 StartCap/EndCap：复用前统一复位，避免上次的样式串到下一次
            p.StartCap = LineCap.Flat;
            p.EndCap = LineCap.Flat;
            p.DashStyle = DashStyle.Solid;
            p.LineJoin = LineJoin.Miter;
        }
        return p;
    }
}
'''


def main():
    src, dst = sys.argv[1], sys.argv[2]
    s = open(src, encoding="utf-8", errors="ignore").read()
    assert "class DaoBrushPool" not in s and "DaoBrushPool.Solid(" not in s, "already converted?"
    spans = []
    for name, pat in HOT:
        sp = block_span(s, pat)
        assert sp, name
        spans.append((name, sp[0], sp[1]))
    spans.sort(key=lambda x: x[1])
    total = 0
    out = s
    conv = Conv()
    for name, a, b in reversed(spans):
        t = out[a:b]
        ms = list(USING_PAT.finditer(t))
        for m in reversed(ms):
            rep, end = conv.conv_using(t, m.start())
            t = t[:m.start()] + rep + t[end:]
        if ms:
            print("%-16s converted %d" % (name, len(ms)))
        total += len(ms)
        out = out[:a] + t + out[b:]
    print("total converted", total, "sb slots", conv.sb, "pen slots", conv.pen)
    assert total == 123 and conv.sb == 74 and conv.pen == 49
    out = out.rstrip() + "\n" + (POOL_CLASS % (conv.sb, conv.pen))
    open(dst, "w", encoding="utf-8", newline="").write(out)
    print("written", dst, len(out.encode("utf-8")), "bytes")


if __name__ == "__main__":
    main()