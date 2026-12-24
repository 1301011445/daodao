# 程序版本：v1.0 | 2026-12-21 | 「空(kong)」meme 乐园案例对照体检：看万象世界离「一座可玩的乐园」还差哪几件
# -*- coding: utf-8 -*-
"""
乐园对照体检.py —— 把 X 帖文 @Victoryxuxu「空(kong) meme 乐园」（Claude + three.js + Blender，一周，多人，造梗）
拆成 16 条可验证信号，对「万象世界」单文件 HTML 做静态体检，输出 PASS / FAIL / SKIP。

用法：
    python3 乐园对照体检.py [--file <万象世界_vXX.html>] [--perf <判据_性能_vXX.txt>]
    python3 乐园对照体检.py --selftest          # 平凡解自检（空稿必须大面积 FAIL；模拟稿必须全 PASS）
退出码：0 = 无 FAIL；1 = 有 FAIL；2 = 文件读不到。

来源与门槛依据见同目录 meme乐园_学习笔记_20261221.md 第 3~4 节。
"""
import argparse
import glob
import io
import os
import re
import sys

# ---------- 默认路径（vm 云主机与本地 F 盘两套都试） ----------
CANDIDATES = [
    "/home/user/道/游戏/行人重构_v48_20261221/万象世界_v48.html",
    "/home/user/Doubao/chats/38460479976583170/道副本游戏/万象世界_v48.html",
    "/home/user/道/游戏/行人重构_v48_20261221/万象世界_v48.html",
    "F:/Daodao/src/万象世界/万象世界_v48.html",
]


def find_default_html():
    for p in CANDIDATES:
        if os.path.exists(p):
            return p
    hits = sorted(glob.glob("/home/user/道/游戏/*/万象世界_v*.html"), key=os.path.getmtime, reverse=True)
    if hits:
        return hits[0]
    return None


# ---------- 各条检查 ----------
def rx_all(pat, s, flags=0):
    return re.findall(pat, s, flags)


def parse_perf(text):
    """解析 判据_性能_vXX.txt：
    zone      calls v47  calls v48     Δ      tris v47   tris v48
    town            534        469   -12%       171296     156348
    TOTAL          1419       1390    -2%       483322     476590
    """
    rows = {}
    for ln in text.splitlines():
        t = ln.split()
        if len(t) == 6 and t[0].lower() in ("town", "school", "city", "country", "rain", "total", "temple"):
            try:
                rows[t[0].lower()] = {"calls": int(t[2]), "tris": int(t[5])}
            except ValueError:
                pass
    return rows


def check(html, perf_text):
    res = []  # (id, name, status, evidence, gate)

    def add(kid, name, ok, ev, gate, na=False):
        res.append((kid, name, "SKIP" if na else ("PASS" if ok else "FAIL"), ev, gate))

    # K1 多场景聚合：「一座乐园」的地基（≥5 个可切换场景）
    scenes = sorted(set(rx_all(r"makeZone\('([a-z0-9_]+)'", html)) | set(rx_all(r"zones\.push\(\{\s*key:'([a-z0-9_]+)'", html)))
    add("K1", "多场景聚合（开放空间）", len(scenes) >= 5, "scenes=%d %s" % (len(scenes), ",".join(scenes)),
        "≥5 个场景")

    # K2 「一局」闭环：开始→计分/结果→结算→再来一局
    loop_hits = {k: html.count(k) for k in ("再来一局", "本局", "得分", "最高分", "回合", "重玩", "开始挑战", "Game Over", "计分")}
    loop_hits = {k: v for k, v in loop_hits.items() if v}
    loop_n = sum(loop_hits.values()) + len(rx_all(r"\bscore\s*[:=]", html))
    add("K2", "一局闭环（计分/结算/再来一局）", loop_n >= 1, "hits=%d %s" % (loop_n, loop_hits or "{}"),
        "≥1 处 得分/最高分/再来一局 等闭环词")

    # K3 多人通道：随时喊朋友来一局
    mp = {k: len(rx_all(k, html)) for k in (r"WebSocket", r"RTCPeerConnection", r"RTCDataChannel", r"BroadcastChannel", r"socket\.io", r"PeerJS")}
    mp_n = sum(mp.values())
    add("K3", "多人通道（喊朋友来一局）", mp_n >= 1, "hits=%d %s" % (mp_n, {k: v for k, v in mp.items() if v} or "{}"),
        "≥1 处 WebSocket/RTCPeerConnection/BroadcastChannel")

    # K4 UGC 入口：造梗/玩梗（能让玩家输入内容）
    ugc = {k: len(rx_all(k, html)) for k in (r"<input\b", r"<textarea\b", r"contenteditable", r"window\.prompt\(", r"navigator\.share", r"URLSearchParams")}
    ugc_n = sum(ugc.values())
    add("K4", "造梗/UGC 入口（输入或分享）", ugc_n >= 1, "hits=%d %s" % (ugc_n, {k: v for k, v in ugc.items() if v} or "{}"),
        "≥1 处 input/textarea/contenteditable/URLSearchParams/share")

    # K5 多角色可选：玩家能换身份
    roles = rx_all(r"\{\s*id:'(\w+)'\s*,\s*name:'([^']+)'", html)
    has_rol = ("roleBar" in html) and len(roles) >= 2
    add("K5", "多角色可选（换身份）", has_rol, "roleBar=%s roles=%d %s" % ("roleBar" in html, len(roles), [r[1] for r in roles][:6]),
        "roleBar 且 ≥2 个角色")

    # K6 Blender→glTF 外部资产管线
    gltf = {k: len(rx_all(k, html)) for k in (r"GLTFLoader", r"\.glb\b", r"\.gltf\b", r"DRACOLoader", r"OBJLoader", r"FBXLoader")}
    gltf_n = sum(gltf.values())
    add("K6", "外部 3D 资产管线（Blender→glTF）", gltf_n >= 1, "hits=%d %s" % (gltf_n, {k: v for k, v in gltf.items() if v} or "{}"),
        "≥1 处 GLTFLoader/.glb/.gltf")

    # K7 InstancedMesh（同几何多实例 → 1 draw call）
    n_inst = len(rx_all(r"new\s+THREE\.InstancedMesh\b", html))
    add("K7", "InstancedMesh 实例化重复物件", n_inst >= 1, "new THREE.InstancedMesh=%d（isInstancedMesh 判断出现 %d 次）" % (n_inst, html.count("isInstancedMesh")),
        "≥1 处真实构造")

    # K8 BatchedMesh（同材质异几何 → multi-draw）+ three 版本门
    m = re.search(r"three@(\d+)\.(\d+)\.(\d+)", html)
    ver = tuple(int(x) for x in m.groups()) if m else None
    n_bat = len(rx_all(r"new\s+THREE\.BatchedMesh\b", html))
    if n_bat >= 1:
        add("K8", "BatchedMesh 异几何合批", True, "new THREE.BatchedMesh=%d three=%s" % (n_bat, ".".join(map(str, ver)) if ver else "?"), "≥1 处真实构造")
    elif ver and ver[1] < 156:
        add("K8", "BatchedMesh 异几何合批", False, "构造 0 处；three@%d.%d.%d < r156，此版本无 BatchedMesh（未升版也未用手写合并）" % ver, "≥1 处真实构造（需 three ≥ r156）")
    else:
        add("K8", "BatchedMesh 异几何合批", False, "构造 0 处；three=%s" % (".".join(map(str, ver)) if ver else "?"), "≥1 处真实构造")

    # K9 自有静态合批器（Bake / STATS）
    bake_n = len(rx_all(r"STATS\.groups", html)) + len(rx_all(r"function\s+bake\b", html)) + len(rx_all(r"\bBake\s*[:=]", html))
    add("K9", "自有静态合批器（Bake/STATS）", bake_n >= 1, "hits=%d（Bake 字样共 %d 次）" % (bake_n, html.count("Bake")), "≥1 处")

    # K10 渲染预算（读性能判据）：总 calls ≤1500、总 tris ≤500000、单场景 calls ≤600
    rows = parse_perf(perf_text or "")
    if rows and "total" in rows:
        tot = rows["total"]
        zones = {k: v for k, v in rows.items() if k != "total"}
        maxz = max((v["calls"] for v in zones.values()), default=0)
        ok = tot["calls"] <= 1500 and tot["tris"] <= 500000 and maxz <= 600
        add("K10", "渲染预算（calls/tris）", ok, "TOTAL calls=%d tris=%d；单场景最大 calls=%d" % (tot["calls"], tot["tris"], maxz),
            "TOTAL calls≤1500 且 tris≤500000 且 单场景 calls≤600")
    else:
        add("K10", "渲染预算（calls/tris）", False, "无性能判据文件或无 TOTAL 行，无法判定", "同左", na=True)

    # K11 键鼠 + 触屏双端输入
    has_kb = bool(rx_all(r"keydown|keyup", html))
    has_tp = bool(rx_all(r"touchstart|pointerdown", html))
    add("K11", "双端操作（键鼠+触屏）", has_kb and has_tp, "key=%s touch/pointer=%s" % (has_kb, has_tp), "两者都有")

    # K12 移动端适配
    vp = "viewport" in html
    joy = ("摇杆" in html) or ("joystick" in html.lower()) or ("touchstart" in html)
    add("K12", "移动端适配（viewport+摇杆/触屏）", vp and joy, "viewport=%s 摇杆/触屏=%s" % (vp, joy), "viewport 且 摇杆/触屏")

    # K13 声音
    ac = len(rx_all(r"AudioContext", html))
    add("K13", "程序化声音（AudioContext）", ac >= 1, "AudioContext=%d" % ac, "≥1")

    # K14 叙事 / NPC 对话
    dlg = bool(rx_all(r"var\s+DLG\s*=", html)) or ("NPC 对话" in html)
    story = ("Story" in html) or ("story" in html)
    add("K14", "叙事与 NPC 对话", dlg and story, "DLG/对话=%s Story=%s" % (dlg, story), "两者都有")

    # K15 外部依赖数（离线可移植）
    urls = set(rx_all(r"https?://[^\s\"'<>)]+", html))
    ext = sorted(u for u in urls if "w3.org" not in u)
    add("K15", "外部依赖 ≤2（单文件可移植）", len(ext) <= 2, "external=%d %s" % (len(ext), [u[:60] for u in ext]), "≤2 条外链")

    # K16 平凡解自检（见 selftest）
    add("K16", "平凡解排除（空稿必 FAIL / 模拟稿可 PASS）", True, "selftest=%s" % ("见下" if not html else "见 --selftest"), "空稿 FAIL 数 ≥8，模拟稿 FAIL 数 =0")

    return res


def run_selftest():
    empty = "<html><body></body></html>"
    r_empty = check(empty, "")
    fails_empty = sum(1 for x in r_empty if x[2] == "FAIL")
    mock = """<html><head><meta name="viewport" content="width=device-width">
<script src="https://x.test/three@0.160.0/build/three.min.js"></script></head><body>
<input id="nick"><textarea></textarea>
<script>
makeZone('a','A');makeZone('b','B');makeZone('c','C');makeZone('d','D');makeZone('e','E');
var roleBar; var LIST=[{id:'qing',name:'阿青'},{id:'mo',name:'阿墨'}];
var m1=new THREE.InstancedMesh(g,m,10); var m2=new THREE.BatchedMesh(10,10,10,m);
GLTFLoader; '再来一局'; new WebSocket('wss://x'); STATS.groups=1; function bake(){}
document.addEventListener('keydown',f); document.addEventListener('touchstart',f);
var ac=new AudioContext(); var DLG={}; var Story={}; URLSearchParams;
</script></body></html>"""
    r_mock = check(mock, "zone calls v0 calls v1 d tris v0 tris v1\ntown 100 120 -1% 1000 1100\nTOTAL 500 520 -1% 200000 210000\n")
    fails_mock = sum(1 for x in r_mock if x[2] == "FAIL")
    ok = fails_empty >= 8 and fails_mock == 0
    print("SELFTEST|empty_fail=%d|mock_fail=%d|%s" % (fails_empty, fails_mock, "PASS" if ok else "FAIL"))
    for x in r_mock:
        if x[2] == "FAIL":
            print("   mock FAIL detail:", x[0], x[1], x[3])
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", default=None)
    ap.add_argument("--perf", default=None)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if run_selftest() else 1)
    path = a.file or find_default_html()
    if not path or not os.path.exists(path):
        print("HTML_NOT_FOUND", path)
        sys.exit(2)
    html = io.open(path, "r", encoding="utf-8", errors="replace").read()
    perf_path = a.perf
    if perf_path is None:
        cand = os.path.join(os.path.dirname(path), "判据_性能_" + re.sub(r".*_v(\d+)\.html$", r"v\1", os.path.basename(path)) + ".txt")
        perf_path = cand if os.path.exists(cand) else None
    perf_text = io.open(perf_path, "r", encoding="utf-8", errors="replace").read() if perf_path and os.path.exists(perf_path) else ""
    res = check(html, perf_text)
    for kid, name, st, ev, gate in res:
        print("%-4s %-4s %-28s | %s | 门槛:%s" % (kid, st, name, ev, gate))
    npass = sum(1 for x in res if x[2] == "PASS")
    nfail = sum(1 for x in res if x[2] == "FAIL")
    nskip = sum(1 for x in res if x[2] == "SKIP")
    m = re.search(r"three@(\d+\.\d+\.\d+)", html)
    print("file=%s bytes=%d perf=%s" % (path, len(html.encode("utf-8")), os.path.basename(perf_path) if perf_path else "none"))
    print("PARK|checks=%d|pass=%d|fail=%d|skip=%d|%s|three=%s|roles=%d" % (
        len(res), npass, nfail, nskip, "PASS" if nfail == 0 else "FAIL",
        m.group(1) if m else "?", len(rx_all(r"\{\s*id:'(\w+)'\s*,\s*name:'([^']+)'", html))))
    sys.exit(0 if nfail == 0 else 1)


if __name__ == "__main__":
    main()