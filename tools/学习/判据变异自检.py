# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-31 | 第49类：判据变异自检（把 VOICE 改成单音色/同值双键，判据必须 FAIL）
"""第49类判据 M1–M6：用正/负夹具验证 音色数判据.py 不是「永远 PASS」。
借鉴变异测试（mutation testing）：向被测判据喂入故意改坏的输入，能抓出（FAIL）才算有效。
末行：MUTCHK|checks=|pass=|fail=|mutkill=x/y|PASS/FAIL
"""
import os
import re
import subprocess
import sys
import tempfile
import shutil

TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JUDGE = os.path.join(TOOLS, '音乐', '创作判据', '音色数判据.py')
ENV = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')


def run_judge(lib, src):
    p = subprocess.run([sys.executable, '-X', 'utf8', JUDGE, lib, src],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', env=ENV)
    return p.returncode, p.stdout.replace('\r\n', '\n').strip(), p.stderr


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def fixture(tmp, name, voice_code, with_lyric=True, with_canonical=True):
    """构造一个独立曲库/曲源根夹具；name 同时用于歌名和目录名。"""
    base = os.path.join(tmp, name)
    lib, src = os.path.join(base, '曲库'), os.path.join(base, '音乐')
    os.makedirs(lib, exist_ok=True); os.makedirs(src, exist_ok=True)
    if with_lyric:
        write(os.path.join(lib, name + '_词.md'), '# %s\n\n> 一句歌词\n' % name)
    if with_canonical:
        write(os.path.join(src, name, name + '.py'),
              '# -*- coding: utf-8 -*-\n"""《%s》——夹具"""\n%s\n' % (name, voice_code))
    return lib, src


def summary(lines):
    for l in reversed(lines.splitlines()):
        if l.startswith('VOICES|'):
            return dict(re.findall(r'(\w+)=([^|]+)', l))
    return {}


def main():
    tmp = tempfile.mkdtemp(prefix='daojudge_mut_')
    res = []
    try:
        # M1 正对照 + 防重复：词本+同标题规范生成器都双音色，只计 1 首且 PASS
        lib, src = fixture(tmp, '甲歌', "VOICE = {'A': 0, 'B': 4}")
        rc, out, err = run_judge(lib, src)
        s = summary(out); vn = [l for l in out.splitlines() if l.startswith('VN|')]
        ok = (rc == 0 and s.get('n') == '1' and s.get('pass') == '1' and s.get('fail') == '0'
              and vn.count('') == 0 and sum('甲歌' in l for l in vn) == 1)
        res.append(('M1 正对照双音色 PASS 且同标题不重复计数', ok,
                    'rc=%d n=%s pass=%s fail=%s VN=%d' % (rc, s.get('n'), s.get('pass'), s.get('fail'), len(vn))))
        base_lines = out.splitlines()

        # M2 曲库无词本：只靠规范生成器 VOICE 也能覆盖（Q-322 修复点）
        lib2, src2 = fixture(tmp, '乙歌', "VOICE = {'A': 0, 'B': 4}", with_lyric=False)
        rc2, out2, _ = run_judge(lib2, src2)
        s2 = summary(out2)
        ok2 = (rc2 == 0 and s2.get('n') == '1' and s2.get('pass') == '1' and '源码VOICE' in out2)
        res.append(('M2 无词本走规范生成器真值 PASS', ok2,
                    'rc=%d n=%s pass=%s 源码VOICE=%s' % (rc2, s2.get('n'), s2.get('pass'), '源码VOICE' in out2)))

        # M3 变异体①：VOICE 改成只有 1 个音色 → 判据必须 FAIL（kill）
        lib3, src3 = fixture(tmp, '丙歌', "VOICE = {'A': 0}")
        rc3, out3, _ = run_judge(lib3, src3)
        s3 = summary(out3)
        k3 = (rc3 != 0 and s3.get('fail') == '1' and 'FAIL' in out3.splitlines()[-1])
        res.append(('M3 变异体单音色必须被抓 FAIL', k3,
                    'rc=%d n=%s pass=%s fail=%s' % (rc3, s3.get('n'), s3.get('pass'), s3.get('fail'))))

        # M4 变异体②：两个键但同一个音色值，去重后仅 1 种 → 判据必须 FAIL（kill）
        lib4, src4 = fixture(tmp, '丁歌', "VOICE = {'A': 0, 'B': 0}")
        rc4, out4, _ = run_judge(lib4, src4)
        s4 = summary(out4)
        k4 = (rc4 != 0 and s4.get('fail') == '1' and 'FAIL' in out4.splitlines()[-1])
        res.append(('M4 变异体同值双键去重后 1 种必须 FAIL', k4,
                    'rc=%d n=%s pass=%s fail=%s' % (rc4, s4.get('n'), s4.get('pass'), s4.get('fail'))))

        # M5 同输入连跑两次输出逐行一致（确定性）
        rc5, out5, _ = run_judge(lib, src)
        lines_b = out5.splitlines()
        ok5 = (rc5 == rc and len(base_lines) == len(lines_b) and base_lines == lines_b)
        res.append(('M5 同输入两跑输出一致', ok5, 'rows=%d/%d identical=%s' % (len(base_lines), len(lines_b), base_lines == lines_b)))

        # M6 真实成品覆盖：三首发布曲 n=3 pass=3 fail=0
        rc6, out6, err6 = run_judge('F:\\Daodao\\曲库', 'F:\\Daodao\\tools\\音乐')
        s6 = summary(out6)
        ok6 = (rc6 == 0 and s6.get('n') == '3' and s6.get('pass') == '3' and s6.get('fail') == '0')
        res.append(('M6 现有三首成品覆盖 3/3 PASS', ok6,
                    'rc=%d n=%s pass=%s fail=%s unk=%s' % (rc6, s6.get('n'), s6.get('pass'), s6.get('fail'), s6.get('unk'))))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    p = sum(1 for _, ok, _ in res if ok); f = len(res) - p
    for name, ok, detail in res:
        print(('PASS ' if ok else 'FAIL ') + name + ' | ' + detail)
    print('MUTCHK|checks=%d|pass=%d|fail=%d|mutkill=%d/2|%s' % (len(res), p, f, int(res[2][1]) + int(res[3][1]), 'PASS' if f == 0 else 'FAIL'))
    return 0 if f == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
