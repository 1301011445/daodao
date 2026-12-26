# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-26 第47类：界面键盘可达与动态偏好（WCAG 2.2 2.1.1 / 2.4.7 / 2.3.3）
"""界面键盘可达与动态偏好判据 K1-K4（静态读 dao.html，只判不改）

依据（来源 4 条，见 乐谱学习_第47类_键盘可达与动态偏好.md）：
  A. W3C WCAG 2.2 SC 2.4.7 Focus Visible (AA)：键盘可操作的界面必须有一种模式
     能看到焦点指示器。 https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html
  B. W3C WCAG 2.2 SC 2.4.13 Focus Appearance (AAA)：焦点指示面积至少相当于
     2 CSS px 厚的周长，且与未聚焦状态对比 >=3:1（本判据取 2px 作为可见下限）。
     https://www.w3.org/WAI/WCAG22/Understanding/focus-appearance.html
  C. W3C WCAG 2.2 SC 2.1.1 Keyboard (A)：所有功能应能通过键盘操作；
     原生 button 键盘激活走 click 事件，只绑 pointerdown 的按钮按 Enter/Space 不触发。
     https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html
  D. MDN prefers-reduced-motion + WCAG 2.2 SC 2.3.3 (AAA)：
     有非必要 transition/keyframes 时，应提供 @media (prefers-reduced-motion: reduce)
     将动画/过渡时长降到近 0 或 none，尊重系统“减少动态效果”设置。
     https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion

判据（全部有数值/结构阈值，独立跑输出 PASS/FAIL）：
  K1 焦点可见：CSS 至少有一条 :focus 或 :focus-visible 规则，其 outline 宽度 >=2px
     （或 box-shadow/border >=2px 的替代指示）。
  K2 键盘可操作：事件绑定到原生 button/a 时须有 click 或 keydown 处理器；
     cursor:pointer 的非原生 div/span 须同时有 tabindex>=0、role、keydown 处理器。
     iconBtn() 动态生成的 div 按钮也纳入（要求含 tabindex+role+keydown）。
  K3 可访问名称：静态 <button> 若可见文字为空或只有符号（✓ × 等），必须有
     aria-label 或 title；有中文/字母/数字可见文字视为有名称。
  K4 减少动态偏好：存在非零 transition/animation/@keyframes 时，必须有
     prefers-reduced-motion: reduce 媒体块，同时把 animation 与 transition
     设为 none 或时长 <=0.05s。

自检：--selftest 用正/负合成样本证明 4 条不是恒 PASS / 恒 FAIL。
用法：python -X utf8 无障碍状态判据.py [--selftest]
输出末行：A11YSTATE|checks=4|pass=X|fail=Y|PASS/FAIL
"""
import html as htmlmod
import io
import os
import re
import sys
from collections import defaultdict

ROOT = (r"F:\Daodao" if (os.name == "nt" and os.path.isdir(r"F:\Daodao"))
        else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")

T = {
    "focus_min_px": 2.0,
    "reduced_max_sec": 0.05,
}
NATIVE_INTERACTIVE = {"button", "a", "input", "select", "textarea"}
EVENTS = ("click", "pointerdown", "pointerup", "touchstart", "touchend", "keydown", "keyup")


def rd(p):
    return io.open(p, encoding="utf-8", errors="replace").read()


def get_html_parts(html):
    """Return (markup_without_script, all_js, css)."""
    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S | re.I)
    css = "\n".join(styles)
    markup = re.sub(r"<script[^>]*>.*?</script>", " ", html, flags=re.S | re.I)
    js = "\n".join(re.findall(r"<script[^>]*>(.*?)</script>", html, flags=re.S | re.I))
    return markup, js, css


def strip_css_comments(css):
    return re.sub(r"/\*.*?\*/", " ", css, flags=re.S)


def css_rules(css):
    """Top-level-ish selector/body pairs; enough for non-nested focus rules."""
    clean = strip_css_comments(css)
    out = []
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", clean):
        sel = re.sub(r"\s+", " ", sel.strip())
        if sel and not sel.startswith("@"):
            out.append((sel, body.strip()))
    return out


def split_selectors(sel):
    return [x.strip() for x in sel.split(",") if x.strip()]


def extract_media_block(css, keyword):
    """Return bodies of @media blocks whose prelude contains keyword, balanced braces."""
    clean = strip_css_comments(css)
    bodies = []
    for m in re.finditer(r"@media[^{]*" + keyword + r"[^{]*\{", clean, flags=re.I):
        i = clean.find("{", m.start())
        depth = 0
        for j in range(i, len(clean)):
            if clean[j] == "{":
                depth += 1
            elif clean[j] == "}":
                depth -= 1
                if depth == 0:
                    bodies.append(clean[i + 1:j])
                    break
    return bodies


def px_value(value):
    m = re.search(r"(\d+(?:\.\d+)?)\s*px", value or "", flags=re.I)
    return float(m.group(1)) if m else None


def parse_attrs(raw):
    d = {}
    for m in re.finditer(r"([\w:-]+)\s*=\s*([\"'])(.*?)\2", raw, flags=re.S):
        d[m.group(1).lower()] = htmlmod.unescape(m.group(3))
    return d


def parse_elements(markup):
    """id -> (tag, attrs_dict)."""
    tags, attrs = {}, {}
    for m in re.finditer(r"<([a-zA-Z][\w-]*)\b([^>]*\bid\s*=\s*[\"']([^\"']+)[\"'][^>]*)>", markup):
        idv = m.group(3)
        tags[idv] = m.group(1).lower()
        attrs[idv] = parse_attrs(m.group(2))
    return tags, attrs


def collect_handlers(js, tags, attrs, css):
    """Return id -> set(events) for event-bound controls."""
    var_ids = defaultdict(set)
    for m in re.finditer(r"(?:var|let|const)\s+(\w+)\s*=\s*document\.getElementById\(\s*[\"']([^\"']+)[\"']\s*\)", js):
        var_ids[m.group(1)].add(m.group(2))
    var_map = {k: next(iter(v)) for k, v in var_ids.items() if len(v) == 1}

    ev = defaultdict(set)
    pat = re.compile(
        r"(document\.getElementById\(\s*[\"']([^\"']+)[\"']\s*\)|([A-Za-z_$][\w$]*))"
        r"\.addEventListener\(\s*[\"'](" + "|".join(EVENTS) + r")[\"']",
        re.S,
    )
    for m in pat.finditer(js):
        idv = m.group(2) or var_map.get(m.group(3))
        if idv and idv in tags:
            ev[idv].add(m.group(4))

    # cursor:pointer 的 id 规则，用来识别 div/span 被做成按钮的情况
    pointer_ids = set()
    for sel, body in css_rules(css):
        if re.search(r"cursor\s*:\s*pointer", body, flags=re.I):
            for s in split_selectors(sel):
                m = re.match(r"^#([\w-]+)$", s)
                if m:
                    pointer_ids.add(m.group(1))
    return ev, pointer_ids


# ---------------- K1 Focus Visible ----------------
def check_k1(html):
    _, _, css = get_html_parts(html)
    rules = css_rules(css)
    focus_rules = []
    best_px = 0.0
    for sel, body in rules:
        if not re.search(r":focus(?:-visible|-within)?\b", sel, flags=re.I):
            continue
        focus_rules.append((sel, body))
        outline = re.search(r"(?<![-\w])outline\s*:\s*([^;]+)", body, flags=re.I)
        px = px_value(outline.group(1)) if outline else None
        if px is None:
            border = re.search(r"(?<![-\w])border\s*:\s*([^;]+)", body, flags=re.I)
            px = px_value(border.group(1)) if border else None
        if px is None and re.search(r"box-shadow\s*:\s*(?!none\b)[^;]+", body, flags=re.I):
            px = max(px or 0.0, T["focus_min_px"])
        if px is not None:
            best_px = max(best_px, px)
    ok = bool(focus_rules) and best_px >= T["focus_min_px"]
    detail = "focus_rules=%d outline_px=%.1f" % (len(focus_rules), best_px)
    return ok, detail


# ---------------- K2 Keyboard ----------------
def check_k2(html):
    markup, js, css = get_html_parts(html)
    tags, attrs = parse_elements(markup)
    ev, pointer_ids = collect_handlers(js, tags, attrs, css)

    controls, bad_native, bad_non_native, ok_ids = [], [], [], []
    for idv in sorted(ev):
        tag = tags.get(idv, "")
        a = attrs.get(idv, {})
        is_native = tag in NATIVE_INTERACTIVE
        is_non_native_ctrl = (not is_native) and (
            idv in pointer_ids or a.get("role", "").lower() in ("button", "link") or "tabindex" in a
        )
        if not (is_native or is_non_native_ctrl):
            continue
        controls.append(idv)
        events = ev[idv]
        if is_native:
            if tag in ("input", "select", "textarea"):
                ok_ids.append(idv)
            elif "click" in events or "keydown" in events or "keyup" in events:
                ok_ids.append(idv)
            else:
                bad_native.append("%s(%s:%s)" % (idv, tag, "+".join(sorted(events))))
        else:
            tab = a.get("tabindex", "")
            tab_ok = bool(re.match(r"^\d+$", tab.strip())) and int(tab.strip()) >= 0
            role_ok = bool(a.get("role", "").strip())
            key_ok = ("keydown" in events or "keyup" in events)
            if tab_ok and role_ok and key_ok:
                ok_ids.append(idv)
            else:
                miss = []
                if not tab_ok:
                    miss.append("no-tabindex")
                if not role_ok:
                    miss.append("no-role")
                if not key_ok:
                    miss.append("no-keydown")
                bad_non_native.append("%s(%s:%s)" % (idv, tag, ",".join(miss)))

    # iconBtn() 动态生成 div 按钮：同一函数体内检查 tabindex/role/keydown
    dyn_bad_n = 0
    fn = re.search(r"function\s+iconBtn\s*\([^)]*\)\s*\{", js)
    if fn:
        block = js[fn.start():fn.start() + 1500]
        calls = len(re.findall(r"iconBtn\(\s*SVG_", js))
        low = block.lower()
        if calls and not ("tabindex" in low and "role" in low and ("keydown" in low or "keyup" in low)):
            dyn_bad_n = calls

    bad = bad_native + bad_non_native
    ok = len(controls) > 0 and not bad and dyn_bad_n == 0
    detail = "controls=%d ok=%d bad=%d dyn_bad=%d" % (
        len(controls), len(ok_ids), len(bad), dyn_bad_n)
    if bad:
        detail += " [" + "; ".join(bad[:10]) + ("" if len(bad) <= 10 else "; ...") + "]"
    if dyn_bad_n:
        detail += " [iconBtn*%d(div:no-tabindex/role/keydown)]" % dyn_bad_n
    return ok, detail


# ---------------- K3 Accessible Name ----------------
def check_k3(html):
    # 连同 JS 字符串模板里生成的按钮一起扫（笔记列表的 ✓/× 按钮由 innerHTML 生成）
    btns = re.findall(r"<button\b([^>]*)>(.*?)</button>", html, flags=re.S | re.I)
    icon_only = named = 0
    bad = []
    for raw_attrs, inner in btns:
        a = parse_attrs(raw_attrs)
        text = htmlmod.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", inner))).strip()
        is_icon = (not text) or (not re.search(r"[\w\u4e00-\u9fff]", text))
        if not is_icon:
            continue
        icon_only += 1
        if a.get("aria-label", "").strip() or a.get("title", "").strip():
            named += 1
        else:
            idv = a.get("id") or a.get("class") or "button"
            bad.append("%s(%r)" % (idv, text))
    ok = len(btns) > 0 and not bad
    detail = "buttons=%d icon_only=%d named=%d bad=%d" % (len(btns), icon_only, named, len(bad))
    if bad:
        detail += " [" + "; ".join(bad[:8]) + "]"
    return ok, detail


# ---------------- K4 Reduced Motion ----------------
def motion_decl_specs(css):
    """Return (transition_count, animation_count, has_keyframes)."""
    clean = strip_css_comments(css)
    trans = 0
    anim = 0
    for m in re.finditer(r"(?<![-\w])transition\s*:\s*([^;]+)", clean, flags=re.I):
        v = m.group(1)
        if re.search(r"\d*\.?\d+\s*(?:ms|s)\b", v, flags=re.I) or "all" in v.lower():
            trans += 1
    for m in re.finditer(r"(?<![-\w])animation\s*:\s*([^;]+)", clean, flags=re.I):
        v = m.group(1)
        if "none" not in v.lower():
            anim += 1
    return trans, anim, bool(re.search(r"@keyframes\b", clean, flags=re.I))


def duration_ok(block, prop_kind):
    """True if block disables/shortens animation or transition."""
    if re.search(prop_kind + r"\s*:\s*none\b", block, flags=re.I):
        return True
    for m in re.finditer(r"(?<![-\w])" + prop_kind + r"-duration\s*:\s*([^;!}]+)", block, flags=re.I):
        v = m.group(1).strip()
        if re.search(r"(?<![\d.])(?:0|0?\.0+\d*|0?\.\d+)\s*(?:ms|s)\b", v, flags=re.I):
            mm = re.search(r"(\d*\.?\d+)\s*(ms|s)", v, flags=re.I)
            if mm:
                sec = float(mm.group(1)) / (1000.0 if mm.group(2).lower() == "ms" else 1.0)
                if sec <= T["reduced_max_sec"]:
                    return True
    return False


def check_k4(html):
    _, _, css = get_html_parts(html)
    trans, anim, keyframes = motion_decl_specs(css)
    has_motion = bool(trans or anim or keyframes)
    blocks = extract_media_block(css, r"prefers-reduced-motion")
    reduced_ok = False
    for b in blocks:
        if duration_ok(b, "animation") and duration_ok(b, "transition"):
            reduced_ok = True
            break
    ok = (not has_motion) or reduced_ok
    detail = "transition=%d animation=%d keyframes=%s reduced_media=%s reduced_ok=%s" % (
        trans, anim, keyframes, bool(blocks), reduced_ok)
    return ok, detail


def analyze(html):
    return [
        ("K1",) + check_k1(html),
        ("K2",) + check_k2(html),
        ("K3",) + check_k3(html),
        ("K4",) + check_k4(html),
    ]


GOOD = """<!doctype html><html><head><style>
button:focus-visible { outline: 2px solid #9fb0ff; outline-offset: 2px; }
#ok { transition: opacity .20s ease; }
@media (prefers-reduced-motion: reduce) {
  * { animation-duration: .01ms !important; transition-duration: .01ms !important; }
}
</style></head><body>
<button id="ok">发送</button>
<button id="icon" aria-label="关上">×</button>
<script>
document.getElementById('ok').addEventListener('click', function(){});
</script></body></html>"""

BAD = """<!doctype html><html><head><style>
button:focus { }
#x { cursor: pointer; transition: all .30s ease; }
</style></head><body>
<div id="x">电脑</div>
<button id="ptr">唱歌</button>
<button id="icon">×</button>
<script>
document.getElementById('x').addEventListener('click', function(){});
document.getElementById('ptr').addEventListener('pointerdown', function(){});
</script></body></html>"""


def selftest():
    good = analyze(GOOD)
    bad = analyze(BAD)
    gp = sum(1 for _, ok, _ in good if ok)
    bp = sum(1 for _, ok, _ in bad if ok)
    # 每条都要求判据在正样本全过、负样本全不过
    ok = gp == 4 and bp == 0
    for name, passed, detail in good:
        print("%s GOOD %s | %s" % ("PASS" if passed else "FAIL", name, detail))
    for name, passed, detail in bad:
        print("%s BAD  %s | %s" % ("FAIL" if passed else "PASS", name, detail))
    print("SELFTEST|good=%d/4|bad=%d/4|%s" % (gp, bp, "PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv):
    if "--selftest" in argv:
        return selftest()
    if not os.path.isfile(HTML):
        print("缺少文件:", HTML)
        return 2
    html = rd(HTML)
    rows = analyze(html)
    npass = 0
    for name, passed, detail in rows:
        npass += 1 if passed else 0
        print("%s %s | %s" % ("PASS" if passed else "FAIL", name, detail))
    nfail = len(rows) - npass
    verdict = "PASS" if nfail == 0 else "FAIL"
    print("A11YSTATE|checks=%d|pass=%d|fail=%d|%s|html=%s" % (
        len(rows), npass, nfail, verdict, os.path.relpath(HTML, ROOT)))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))