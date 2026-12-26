# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-26 第46类：界面文字可读性（WCAG 2.2 对比度 + M3 字号 + 中文字体回退）
"""界面文字可读性判据 R1-R6（静态读 dao.html / pet.cs，只判不改）

依据（来源 4 条，见 乐谱学习_第46类_界面文字可读性.md）：
  A. W3C WCAG 2.2 SC 1.4.3 Contrast (Minimum)：普通文字 >= 4.5:1，
     大字号（>=24px，或 >=18.66px 且加粗 >=700）>= 3:1。
     https://w3c.github.io/wcag/understanding/contrast-minimum
  B. Material Design 3 Type scale tokens：关键基准 14，bodySmall 12/16，
     bodyMedium 14/20，bodyLarge 16/24；小号辅助文字最小档 labelSmall 11/16。
     https://m3.material.io/styles/typography/type-scale-tokens
  C. Microsoft Learn Font fallback：字体栈应按优先级列出能覆盖目标文字的字族，
     并留通用族/系统回落，避免缺字。 https://learn.microsoft.com/en-ca/globalization/fonts-layout/fonts
  D. W3C WCAG 2.2 SC 1.4.4 Resize text：文字应可放大到 200% 而不丢内容；
     viewport 设 user-scalable=no / maximum-scale=1 会阻止用户双指放大。
     https://w3c.github.io/wcag/guidelines/22/

判据（全部有数值阈值，独立跑输出 PASS/FAIL）：
  R1 字体栈：根 font-family 至少含 1 个中文字体名（PingFang SC / Microsoft YaHei /
     Noto Sans CJK / Source Han Sans 等）+ 1 个通用族（sans-serif / system-ui 等）。
  R2 字号双档：核心阅读元素（#bubble/#sayTxt/#saySend/#ovFt/#noteList .tx）最小
     font-size >= 14px，且页面全部显式 font-size 最小值 >= 11px（M3 labelSmall 下限）。
  R3 行高：多行正文（#bubble/#ovFt/#noteList .tx）line-height >= 1.4（M3 bodyMedium 20/14≈1.43）。
  R4 对比度：所有显式 color 规则按背景层合成后，普通文字 >= 4.5:1、大字号 >= 3.0:1；
     背景渐变/半透明按候选背景逐像素停靠取最坏对比度。
  R5 可缩放：viewport 不含 user-scalable=no，且 maximum-scale 不设 <2.0。
  R6 桌面 GDI 字体：pet.cs 中所有 new Font("族", Nf) 的 N >= 9pt 且字体族为中文可用族
     （Microsoft YaHei / Microsoft YaHei UI / SimSun / SimHei 等）。

自检：--selftest 用正/负合成样本证明六条不是恒 PASS / 恒 FAIL。
用法：python -X utf8 文字可读性判据.py [--selftest]
输出末行：READABILITY|checks=6|pass=X|fail=Y|PASS/FAIL
"""
import io
import os
import re
import sys
from html.parser import HTMLParser

ROOT = (r"F:\Daodao" if (os.name == "nt" and os.path.isdir(r"F:\Daodao"))
        else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
PET = os.path.join(ROOT, "src", "桌面分身", "pet.cs")
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")

T = {
    "core_min_px": 14.0,
    "aux_min_px": 11.0,
    "line_height_min": 1.4,
    "contrast_normal": 4.5,
    "contrast_large": 3.0,
    "large_px": 24.0,
    "large_bold_px": 18.66,
    "large_bold_weight": 700,
    "min_font_pt": 9.0,
    "max_scale_min": 2.0,
}

CORE_SELECTORS = ["#bubble", "#sayTxt", "#saySend", "#ovFt", "#noteList .tx"]
PROSE_SELECTORS = ["#bubble", "#ovFt", "#noteList .tx"]
CJK_FONT_HINTS = (
    "pingfang", "microsoft yahei", "微软雅黑", "noto sans cjk", "noto sans sc",
    "source han sans", "simsun", "宋体", "simhei", "黑体", "dengxian", "等线",
    "fangsong", "仿宋", "kaiti", "楷体", "hiragino sans gb", "wenquanyi",
)
GENERIC_FONT_HINTS = (
    "sans-serif", "serif", "monospace", "system-ui", "-apple-system",
    "ui-sans-serif", "segoe ui", "arial", "roboto",
)
WIN_CJK_FONTS = (
    "microsoft yahei", "microsoft yahei ui", "微软雅黑", "simsun", "宋体",
    "simhei", "黑体", "dengxian", "等线", "fangsong", "仿宋", "kaiti", "楷体",
    "noto sans cjk", "source han sans",
)


def rd(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def strip_css_comments(css):
    return re.sub(r"/\*.*?\*/", " ", css, flags=re.S)


def get_css(html):
    return "\n".join(re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S | re.I))


def parse_css_rules(css):
    clean = strip_css_comments(css)
    rules = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", clean):
        sel = re.sub(r"\s+", " ", sel.strip())
        body = body.strip()
        if sel:
            rules.append((sel, body))
    return rules


def parse_color(token):
    """Return (r,g,b,a) or None. Supports #rgb/#rrggbb/#rrggbbaa and rgb()/rgba()."""
    if token is None:
        return None
    v = token.strip().lower()
    m = re.match(r"#([0-9a-f]{3,8})\b", v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) in (6, 8):
            a = int(h[6:8], 16) / 255.0 if len(h) == 8 else 1.0
            return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
        return None
    m = re.match(r"rgba?\(([^)]+)\)", v)
    if m:
        raw = m.group(1).replace("/", ",")
        parts = [x.strip() for x in raw.split(",") if x.strip()]
        if len(parts) >= 3:
            rgb = []
            for x in parts[:3]:
                if x.endswith("%"):
                    rgb.append(float(x[:-1]) * 2.55)
                else:
                    rgb.append(float(x))
            a = 1.0
            if len(parts) > 3:
                a = float(parts[3][:-1]) / 100.0 if parts[3].endswith("%") else float(parts[3])
            return (rgb[0], rgb[1], rgb[2], max(0.0, min(1.0, a)))
    return None


def decl_value(body, prop):
    m = re.search(r"(?<![-\w])" + re.escape(prop) + r"\s*:\s*([^;]+)", body, flags=re.I)
    return m.group(1).strip() if m else None


def colors_in_value(v):
    if not v:
        return []
    out = []
    for cm in re.finditer(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)", v):
        c = parse_color(cm.group(0))
        if c:
            out.append(c)
    return out


def blend(fg, bg):
    a = fg[3]
    return (fg[0] * a + bg[0] * (1 - a),
            fg[1] * a + bg[1] * (1 - a),
            fg[2] * a + bg[2] * (1 - a))


def rel_lum(c):
    def f(x):
        x = x / 255.0
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def split_selectors(sel):
    return [x.strip() for x in sel.split(",") if x.strip()]


def find_rule(rules, selector):
    for s, b in rules:
        if selector in split_selectors(s):
            return b
    return None


VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link",
             "meta", "param", "source", "track", "wbr"}


class _IdAncestorParser(HTMLParser):
    """Record ancestors (ids only, outer -> inner) for every element carrying an id."""
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.stack = []          # [(tag, id_or_None)]
        self.anc = {}            # id -> [ancestor ids outer->inner]

    def _push(self, tag, attrs):
        d = dict(attrs)
        idv = d.get("id")
        if idv:
            self.anc[idv] = [x[1] for x in self.stack if x[1] and x[1] != idv]
        if tag not in VOID_TAGS:
            self.stack.append((tag, idv))

    def handle_starttag(self, tag, attrs):
        self._push(tag, attrs)

    def handle_startendtag(self, tag, attrs):
        d = dict(attrs)
        idv = d.get("id")
        if idv:
            self.anc[idv] = [x[1] for x in self.stack if x[1] and x[1] != idv]

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def dom_id_ancestors(html):
    p = _IdAncestorParser()
    try:
        p.feed(html)
    except Exception:
        pass
    return p.anc


def _bg_cols_of(body):
    return colors_in_value(decl_value(body, "background") or decl_value(body, "background-color"))


def background_layers(rules, idx, html_anc=None):
    """Return list of background color-lists from root to self for selector of rules[idx]."""
    sel, body = rules[idx]
    layers = []
    seen_anc = set()
    # 1) ancestor selectors by dropping trailing simple selectors (CSS-only heuristics)
    toks = sel.split()
    for k in range(1, len(toks)):
        anc = " ".join(toks[:k])
        for j in range(idx):
            if anc in split_selectors(rules[j][0]):
                cols = _bg_cols_of(rules[j][1])
                if cols:
                    layers.append(cols)
                    seen_anc.add(anc)
                break
    # 2) DOM ancestors for the first ID in the subject selector (#noteList inside #noteCard)
    if html_anc:
        m = re.search(r"#([A-Za-z_][\w-]*)", toks[0]) if toks else None
        if m:
            for aid in html_anc.get(m.group(1), []):
                key = "#" + aid
                if key in seen_anc:
                    continue
                b2 = find_rule(rules, key)
                if b2:
                    cols = _bg_cols_of(b2)
                    if cols:
                        layers.append(cols)
                        seen_anc.add(key)
    cols = _bg_cols_of(body)
    if cols:
        layers.append(cols)
    return layers


def background_candidates(rules, idx, base_stops, html_anc=None):
    cands = [tuple(b[:3]) for b in base_stops] or [(14, 21, 38)]
    for layer in background_layers(rules, idx, html_anc):
        nxt = []
        for prev in cands:
            for c in layer:
                nxt.append(tuple(blend(c, prev)))
        # de-dup rounded
        seen = set()
        uniq = []
        for c in nxt:
            key = tuple(round(x) for x in c)
            if key not in seen:
                seen.add(key)
                uniq.append(c)
        cands = uniq[:64]
    return cands


def is_large_text(body):
    fs = decl_value(body, "font-size")
    fw = decl_value(body, "font-weight")
    px = None
    if fs:
        m = re.match(r"([0-9.]+)\s*px", fs, flags=re.I)
        if m:
            px = float(m.group(1))
    weight = 400
    if fw:
        if fw.strip().lower() in ("bold", "bolder"):
            weight = 700
        else:
            m = re.match(r"(\d+)", fw)
            if m:
                weight = int(m.group(1))
    if px is not None:
        if px >= T["large_px"]:
            return True
        if px >= T["large_bold_px"] and weight >= T["large_bold_weight"]:
            return True
    return False


def judge(html_src, pet_src):
    html = re.sub(r"<!--.*?-->", " ", html_src, flags=re.S)
    css = get_css(html)
    rules = parse_css_rules(css)
    html_anc = dom_id_ancestors(html)
    rows = []

    def chk(name, ok, detail):
        rows.append((name, bool(ok), detail))

    # ---- R1 font stack ----
    body_rule = find_rule(rules, "html") or find_rule(rules, "body") or (rules[0][1] if rules else "")
    for s, b in rules:
        if "html" in split_selectors(s) and "body" in split_selectors(s):
            body_rule = b
            break
    ff = decl_value(body_rule, "font-family") or ""
    low = ff.lower()
    has_cjk = any(x in low for x in CJK_FONT_HINTS)
    has_generic = any(x in low for x in GENERIC_FONT_HINTS)
    chk("R1 中文字体栈+通用回退", has_cjk and has_generic,
        "cjk=%s generic=%s family=%s" % (has_cjk, has_generic, ff[:90] or "NA"))

    # ---- R2 font sizes ----
    decls = []
    for s, b in rules:
        v = decl_value(b, "font-size")
        if v:
            m = re.match(r"([0-9.]+)\s*px", v, flags=re.I)
            if m:
                decls.append((s, float(m.group(1))))
    core_vals = []
    for sel in CORE_SELECTORS:
        b = find_rule(rules, sel)
        if b:
            v = decl_value(b, "font-size")
            m = re.match(r"([0-9.]+)\s*px", v or "", flags=re.I)
            if m:
                core_vals.append(float(m.group(1)))
    core_min = min(core_vals) if len(core_vals) == len(CORE_SELECTORS) else 0.0
    aux_sel, aux_min = (min(decls, key=lambda x: x[1]) if decls else ("NA", 0.0))
    r2_ok = core_min >= T["core_min_px"] and aux_min >= T["aux_min_px"] and len(core_vals) == len(CORE_SELECTORS) and len(decls) > 0
    chk("R2 字号双档 core>=14px aux>=11px", r2_ok,
        "core_min=%.1f/%.1f aux_min=%.1f (%s) decls=%d" % (
            core_min, T["core_min_px"], aux_min, aux_sel[:32], len(decls)))

    # ---- R3 line-height of prose ----
    lh_vals = []
    lh_missing = []
    for sel in PROSE_SELECTORS:
        b = find_rule(rules, sel)
        v = decl_value(b, "line-height") if b else None
        if v:
            m = re.match(r"([0-9.]+)\s*$", v.strip())
            if m:
                lh_vals.append((sel, float(m.group(1))))
                continue
        lh_missing.append(sel)
    lh_min = min((v for _, v in lh_vals), default=0.0)
    r3_ok = not lh_missing and lh_min >= T["line_height_min"]
    chk("R3 多行正文行高 >=1.4", r3_ok,
        "lh_min=%.2f missing=%s vals=%s" % (
            lh_min, ",".join(lh_missing) or "0",
            ",".join("%s=%.2f" % (s, v) for s, v in lh_vals)))

    # ---- R4 contrast ----
    base_body = find_rule(rules, "body") or body_rule
    base_cols = colors_in_value(decl_value(base_body, "background") or decl_value(base_body, "background-color"))
    base_stops = base_cols or [(14, 21, 38, 1.0)]
    n_text, n_fail = 0, 0
    worst = None
    fails = []
    for i, (sel, body) in enumerate(rules):
        cv = decl_value(body, "color")
        if not cv:
            continue
        fg_list = colors_in_value(cv)
        if not fg_list:
            continue
        fg = fg_list[0]
        cands = background_candidates(rules, i, base_stops, html_anc)
        min_ratio = 999.0
        worst_bg = None
        for bg in cands:
            fgc = blend(fg, bg)
            r = contrast(fgc, bg)
            if r < min_ratio:
                min_ratio, worst_bg = r, bg
        need = T["contrast_large"] if is_large_text(body) else T["contrast_normal"]
        n_text += 1
        if min_ratio + 1e-9 < need:
            n_fail += 1
            if worst is None or min_ratio < worst[0]:
                worst = (min_ratio, sel, need, fg, worst_bg, decl_value(body, "font-size") or "")
            fails.append("%s %.2f<%.1f" % (sel[:28], min_ratio, need))
    r4_ok = n_text > 0 and n_fail == 0
    if worst:
        detail = "text_rules=%d fail=%d worst=%s ratio=%.2f need=%.1f fg=#%02x%02x%02x bg=#%02x%02x%02x fs=%s fails=%s" % (
            n_text, n_fail, worst[1][:28], worst[0], worst[2],
            int(worst[3][0]), int(worst[3][1]), int(worst[3][2]),
            int(worst[4][0]), int(worst[4][1]), int(worst[4][2]),
            worst[5] or "inherit", ",".join(fails[:5]))
    else:
        detail = "text_rules=%d fail=0" % n_text
    chk("R4 WCAG 对比度 normal>=4.5 large>=3", r4_ok, detail)

    # ---- R5 viewport zoom ----
    vm = re.search(r"<meta[^>]+name=[\"']viewport[\"'][^>]*>", html, flags=re.I)
    content = ""
    if vm:
        cm = re.search(r"content=[\"']([^\"']*)[\"']", vm.group(0), flags=re.I)
        content = cm.group(1) if cm else ""
    no_zoom = bool(re.search(r"user-scalable\s*=\s*no\b", content, flags=re.I))
    ms = re.search(r"maximum-scale\s*=\s*([0-9.]+)", content, flags=re.I)
    max_scale = float(ms.group(1)) if ms else None
    r5_ok = bool(vm) and (not no_zoom) and (max_scale is None or max_scale >= T["max_scale_min"])
    chk("R5 允许用户缩放(max-scale>=2)", r5_ok,
        "viewport=%s user-scalable=no:%s maximum-scale=%s" % (
            "yes" if vm else "no", no_zoom, ("%.1f" % max_scale) if max_scale is not None else "unset"))

    # ---- R6 desktop GDI fonts ----
    pet = re.sub(r"/\*.*?\*/", " ", pet_src, flags=re.S)
    pet = "\n".join(ln.split("//")[0] for ln in pet.splitlines())
    fonts = []
    for m in re.finditer(r"new\s+Font\s*\(\s*\"([^\"]+)\"\s*,\s*([0-9.]+)f", pet):
        fonts.append((m.group(1), float(m.group(2))))
    bad_fonts = [x for x in fonts if x[1] < T["min_font_pt"] or not any(h in x[0].lower() for h in WIN_CJK_FONTS)]
    r6_ok = len(fonts) > 0 and not bad_fonts
    if fonts:
        detail = "n=%d min_pt=%.1f families=%s bad=%s" % (
            len(fonts), min(x[1] for x in fonts),
            "|".join(sorted(set(x[0] for x in fonts))), ";".join("%s/%.1f" % x for x in bad_fonts[:5]) or "0")
    else:
        detail = "n=0 (no new Font literals)"
    chk("R6 桌面 GDI 中文字体>=9pt", r6_ok, detail)

    npass = sum(1 for _, ok, _ in rows if ok)
    nfail = len(rows) - npass
    return rows, npass, nfail


GOOD_HTML = r'''<!doctype html><html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
html, body { background: #101826; color: #e6edf7; font-family: "Microsoft YaHei", system-ui, sans-serif; }
#bubble { font-size: 16px; line-height: 1.5; background: #f7f8fa; color: #18202f; }
#sayTxt { font-size: 16px; background: #111826; color: #ffffff; }
#saySend { font-size: 16px; font-weight: 700; background: #2b4acb; color: #ffffff; }
#ovFt { font-size: 14px; line-height: 1.5; color: #cfd9eb; }
#noteList .tx { font-size: 16px; line-height: 1.5; color: #eef2ff; }
#hint { font-size: 12px; color: #b9c6dd; }
</style></head><body></body></html>'''
GOOD_PET = 'Font a = new Font("Microsoft YaHei UI", 10f); Font b = new Font("Microsoft YaHei", 9f);'

BAD_HTML = r'''<!doctype html><html><head>
<meta name="viewport" content="width=device-width, initial-scale=1, maximum-scale=1, user-scalable=no">
<style>
html, body { background: #101826; color: #555555; font-family: Arial; }
#bubble { font-size: 10px; line-height: 1.0; background: #444444; color: #555555; }
#sayTxt { font-size: 10px; background: #222222; color: #333333; }
#saySend { font-size: 10px; background: #222222; color: #333333; }
#ovFt { font-size: 10px; line-height: 1.0; color: #444444; }
#noteList .tx { font-size: 10px; line-height: 1.0; color: #444444; }
#whoTag .tw { font-size: 10px; color: #666666; }
</style></head><body></body></html>'''
BAD_PET = 'Font a = new Font("Arial", 7f);'


def selftest():
    rows, p, f = judge(GOOD_HTML, GOOD_PET)
    bad_rows, bp, bf = judge(BAD_HTML, BAD_PET)
    ok = (p == 6 and f == 0 and bp == 0 and bf == 6)
    for name, ok1, detail in rows:
        print("%s [good] %s | %s" % ("PASS" if ok1 else "FAIL", name, detail))
    for name, ok1, detail in bad_rows:
        print("%s [bad ] %s | %s" % ("PASS" if ok1 else "FAIL", name, detail))
    print("SELFTEST|good=%d/6|bad=%d/6|%s" % (p, bp, "PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main():
    if "--selftest" in sys.argv:
        return selftest()
    if not os.path.isfile(HTML):
        print("READABILITY|checks=6|pass=0|fail=6|FAIL|dao.html missing")
        return 1
    html_src = rd(HTML)
    pet_src = rd(PET) if os.path.isfile(PET) else ""
    rows, npass, nfail = judge(html_src, pet_src)
    for name, ok, detail in rows:
        print("%s %s | %s" % ("PASS" if ok else "FAIL", name, detail))
    print("READABILITY|checks=%d|pass=%d|fail=%d|%s|html=%s|pet=%s" % (
        len(rows), npass, nfail, "PASS" if nfail == 0 else "FAIL",
        os.path.relpath(HTML, ROOT), os.path.relpath(PET, ROOT) if pet_src else "missing"))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())