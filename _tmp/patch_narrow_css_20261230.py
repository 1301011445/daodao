# -*- coding: utf-8 -*-
import io, shutil
p = r'F:\Daodao\src\_apk\assets\dao.html'
s = io.open(p, encoding='utf-8', newline='').read()
anchor = '#bar .minis button .lb { font-size: 14px; letter-spacing: .5px; color: #dbe6ff; white-space: nowrap; }\n'
assert s.count(anchor) == 1, s.count(anchor)
assert '@media (max-width: 430px)' not in s
add = anchor + """  /* 2026-12-30：窄屏（<=430，如 390/412 宽）6 颗按钮等分后字被挤到屏外，窄屏下收间距、缩字，保证 6 颗都在屏内 */
  @media (max-width: 430px) {
    #bar .minis { gap: 6px; }
    #bar .minis button .lb { font-size: 12.5px; letter-spacing: 0; }
  }
"""
s = s.replace(anchor, add)
shutil.copy2(p, p + '.bak_20261230_narrow')
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('patched narrow css')
