# -*- coding: utf-8 -*-
import io, re, base64, os
from PIL import Image
import numpy as np
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()

def array_span(s, start):
    j = s.find('[', start)
    depth = 0; k = j; instr = False; q = ''
    while k < len(s):
        c = s[k]
        if instr:
            if c == q: instr = False
            k += 1; continue
        if c in '"\'': instr = True; q = c
        elif c == '[': depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0: return j, k + 1
        k += 1

# EXPRS structure: show head 400 chars after decl
i = t.find('var EXPRS')
print(repr(t[i:i+300]))
# how EXPRS used
for m in re.finditer(r'EXPRS', t):
    print('USE:', t[max(0, m.start()-80):m.start()+100].replace('\n', ' '))
    break
for m in re.finditer(r'EXPRS\[', t):
    print('IDXUSE:', t[max(0, m.start()-100):m.start()+120].replace('\n', ' '))
