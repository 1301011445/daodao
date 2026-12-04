# -*- coding: utf-8 -*-
import importlib.util, sys
sys.path.insert(0, r'F:\Daodao\tools\音乐\创作判据')
import importlib
sw = importlib.import_module('作词作曲判据')
for name, path in sw.SONGS:
    m = sw.load(path)
    BASE = getattr(m, 'BASE', {})
    tonic = sw.key_pc(m)
    print('==', name, 'tonic', tonic)
    for attr, tag in sw.LISTS:
        lines = getattr(m, attr, None) or []
        if not lines:
            continue
        base = BASE.get(tag if tag in BASE else ('C' if tag != 'V2' else 'V'), 62)
        for li, (text, contour) in enumerate(lines):
            j = sw.judge_line(text, contour, base, tonic)
            if li == len(lines) - 1:
                print('   段末 %s idx%d %s last=%.1f rel=%d ok=%s' %
                      (tag, li, text, j['notes'][-1], j['last_rel'], j['last_ok']))
