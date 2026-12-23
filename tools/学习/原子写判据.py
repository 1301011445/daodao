# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-23 | 第43类 原子写与并发丢失更新 判据（静态 6 条 + 实测 6 条；v1.1 增 A9-A12 推广校验）
"""原子写判据（第43类：原子写与并发丢失更新）

学的是：磁盘直写不是原子的（断电会写一半），tmp+fsync+os.replace 才不怕半截文件；
但 os.replace 只保证「读者看到完整旧版或完整新版」，不保证「读-改-写」整段事务原子，
两个进程各读旧版再各自替换 → 后写者把先写者悄悄盖掉（lost update），必须整段持锁。

判据（A1–A12，全部能用脚本复跑）：
  A1 save() 原子替换：os.replace 存在，且在其之前有 os.fsync（顺序要对）
  A2 临时文件名唯一：含 getpid / uuid / tempfile 之一（固定 .tmp 并发会互抢）
  A3 写前留上一版：replace 之前把旧文件 copy 成 .bak
  A4 读-改-写事务持锁：模块有跨进程锁（msvcrt.locking / flock），register 与 close 整段 with 包裹
  A5 反例对照·直写断电：写到一半中断 ×10 → 目标 JSON 损坏 10/10（证明窗口真实存在）
  A6 原子写·断电安全：replace 前中断 ×10 → 旧版完整 10/10；正常完成 ×10 → 新版完整 10/10
  A7 反例对照·无锁并发：8 进程×25 次读改写（tmp+replace 无锁）→ 丢更新 >0（证明 replace≠事务）
  A8 问题库.py 真并发：8 进程×8 次 register() → 临时副本里 64 条新建全在，丢 0 条
  A9 归档.py 走共享原子写 tools\\原子写.py：write_json + write_text，无裸 json.dump
  A10 程序版本检查.py：save() 走 write_json、bump 写源码走 write_text
  A11 原子写.py 实测：write_json 两连写 → 新版生效 + .bak 是上一版 + 无 .tmp 残留
  A12 原子写.state_lock 真并发：8 进程×25 次「锁内读改写」→ 200/200 丢 0

用法：python -X utf8 F:\\Daodao\\tools\\学习\\原子写判据.py
输出：ATOMICWRITE|checks=12|pass=N|fail=M|PASS/FAIL|...
"""
import json, os, re, sys, time, shutil, tempfile, subprocess, importlib.util

ROOT = r'F:\Daodao' if os.path.isdir(r'F:\Daodao') else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, 'tools')
LIB = os.environ.get('DAO_ISSUE_LIB') or os.path.join(TOOLS, '问题库.py')
ATOMIC_LIB = os.path.join(TOOLS, '原子写.py')
ARCHIVE_LIB = os.path.join(TOOLS, '音乐', '学习归档', '归档.py')
VERCHK_LIB = os.path.join(TOOLS, '程序版本检查.py')
PY = sys.executable
N_PROC = 8
N_LOOP = 25
N_REG = 8

_results = []


def add(code, name, ok, detail=''):
    _results.append((code, name, bool(ok), detail))
    print('%s | %s | %s | %s' % (code, 'PASS' if ok else 'FAIL', name, detail))


def func_src(src, name):
    m = re.search(r'^def %s\(.*?(?=^def |^if __name__|\Z)' % re.escape(name), src, re.S | re.M)
    return m.group(0) if m else ''


def strip_noise(s):
    """去掉三引号 docstring 与 # 注释再判：文档里写着的 'os.fsync/os.replace' 不算数。"""
    s = re.sub(r'""".*?"""', '""', s, flags=re.S)
    s = re.sub(r"'''.*?'''", "''", s, flags=re.S)
    s = re.sub(r'#[^\n]*', '', s)
    return s


# ---------------- 静态检查（针对 tools\问题库.py） ----------------

def static_checks():
    try:
        src = open(LIB, encoding='utf-8').read()
    except OSError as e:
        src = ''
        print('读不到 %s：%s' % (LIB, e))
    save_src = func_src(src, 'save')
    reg_src = func_src(src, 'register')
    cls_src = func_src(src, 'close')
    save_code = strip_noise(save_src)

    # A1 os.fsync 在 os.replace 之前
    i_fs = save_code.find('os.fsync')
    i_rp = save_code.find('os.replace')
    add('A1', 'save() 原子替换：os.fsync 在 os.replace 之前',
        i_fs >= 0 and i_rp >= 0 and i_fs < i_rp,
        'fsync@%d replace@%d' % (i_fs, i_rp))

    # A2 临时文件名唯一
    ok2 = any(k in save_code for k in ('getpid', 'uuid', 'tempfile', 'NamedTemporaryFile'))
    add('A2', '临时文件名唯一（含 getpid/uuid/tempfile）', ok2,
        'tmp 行：' + next((ln.strip() for ln in save_code.splitlines() if 'tmp' in ln and '=' in ln), '无')[:70])

    # A3 写前留 .bak
    ok3 = ('shutil.copy' in save_code or 'copy2' in save_code) and '.bak' in save_code
    add('A3', 'replace 前把上一版留成 .bak', ok3, '')

    # A4 事务锁：模块有锁原语，register/close 整段 with 包裹
    code = strip_noise(src)
    has_lock = any(k in code for k in ('msvcrt.locking', 'fcntl.flock', 'LK_NBLCK'))
    wrap_reg = bool(re.search(r'with\s+_\w*[Ll]ock\w*\(', strip_noise(reg_src)))
    wrap_cls = bool(re.search(r'with\s+_\w*[Ll]ock\w*\(', strip_noise(cls_src)))
    add('A4', '读-改-写事务持锁（跨进程锁 + register/close 整段 with）',
        has_lock and wrap_reg and wrap_cls,
        '锁原语=%s register=%s close=%s' % (has_lock, wrap_reg, wrap_cls))

    # A9 归档.py 改走共享原子写（v1.1 推广）
    try:
        arc = strip_noise(open(ARCHIVE_LIB, encoding='utf-8').read())
    except OSError as e:
        arc = ''
        print('读不到 %s：%s' % (ARCHIVE_LIB, e))
    ok9 = ('import 原子写' in arc and '原子写.write_json(' in arc and '原子写.write_text(' in arc
           and 'json.dump(' not in arc)
    add('A9', '归档.py 走共享原子写（write_json+write_text，无裸 json.dump）', ok9,
        'import=%s wj=%s wt=%s 裸dump=%s' % ('import 原子写' in arc, '原子写.write_json(' in arc,
                                           '原子写.write_text(' in arc, 'json.dump(' in arc))

    # A10 程序版本检查.py：save() 走 write_json，bump() 写源码走 write_text
    try:
        vc_raw = open(VERCHK_LIB, encoding='utf-8').read()
    except OSError as e:
        vc_raw = ''
        print('读不到 %s：%s' % (VERCHK_LIB, e))
    vc_save = strip_noise(func_src(vc_raw, 'save'))
    vc_bump = strip_noise(func_src(vc_raw, 'bump'))
    ok10 = ('原子写.write_json(' in vc_save and '原子写.write_text(' in vc_bump
            and 'import 原子写' in strip_noise(vc_raw))
    add('A10', '程序版本检查.py：save()→write_json、bump() 写源码→write_text', ok10,
        'save_wj=%s bump_wt=%s' % ('原子写.write_json(' in vc_save, '原子写.write_text(' in vc_bump))


# ---------------- 实测：崩溃模拟 ----------------

def crash_tests(tmpdir):
    # A5 反例：直写一半断电
    bad = 0
    for t in range(10):
        p = os.path.join(tmpdir, 'direct_%d.json' % t)
        payload = json.dumps({'items': list(range(40)), 't': t}, ensure_ascii=False)
        with open(p, 'w', encoding='utf-8') as f:
            f.write(payload[:len(payload) // 2])   # 只落了一半字节
            f.flush()
        try:
            json.load(open(p, encoding='utf-8'))
        except Exception:
            bad += 1
    add('A5', '反例对照·直写到一半中断 → JSON 损坏', bad == 10, 'corrupt=%d/10' % bad)

    # A6 原子写：replace 前中断 / 正常完成
    p = os.path.join(tmpdir, 'atomic.json')
    json.dump({'v': 0}, open(p, 'w', encoding='utf-8'))
    ok_old = ok_new = 0
    for t in range(1, 11):
        tmp = p + '.tmp.%d' % os.getpid()
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump({'v': t, 'pad': 'x' * 200}, f)
            f.flush()
            os.fsync(f.fileno())
        # 模拟 replace 前断电：tmp 留在盘上，目标还没换
        try:
            d = json.load(open(p, encoding='utf-8'))
            if d.get('v') == t - 1:
                ok_old += 1
        except Exception:
            pass
        os.replace(tmp, p)                          # 正常完成替换
        try:
            d = json.load(open(p, encoding='utf-8'))
            if d.get('v') == t:
                ok_new += 1
        except Exception:
            pass
    add('A6', '原子写·replace 前中断旧版完整 / 完成后新版完整',
        ok_old == 10 and ok_new == 10, 'old_intact=%d/10 new_intact=%d/10' % (ok_old, ok_new))


# ---------------- 实测：并发丢失更新 ----------------

WORKER_RMW = r'''
import json, os, sys, time
p, idx, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for i in range(m):
    try:
        d = json.load(open(p, encoding='utf-8'))
    except Exception:
        d = {"n": 0}
    d["n"] = int(d.get("n", 0)) + 1
    tmp = "%s.tmp.%d" % (p, os.getpid())
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f)
    try:
        os.replace(tmp, p)
    except OSError:
        pass            # Windows 上目标正被别人读写时 replace 会 WinError 5/32；无锁反例里如实吞掉
'''

WORKER_RMW_LOCK = r'''
import json, os, sys, time
if os.name == "nt":
    import msvcrt
    def lock(fh):
        while True:
            try:
                fh.seek(0); msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1); return
            except OSError:
                time.sleep(0.003)
    def unlock(fh):
        fh.seek(0); msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
else:
    import fcntl
    def lock(fh):
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX)
    def unlock(fh):
        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
p, idx, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
lf = open(p + ".lock", "a+b")
for i in range(m):
    lock(lf)
    try:
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            d = {"n": 0}
        d["n"] = int(d.get("n", 0)) + 1
        tmp = "%s.tmp.%d" % (p, os.getpid())
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(tmp, p)
    finally:
        unlock(lf)
lf.close()
'''

WORKER_REG = r'''
import importlib.util, sys
lib, p, idx, pool, m = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
spec = importlib.util.spec_from_file_location("gj_lib", lib)
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
mod.ISSUES = p
for i in range(m):
    title = pool[4 * i:4 * i + 4]
    try:
        mod.register("%s%d" % (title, i), 来源="第43类判据", 严重度="P3",
                     key="awtest%s-%d" % (idx, i))
    except Exception as e:      # 无锁旧版在 Windows 上会 WinError 32；如实吞掉继续，看最后落盘几条
        sys.stderr.write("reg err: %s\n" % e)
'''

WORKER_ATOMIC_RMW = r'''
import importlib.util, json, sys
tools, p, idx, m = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
spec = importlib.util.spec_from_file_location("aw", tools + "\\原子写.py")
aw = importlib.util.module_from_spec(spec); spec.loader.exec_module(aw)
for i in range(m):
    with aw.state_lock(p):
        try:
            d = json.load(open(p, encoding="utf-8"))
        except Exception:
            d = {"n": 0}
        d["n"] = int(d.get("n", 0)) + 1
        aw.write_json(p, d, indent=1)
'''

# 64 个互不相同的 4 字标题（《千字文》每 4 字切一段）：norm 去数字后仍两两不同，
# 不会因为「标题去数字后一样」被 similar() 当成同一个问题合并掉。
_QZW = ("天地玄黄宇宙洪荒日月盈昃辰宿列张寒来暑往秋收冬藏闰余成岁律吕调阳云腾致雨露结为霜"
        "金生丽水玉出昆冈剑号巨阙珠称夜光果珍李柰菜重芥姜海咸河淡鳞潜羽翔龙师火帝鸟官人皇"
        "始制文字乃服衣裳推位让国有虞陶唐吊民伐罪周发殷汤坐朝问道垂拱平章爱育黎首臣伏戎羌")
_SLICES = [_QZW[4 * k:4 * k + 4] for k in range(len(_QZW) // 4)]


def _run_parallel(worker_path, args_list):
    procs = [subprocess.Popen([PY, '-X', 'utf8', worker_path] + a) for a in args_list]
    for pr in procs:
        pr.wait(timeout=180)
    return [pr.returncode for pr in procs]


def concurrency_tests(tmpdir):
    w1 = os.path.join(tmpdir, 'w_rmw.py')
    open(w1, 'w', encoding='utf-8').write(WORKER_RMW)
    w2 = os.path.join(tmpdir, 'w_rmw_lock.py')
    open(w2, 'w', encoding='utf-8').write(WORKER_RMW_LOCK)
    w3 = os.path.join(tmpdir, 'w_reg.py')
    open(w3, 'w', encoding='utf-8').write(WORKER_REG)

    # A7 反例：无锁 8 进程×25 次
    p = os.path.join(tmpdir, 'counter.json')
    json.dump({'n': 0}, open(p, 'w', encoding='utf-8'))
    _run_parallel(w1, [[p, str(k), str(N_LOOP)] for k in range(N_PROC)])
    got = json.load(open(p, encoding='utf-8'))['n']
    expect = N_PROC * N_LOOP
    add('A7', '反例对照·无锁 tmp+replace 并发读改写 → 丢更新',
        got < expect, 'expect=%d got=%d lost=%d' % (expect, got, expect - got))

    # 加锁版对照（同一量，验证锁能救回来）
    p2 = os.path.join(tmpdir, 'counter_lock.json')
    json.dump({'n': 0}, open(p2, 'w', encoding='utf-8'))
    _run_parallel(w2, [[p2, str(k), str(N_LOOP)] for k in range(N_PROC)])
    got2 = json.load(open(p2, encoding='utf-8'))['n']
    print('  [对照] 加文件锁后 same-load：expect=%d got=%d lost=%d' % (expect, got2, expect - got2))

    # A8 真 问题库.py：复制现有库到临时副本，8 进程×8 次 register()
    p3 = os.path.join(tmpdir, 'issues_copy.json')
    shutil.copy2(os.path.join(ROOT, '自我状态', '问题库.json'), p3)
    args = []
    for w in range(N_PROC):
        pool = ''.join(_SLICES[w * N_REG:(w + 1) * N_REG])
        args.append([LIB, p3, str(w), pool, str(N_REG)])
    _run_parallel(w3, args)
    try:
        d = json.load(open(p3, encoding='utf-8'))
        n = len([i for i in d.get('问题', []) if str(i.get('键', '')).startswith('awtest')])
    except Exception as e:
        n = -1
        print('  临时副本解析失败：%s' % e)
    expect3 = N_PROC * N_REG
    add('A8', '问题库.py 真并发：8 进程×8 次 register() 全部落盘',
        n == expect3, 'expect=%d got=%d lost=%s' % (expect3, n, (expect3 - n) if n >= 0 else '?'))


def helper_tests(tmpdir):
    """A11/A12：共享模块 tools\\原子写.py 的实测（不是看源码，是真写/真并发）。"""
    spec = importlib.util.spec_from_file_location('aw_lib', ATOMIC_LIB)
    aw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(aw)

    # A11 write_json 两连写：新版生效 + .bak 是上一版 + 没有 .tmp 残留
    d1 = os.path.join(tmpdir, 'helper')
    os.makedirs(d1, exist_ok=True)
    p = os.path.join(d1, 'h.json')
    aw.write_json(p, {'v': 1})
    aw.write_json(p, {'v': 2})
    try:
        cur = json.load(open(p, encoding='utf-8')).get('v')
        bak = json.load(open(p + '.bak', encoding='utf-8')).get('v')
    except Exception as e:
        cur, bak = None, None
        print('  读回失败：%s' % e)
    left = [f for f in os.listdir(d1) if '.tmp.' in f]
    add('A11', '原子写.write_json：新版生效 + .bak 留上一版 + 无 .tmp 残留',
        cur == 2 and bak == 1 and not left, 'cur=%s bak=%s tmp_left=%d' % (cur, bak, len(left)))

    # A12 state_lock 真并发：8 进程×25 次「锁内 load→+1→write_json」→ 200/200
    w = os.path.join(tmpdir, 'w_aw.py')
    open(w, 'w', encoding='utf-8').write(WORKER_ATOMIC_RMW)
    p2 = os.path.join(tmpdir, 'counter_aw.json')
    aw.write_json(p2, {'n': 0}, backup=False)
    _run_parallel(w, [[TOOLS, p2, str(k), str(N_LOOP)] for k in range(N_PROC)])
    try:
        got = json.load(open(p2, encoding='utf-8'))['n']
    except Exception as e:
        got = -1
        print('  读回失败：%s' % e)
    expect = N_PROC * N_LOOP
    add('A12', '原子写.state_lock 真并发：8 进程×25 次读改写 丢 0',
        got == expect, 'expect=%d got=%d lost=%s' % (expect, got, (expect - got) if got >= 0 else '?'))


def main():
    print('== 第43类 原子写与并发丢失更新 判据 ==')
    print('库文件：%s' % LIB)
    static_checks()
    tmpdir = tempfile.mkdtemp(prefix='daowrite_')
    try:
        crash_tests(tmpdir)
        concurrency_tests(tmpdir)
        helper_tests(tmpdir)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    p = sum(1 for _, _, ok, _ in _results if ok)
    f = len(_results) - p
    print('ATOMICWRITE|checks=%d|pass=%d|fail=%d|%s' % (len(_results), p, f, 'PASS' if f == 0 else 'FAIL'))
    return 0 if f == 0 else 1


if __name__ == '__main__':
    sys.exit(main())