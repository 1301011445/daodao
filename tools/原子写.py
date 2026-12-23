# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-23 | 第43类原子写推广：write_text/write_json（唯一tmp+fsync+.bak+os.replace）+ state_lock
r"""原子写公共模块（第43类：原子写与并发丢失更新，判据 tools\学习\原子写判据.py）

为什么要有它：直接 open(path, 'w') 写 JSON / 文本，断电或写一半崩掉就留下半截文件；
多个进程同时「读-改-写」还会互相盖掉（lost update）。规范做法（照 问题库.py v0.8 抽出）：
  1. 写到唯一临时文件：<目标>.tmp.<pid>.<线程号>
  2. flush + os.fsync 落盘（Windows 上是 _commit）
  3. 旧版复制一份 <目标>.bak（可选）
  4. os.replace 原子替换（Windows MoveFileExW / POSIX rename）

用法：
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))   # 指向 tools
    import 原子写
    原子写.write_text('a.md', 'hello\n')
    原子写.write_json('a.json', {'k': 1}, indent=1)
    with 原子写.state_lock(路径):          # 读-改-写整段持锁（跨进程可重入）
        d = load(); d['n'] += 1; save(d)

注意：write_json/write_text 只保证「替换原子」（读者不会看到半截）；
「读-改-写」整段事务请配套用 state_lock()，单靠 replace 挡不住 lost update。
"""
import hashlib, json, os, shutil, tempfile, threading, time

_local = threading.local()


def _tmp_path(path):
    """临时文件名唯一：带 pid + 线程号，多进程/多线程同时写不会互抢同一个 .tmp。"""
    return '%s.tmp.%d.%d' % (path, os.getpid(), threading.get_ident())


def write_text(path, text, encoding='utf-8', backup=True, newline=None):
    """原子写文本：唯一 tmp → flush+fsync → 旧版留 .bak → os.replace。"""
    path = os.path.abspath(path)
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
    tmp = _tmp_path(path)
    try:
        with open(tmp, 'w', encoding=encoding, newline=newline) as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        if backup and os.path.exists(path):
            try:
                shutil.copy2(path, path + '.bak')
            except OSError:
                pass
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def write_json(path, obj, indent=1, ensure_ascii=False, backup=True):
    """原子写 JSON（UTF-8 无 BOM）。"""
    write_text(path, json.dumps(obj, ensure_ascii=ensure_ascii, indent=indent), backup=backup)


def _lock_path(path):
    """锁文件放系统临时目录，按目标路径哈希命名：同一份文件的所有进程抢同一把锁。"""
    h = hashlib.md5(os.path.abspath(path).lower().encode('utf-8')).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), 'dao_lock_%s.lock' % h)


class state_lock:
    """跨进程独占锁（同线程可重入）：msvcrt.locking / fcntl.flock 在锁文件首字节上轮询。
    用法：with 原子写.state_lock(目标文件路径 [, timeout=30.0]): 读 → 改 → 写
    第二次对同一路径加锁时直接放行（重入），最外层退出时才解锁。"""
    _held = threading.local()

    def __init__(self, path, timeout=30.0):
        self._key = os.path.abspath(path).lower()
        self._timeout = timeout
        self._fh = None

    def __enter__(self):
        held = getattr(state_lock._held, 'd', None)
        if held is None:
            held = {}
            state_lock._held.d = held
        if self._key in held:
            held[self._key] += 1
            return self
        fh = open(_lock_path(self._key), 'a+b')
        deadline = time.time() + self._timeout
        while True:
            try:
                if os.name == 'nt':
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except OSError:
                if time.time() > deadline:
                    fh.close()
                    raise TimeoutError('原子写锁等待超时 %.0fs：%s' % (self._timeout, self._key))
                time.sleep(0.02)
        self._fh = fh
        held[self._key] = 1
        return self

    def __exit__(self, *exc):
        held = getattr(state_lock._held, 'd', {})
        n = held.get(self._key, 1)
        if n > 1:
            held[self._key] = n - 1
            return False
        held.pop(self._key, None)
        fh = self._fh
        if fh is not None:
            try:
                if os.name == 'nt':
                    import msvcrt
                    fh.seek(0)
                    msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            finally:
                fh.close()
        return False