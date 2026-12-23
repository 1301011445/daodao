# -*- coding: utf-8 -*-
# 程序版本：v0.8 | 2026-12-23 | 第43类原子写：唯一tmp+fsync+留.bak；register/close 读-改-写全程跨进程锁
"""问题库的统一入口（2026-11-18 建）

所有脚本登记问题都走这里，好处只有一个：**同一个问题反复出现能被认出来**，
而不是每次新开一条 Q-xxx 把账越记越乱。

用法（别的脚本里）：
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import 问题库
    r = 问题库.register('能力「动作」只有 24 分', 来源='低能力自救', 严重度='P2')
    # r = {'id':'Q-010', '新建':True/False, '复发':n, '说明':'...'}
    r2 = 问题库.close('Q-009', '把母带补到 190 秒，重测通过')

规则：
- 标题按“去掉数字、标点、空白”后比对；相似度 ≥0.72 视为同一个问题。
- 已解决的问题又出现 → 不新建，**原条目重新打开并把 `复发次数` +1**（复发要重罚，见 愉悦值检查.py）。
- 还在开的同一个问题又登记 → 不新建，只记 `重复登记次数` +1。
- 命令行：python 问题库.py  → 打印当前存量
"""
import json, os, re, sys, datetime, difflib, shutil, tempfile, time, hashlib, threading

# 2026-11-29：电脑上仍是 F:\Daodao；云主机镜像里没有 F 盘，按脚本位置回落到仓库根，
# 这样同一个入口在两端都能跑（此前云主机一调 register 就报 No such file）
ROOT = r'F:\Daodao' if os.path.isdir(r'F:\Daodao') else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUES = os.path.join(ROOT, '自我状态', '问题库.json')
DESC = '没解决的问题先登记在这里，之后分步解决；解决完把状态改成 solved 并填 解决时间，愉悦值检查会自动加分。'


def _now():
    return datetime.datetime.now().strftime('%Y-%m-%d %H:%M')


def load():
    if not os.path.exists(ISSUES):
        return {'版本': 1, '说明': DESC, '问题': []}
    with open(ISSUES, encoding='utf-8-sig') as f:
        d = json.load(f)
    d.setdefault('问题', [])
    return d


def _lock_path():
    """锁文件放系统临时目录，按 ISSUES 绝对路径哈希命名：同一份库的所有进程抢同一把锁。"""
    h = hashlib.md5(os.path.abspath(ISSUES).lower().encode('utf-8')).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), 'daowen_issues_%s.lock' % h)


class _StateLock:
    """跨进程独占锁（可重入）：msvcrt.locking / fcntl.flock 在锁文件首字节上轮询。
    2026-12-23（第43类）：只锁 save() 末尾的 replace 不够 —— 两个进程各自先 load()
    再各自 save()，后写者仍会把先写者的改动整份盖掉（lost update）。锁必须包住
    「读 → 改 → 写」整段，所以加在 register()/close() 外层。"""
    _local = threading.local()

    def __enter__(self):
        depth = getattr(_StateLock._local, 'depth', 0)
        self._fh = None
        if depth == 0:
            fh = open(_lock_path(), 'a+b')
            deadline = time.time() + 30.0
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
                        raise TimeoutError('问题库写锁等待超时 30s：%s' % _lock_path())
                    time.sleep(0.02)
            self._fh = fh
            _StateLock._local.depth = 1
        else:
            _StateLock._local.depth = depth + 1
        return self

    def __exit__(self, *exc):
        depth = getattr(_StateLock._local, 'depth', 1)
        if depth <= 1:
            _StateLock._local.depth = 0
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
        else:
            _StateLock._local.depth = depth - 1
        return False


def save(d):
    """原子写：唯一临时文件（带 pid）→ flush + fsync 落盘 → 旧版留 .bak → os.replace。
    2026-12-23（第43类）：固定 .tmp 名在多进程下会互抢（WinError 32），且没 fsync
    时断电可能留下半截内容；换成每天 8 进程压测实测丢失 63/64 后按此改。"""
    tmp = '%s.tmp.%d' % (ISSUES, os.getpid())
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    if os.path.exists(ISSUES):
        try:
            shutil.copy2(ISSUES, ISSUES + '.bak')
        except OSError:
            pass
    os.replace(tmp, ISSUES)


def norm(t):
    t = re.sub(r'[\d\W_]+', '', t or '')
    return t[:60]


def _bigrams(s):
    return set(s[i:i + 2] for i in range(len(s) - 1))


DOMAINS = {
    'exe': ['exe', '桌面', '渲染', '窗口', '进程', '自检口'],
    'apk': ['apk', '手机', '安装包', 'versioncode', '安卓', '真机'],
    'page': ['页面', '下载页', '清单页', '网页', '线上', 'dataver'],
    'cron': ['定时', '计划任务', '自启', '开机', '任务'],
    'music': ['母带', '曲库', '歌', '词本', '音乐', '时长', '秒', '乐谱', '音色'],
    'joy': ['愉悦', '台账', '激励', '能力', '分值', '巡检'],
    'memory': ['内存', '豆包', 'cpu', '卡顿', '占用'],
    'style': ['形象', '表情', '姿态', '走路', '帧', '骨骼'],
}

# 模板词：比对前先剔除，避免"只有/不合/已/还是"这类词把两件不同的事拉近
STOP = ['只有', '不合', '还是', '已经', '没有', '不到', '需要', '应该', '无法', '不能',
        '一下', '一次', '问题', '情况', '地方', '时候', '真的', '可能']


def tags(t):
    n = norm(t).lower()
    out = set()
    for k, kws in DOMAINS.items():
        if any(w in n for w in kws):
            out.add(k)
    return out


def core(t):
    n = norm(t).lower()
    for w in STOP:
        n = n.replace(w, '')
    return n


def similar(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return False
    if a == b:
        return True
    # 2026-12-23（第41类）：去数字后只剩「q」「v」这类 1–3 字短串时，禁止做子串包含判定，
    # 否则标题为「Q-179」的旧条目会把任何以「Q-xxx」开头的新问题认成同一个（实测错记 Q-184）。
    if len(a) < 4 or len(b) < 4:
        return False
    if a in b or b in a:
        return True
    if difflib.SequenceMatcher(None, a, b).ratio() >= 0.72:
        return True
    # 中文没有空格分词，用二元组交集兜底：同一件事换种说法也能认出来
    ga, gb = _bigrams(a), _bigrams(b)
    inter = ga & gb
    if len(inter) >= 3 and len(inter) / float(min(len(ga), len(gb)) or 1) >= 0.62:
        return True
    if len(inter) >= 6 and difflib.SequenceMatcher(None, a, b).ratio() >= 0.45:
        return True
    # 领域标签 + 去模板词后的关键词重合：措辞完全改写也能认（例如两个都在讲"母带时长口径"）
    ta, tb = tags(a), tags(b)
    if ta & tb:
        ca, cb = _bigrams(core(a)), _bigrams(core(b))
        if ca and cb and len(ca & cb) / float(min(len(ca), len(cb))) >= 0.4:
            return True
    # 长短差很多但核心是同一件事：短串在长串里滑窗比
    short, long_ = (a, b) if len(a) <= len(b) else (b, a)
    if len(short) < 6:
        return False
    step = max(1, len(short) // 4)
    best = 0.0
    for i in range(0, max(1, len(long_) - len(short) + 1), step):
        best = max(best, difflib.SequenceMatcher(None, short, long_[i:i + len(short)]).ratio())
    return best >= 0.8


def register(title, 来源='', 严重度='P2', 说明='', key=''):
    """登记一个问题；重复的走复发/重复登记，不新建。整段持跨进程锁，防并发丢更新。"""
    with _StateLock():
        return _register(title, 来源=来源, 严重度=严重度, 说明=说明, key=key)


def _register(title, 来源='', 严重度='P2', 说明='', key=''):
    """登记一个问题；重复的走复发/重复登记，不新建。"""
    d = load()
    its = d['问题']
    hit = None
    # 结构化键优先：同一个检查点用同一个 key，措辞怎么改都不会认错（比模糊匹配可靠）
    if key:
        for i in its:
            if i.get('键') == key:
                hit = i
                break
    for i in its:
        if i.get('状态') == 'solved':
            # 已解决的只看标题像不像，像就是复发
            if similar(i.get('标题', ''), title):
                hit = i
                break
    if hit is None:
        for i in its:
            if i.get('状态') in ('open', 'wait') and similar(i.get('标题', ''), title):
                hit = i
                break

    if hit is None:
        nums = [int(re.findall(r'\d+', i.get('id', ''))[0]) for i in its if re.findall(r'\d+', i.get('id', ''))]
        nid = 'Q-%03d' % ((max(nums) if nums else 0) + 1)
        its.append({
            'id': nid, '标题': title, '来源': 来源, '严重度': 严重度, '状态': 'open',
            '发现时间': _now(), '解决时间': '', '解决说明': 说明, 'scored': False,
            '复发次数': 0, '重复登记次数': 0, '键': key
        })
        save(d)
        return {'id': nid, '新建': True, '复发': 0, '说明': '新登记'}

    if hit.get('状态') == 'solved':
        hit['状态'] = 'open'
        hit['复发次数'] = int(hit.get('复发次数', 0)) + 1
        hit['复发时间'] = _now()
        hit['解决时间'] = ''
        hit['scored'] = False          # 重新打开后，再解决时重新计分
        hit['解决说明'] = ''
        save(d)
        return {'id': hit.get('id'), '新建': False, '复发': hit['复发次数'],
                '说明': '同一个问题又出现了，已重新打开（第 %d 次复发）' % hit['复发次数']}

    hit['重复登记次数'] = int(hit.get('重复登记次数', 0)) + 1
    save(d)
    return {'id': hit.get('id'), '新建': False, '复发': int(hit.get('复发次数', 0)),
            '说明': '已在册，重复登记 %d 次' % hit['重复登记次数']}


def close(pid, note='', 复现='', force=False):
    """关一个问题：整段持跨进程锁（读→改→写），防并发丢更新。"""
    with _StateLock():
        return _close(pid, note=note, 复现=复现, force=force)


def _close(pid, note='', 复现='', force=False):
    # 2026-12-16：复现空着不许关（纠错体检实测 137 条已解决里只有 19 条带复现，14% ≪ 80%）。
    if not force and len((复现 or '').strip()) < 8:
        print('[拒绝关闭] %s 缺复现用例（≥8 字或一条可跑命令）；确无法复现请 force=True' % pid)
        return False
    """关一个问题。复现=怎么复现出来的（命令/步骤/输入），
    空着也允许关，但 纠错体检.py 会把它算成「没有复现用例」——2026-11-21 起要求填。"""
    d = load()
    for i in d['问题']:
        if i.get('id') == pid:
            i['状态'] = 'solved'
            i['解决时间'] = _now()
            i['解决说明'] = note
            i['复现'] = 复现
            save(d)
            return True
    return False


def _dt(s):
    s = (s or '').strip()
    if not s:
        return None
    for f in ('%Y-%m-%d %H:%M', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            return datetime.datetime.strptime(s, f)
        except ValueError:
            continue
    return None


def solve_days(i):
    """一条已解决问题的解决时长（天）；复发过的从「复发时间」起算，避免把陈年旧账算进来。"""
    t = _dt(i.get('解决时间'))
    if not t:
        return None
    start = _dt(i.get('复发时间')) or _dt(i.get('发现时间'))
    if not start:
        return None
    d = (t - start).total_seconds() / 86400.0
    return round(d, 2) if d >= 0 else None


def avg_days(days=30):
    """平均解决天数。days=0 表示全量；返回 (平均值或 None, 样本数)。"""
    d = load()
    now = datetime.datetime.now()
    xs = []
    for i in d['问题']:
        if i.get('状态') != 'solved':
            continue
        v = solve_days(i)
        if v is None:
            continue
        if days:
            t = _dt(i.get('解决时间'))
            if not t or (now - t).days > days:
                continue
        xs.append(v)
    if not xs:
        return None, 0
    return round(sum(xs) / len(xs), 2), len(xs)


def summary():
    d = load()
    its = d['问题']
    op = [i for i in its if i.get('状态') == 'open']
    wt = [i for i in its if i.get('状态') == 'wait']
    sv = [i for i in its if i.get('状态') == 'solved']
    rep = [i for i in its if int(i.get('复发次数', 0)) > 0]
    a30, n30 = avg_days(30)
    aall, nall = avg_days(0)
    return {'open': len(op), 'wait': len(wt), 'solved': len(sv), '复发': len(rep),
            '平均天数': aall, '样本': nall, '近30天平均': a30, '近30天样本': n30,
            '复发明细': [(i.get('id'), i.get('复发次数'), i.get('标题', '')[:30], i.get('状态')) for i in rep]}


if __name__ == '__main__':
    s = summary()
    print('问题库：未解决 %d / 待用户 %d / 已解决 %d / 有复发记录 %d'
          % (s['open'], s['wait'], s['solved'], s['复发']))
    print('解决时长：全量平均 %s 天（样本 %d）｜近30天平均 %s 天（样本 %d）'
          % (s['平均天数'], s['样本'], s['近30天平均'], s['近30天样本']))
    for pid, n, t, st in s['复发明细']:
        print('  复发 %s ×%d（%s）%s' % (pid, n, '已解决' if st == 'solved' else '未解决', t))
    sys.exit(0)
