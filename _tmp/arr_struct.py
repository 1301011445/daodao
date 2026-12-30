# -*- coding: utf-8 -*-
import io, re
t = io.open(r'F:\Daodao\src\_apk\assets\dao.html', encoding='utf-8', errors='replace').read()

def array_span(name):
    i = t.find('var ' + name)
    j = t.find('[', i)
    depth = 0
    k = j
    while k < len(t):
        c = t[k]
        if c == '[':
            depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0:
                break
        k += 1
    return j, k + 1

for nm in ['FACES', 'EXPRS', 'POSES', 'POSES_7', 'POSES_11', 'WALKS_8']:
    a, b = array_span(nm)
    seg = t[a:b]
    n = seg.count('data:image')
    print(nm, 'len', b - a, 'imgs', n, 'head', repr(seg[:90]))

for nm in ['WPN_AY']:
    i = t.find('var ' + nm)
    print(nm, '->', repr(t[i:i + 300]))
