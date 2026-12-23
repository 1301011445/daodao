# 程序版本：v0.1 | 2026-12-23 | 初始版：Q-004 err=87 失败日志四要素判据（err/size/绝对路径/真实rect/解码返回码）
# -*- coding: utf-8 -*-
"""Q-004（UpdateLayeredWindow err=87 形象看不见）失败日志最小信息量判据。

学到的东西（第41类）：分层窗口失败那一行如果缺字段，只能靠人盯屏幕猜。
必查四要素：Win32 错误码 err、实际 rect(x,y,w,h)、资源绝对路径、解码返回码。
用法：python -X utf8 判据.py [--file pet.cs]
末行：ERR87LOG|checks=7|pass=N|fail=M|PASS|err=..|res=..|rect=..|dec=..|guard=..|selftest=..
"""
import os, re, sys

ROOT = r'F:\Daodao' if os.path.isdir(r'F:\Daodao') else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET = os.path.join(ROOT, 'src', '桌面分身', 'pet.cs')


def judge(block):
    """对失败分支代码块判四要素。返回 dict(field->bool)。"""
    b = block or ''
    has_err = bool(re.search(r'GetLastWin32Error', b)) and ('err=' in b or 'errU' in b)
    has_res = ('res=' in b) and ('AppDir()' in b or 'Path.Combine' in b)
    has_rect = ('rect=' in b) and ('Location.X' in b or '.X' in b) and ('w' in b and 'h' in b)
    has_dec = bool(re.search(r'dec(ode)?\s*[=:]|decodeErr|解码返回|decErr', b))
    return {'err': has_err, 'res': has_res, 'rect': has_rect, 'dec': has_dec}


def extract_block(text):
    """截取 UpdateLayeredWindow 调用之后失败分支（约 40 行）。"""
    lines = text.splitlines()
    idx = -1
    for i, ln in enumerate(lines):
        if 'extern' in ln:
            continue
        if re.search(r'=\s*UpdateLayeredWindow\s*\(', ln):
            idx = i
            break
    if idx < 0:
        # 退化：定位最后一次 UpdateLayeredWindow( 调用行
        for i, ln in enumerate(lines):
            if 'UpdateLayeredWindow(Handle' in ln:
                idx = i
    if idx < 0:
        return ''
    return '\n'.join(lines[idx:idx + 45])


def check(path):
    fields = {}
    if not os.path.exists(path):
        return {'exists': False, 'fields': {'err': False, 'res': False, 'rect': False, 'dec': False},
                'guard': False, 'selftest': False, 'path': path}
    text = open(path, encoding='utf-8', errors='replace').read()
    block = extract_block(text)
    f = judge(block)
    guard = ('alphaFailStreak' in block or 'alphaFailStreak' in text) and ('DegradeToColorKey' in block or 'alphaDegraded' in block)
    logfile = 'alpha_ulw.log' in block
    # 平凡解排除：空块 / 缺 res 的假块都必须判 FAIL（四要素不能全真）
    stub_empty = judge('')
    stub_fake = judge('int errU = Marshal.GetLastWin32Error(); " FAIL err=" + errU + " size=" + w + "x" + h + " rect=" + Location.X + "," + Location.Y + "," + w + "," + h')  # 没路径没解码
    selftest = (not any(stub_empty.values())) and (not stub_fake['res']) and (not stub_fake['dec']) and (stub_fake['err'] and stub_fake['rect'])
    checks = {
        'C1 失败分支有日志落盘(alpha_ulw.log)': logfile,
        'C2 含 Win32 错误码 err': f['err'],
        'C3 含资源绝对路径 res=AppDir()': f['res'],
        'C4 含实际 rect(x,y,w,h)': f['rect'],
        'C5 含解码返回码 dec=': f['dec'],
        'C6 非静默：连败计数+降级兜底': guard,
        'C7 平凡解排除(selftest)': selftest,
    }
    return {'exists': True, 'fields': f, 'checks': checks, 'guard': guard, 'selftest': selftest, 'path': path}


def main():
    path = TARGET
    if '--file' in sys.argv:
        path = sys.argv[sys.argv.index('--file') + 1]
    r = check(path)
    if not r['exists']:
        print('ERR87LOG|checks=7|pass=0|fail=7|FAIL|missing=%s' % path)
        return 1
    ck = r['checks']
    p = sum(1 for v in ck.values() if v)
    fl = len(ck) - p
    for k, v in ck.items():
        print(('  PASS ' if v else '  FAIL ') + k)
    f = r['fields']
    verdict = 'PASS' if fl == 0 else 'FAIL'
    print('ERR87LOG|checks=%d|pass=%d|fail=%d|%s|err=%d|res=%d|rect=%d|dec=%d|guard=%d|selftest=%d' % (
        len(ck), p, fl, verdict, f['err'], f['res'], f['rect'], f['dec'], r['guard'], r['selftest']))
    return 0 if fl == 0 else 1


if __name__ == '__main__':
    sys.exit(main())