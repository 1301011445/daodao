# -*- coding: utf-8 -*-
# 2026-12-30 第47类应用：修 Q-324（dao.html 键盘可达 K2 / 可访问名称 K3 / 减少动态偏好 K4）
import io, os, shutil, sys

ROOT = r"F:\Daodao"
HTML = os.path.join(ROOT, "src", "_apk", "assets", "dao.html")
BAK = os.path.join(ROOT, "_bak", "dao.html.bak_20261230_a11y")

s = io.open(HTML, encoding="utf-8", newline="").read()
orig_len = len(s)
if not os.path.exists(BAK):
    shutil.copy2(HTML, BAK)

reps = []


def rep(old, new, why):
    reps.append((old, new, why))


# K2: 原生 button 由 pointerdown 改 click（触屏/鼠标/键盘 Enter-Space 都走 click）
rep("document.getElementById('btnAct').addEventListener('pointerdown', function () {",
    "document.getElementById('btnAct').addEventListener('click', function () {", "btnAct")
rep("document.getElementById('btnSwap').addEventListener('pointerdown', function (e) {",
    "document.getElementById('btnSwap').addEventListener('click', function (e) {", "btnSwap")
rep("document.getElementById('btnSong').addEventListener('pointerdown', function (e) {",
    "document.getElementById('btnSong').addEventListener('click', function (e) {", "btnSong")
rep("if (b) b.addEventListener('pointerdown', function (e) { if (e) e.preventDefault(); noteOpen(); });",
    "if (b) b.addEventListener('click', function (e) { if (e) e.preventDefault(); noteOpen(); });", "btnNote")
rep("if (c) c.addEventListener('pointerdown', function (e) { if (e) e.preventDefault(); noteClose(); });",
    "if (c) c.addEventListener('click', function (e) { if (e) e.preventDefault(); noteClose(); });", "noteClose")
rep("document.getElementById('btnDesk').addEventListener('pointerdown', function (e) {",
    "document.getElementById('btnDesk').addEventListener('click', function (e) {", "btnDesk")

# btnTalk 长按说话：补键盘 keydown 开始 / keyup 结束
rep("  talkBtn.addEventListener('pointercancel', function () { endHold(true); });",
    "  talkBtn.addEventListener('pointercancel', function () { endHold(true); });\n"
    "  // 2026-12-30 第47类应用：键盘 Enter/Space 按住说话，松开结束（WCAG 2.1.1）\n"
    "  talkBtn.addEventListener('keydown', function (e) { if (e && (e.key === 'Enter' || e.key === ' ')) { if (!e.repeat) startHold(e); } });\n"
    "  talkBtn.addEventListener('keyup', function (e) { if (e && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); endHold(false); } });",
    "btnTalk-keys")

# pcBtn 非原生 div → 补 role/tabindex + keydown
rep('<div id="pcBtn">电脑</div>', '<div id="pcBtn" role="button" tabindex="0">电脑</div>', "pcBtn-markup")
rep("""  ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (k) {
    pcBtnEl.addEventListener(k, function () { if (tmr) { clearTimeout(tmr); tmr = null; } });
  });""",
    """  ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (k) {
    pcBtnEl.addEventListener(k, function () { if (tmr) { clearTimeout(tmr); tmr = null; } });
  });
  // 2026-12-30 第47类应用：键盘 Enter/Space 也能打开电脑 IP 设置（WCAG 2.1.1）
  pcBtnEl.addEventListener('keydown', function (e) {
    if (e && (e.key === 'Enter' || e.key === ' ')) {
      if (e.preventDefault) e.preventDefault();
      var ipk = window.prompt('电脑端 IP（同一 WiFi）', pcIp);
      if (ipk) { pcIp = ipk.trim(); localStorage.setItem('dao_pc_ip', pcIp); tip('已记下 ' + pcIp); }
    }
  });""", "pcBtn-keydown")

# iconBtn 动态 div 按钮 → 补 role/tabindex/keydown
rep("""      if (label) { b.setAttribute('aria-label', label); b.title = label; }
      return b;
    }""",
    """      if (label) { b.setAttribute('aria-label', label); b.title = label; }
      b.setAttribute('role', 'button'); b.setAttribute('tabindex', '0');
      b.addEventListener('keydown', function (ev) {
        if (ev && (ev.key === 'Enter' || ev.key === ' ')) { if (ev.preventDefault) ev.preventDefault(); b.click(); }
      });
      return b;
    }""", "iconBtn")

# K3: 笔记模板 ✓/× 图标按钮补 aria-label
rep("""'</div><div class="op"><button class="ok" data-op="done" data-id="' + noteEsc(o.id) + '">✓</button>' +""",
    """'</div><div class="op"><button class="ok" aria-label="完成待办" data-op="done" data-id="' + noteEsc(o.id) + '">✓</button>' +""", "note-ok-label")
rep("""'<button class="rm" data-op="del" data-id="' + noteEsc(o.id) + '">×</button></div></div>';""",
    """'<button class="rm" aria-label="删除待办" data-op="del" data-id="' + noteEsc(o.id) + '">×</button></div></div>';""", "note-rm-label")

# K4: 减少动态偏好媒体块（插到 </style> 前）
rep("</style>",
    "  /* 2026-12-30 第47类应用：尊重系统「减少动态效果」（WCAG 2.3.3 / prefers-reduced-motion） */\n"
    "  @media (prefers-reduced-motion: reduce) {\n"
    "    *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; scroll-behavior: auto !important; }\n"
    "  }\n</style>", "reduced-motion")

for old, new, why in reps:
    n = s.count(old)
    if n != 1:
        print("ABORT %s count=%d" % (why, n))
        sys.exit(1)
    s = s.replace(old, new)
    print("OK %s" % why)

io.open(HTML, "w", encoding="utf-8", newline="").write(s)
print("WRITTEN len %d -> %d" % (orig_len, len(s)))

