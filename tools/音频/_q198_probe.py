# -*- coding: utf-8 -*-
"""Q-198 复核 v2：段间块的淡入淡出区、内段跳变明细 + 两个脚本 LUFS 口径对比。"""
import importlib.util, os, sys
import numpy as np


def load(name, filename):
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HERE = os.path.dirname(os.path.abspath(__file__))
st = load('stoneladder', '段间电平阶梯.py')
loud = load('loud', '响度体检.py')
fix = load('fixer', '母带校正.py')

files = ['少年模样_母带.wav', '归途的月光_母带.wav', '把好日子扛在肩上_母带.wav']
for f in files:
    p = os.path.join(r'F:\Daodao\音频母带', f)
    r = st.judge(p)
    print(f)
    print('  内段跳变', r['inner_jumps'], '| 最大', r['max_inner_jump'], '| >4LU 个数', r['jumps_over4'])
    print('  淡入区 %s 秒前 / 淡出区 %s 秒后 | integ %.2f | FAIL %s'
          % (r['fade_in_s'], r['fade_out_s'], r['integrated'], r['FAIL']))
    try:
        m = fix.measure(p, loud)
        print('  母带校正 measure -> lufs %.2f dBTP %.2f peak %.2f' % (m['lufs'], m['tpdb'], m['spdb']))
    except Exception as e:
        print('  measure 失败', e)
