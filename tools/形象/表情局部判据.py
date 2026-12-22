# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-22 | 形象域·表情局部判据（E1–E8）：主角 sp12/sp13 四表情只改五官
"""判 14 个运行时形象里缺表情的两位主角（sp13 青衫少女、sp12 白衫少年）新补的
expr_<sp>_happy/sad/angry/sleep.png 是否「局部只改五官」：

  E1 规格同源   与 stand_<sp>.png 同画布（192×384 RGBA）、alpha 逐像素一致、四边 alpha≤16、主体≥8000
  E2 身体恒等   画面下 70%（脖子以下）与立绘 RGB 逐像素一致（变化像素=0）
  E3 头区集中   变化像素全部落在上 30% 头区，集中度 ≥90%（旧整套重画 expr_10 仅 25.7%，拦）
  E4 变化有效   变化像素 ∈[400,4000]、眼部框 ≥150px、嘴部框 ≥60px（平凡解=原样复制立绘、0 变化，拦）
  E5 四表情不同 四张两两变化像素 ≥300（复制同一张到四态，拦）
  E6 清晰度不降 脸部框 Laplacian std ≥ 0.90×立绘（贴图发糊，拦）
  E7 不加符号   两颊红度变化 |Δ|≤6（不加腮红）；新增高饱和蓝（泪滴）=0、新增高饱和红（怒纹）≤10
  E8 不裁不白   非透明主体区域与立绘完全一致（alpha 不变 → 无新白边/毛边）

内置反例自检（不计入主判）：
  · 平凡解 A：把 stand 直接当 expr → E4 FAIL
  · 反慢特征 B：旧整套重画 expr_10_happy vs stand_10 → E2/E3 FAIL
用法：
  E:\\Python313\\python.exe -X utf8 表情局部判据.py [--dir <表情目录>] [--json out.json]
末行：EXPRLOCAL|species=2|files=8|pass=8|fail=0|PASS
"""
import argparse
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "src", "_apk", "assets")
SP_ALL = (13, 12)
KEYS = ("happy", "sad", "angry", "sleep")

# 脸部各框（192×384 立绘坐标）：眼睛/嘴/两颊
REGION = {
    13: dict(eye=(78, 40, 120, 55), mouth=(84, 55, 114, 70), cheekL=(74, 52, 86, 62), cheekR=(110, 52, 122, 62)),
    12: dict(eye=(80, 38, 118, 53), mouth=(86, 52, 114, 68), cheekL=(76, 48, 88, 58), cheekR=(110, 48, 122, 58)),
}
TH = 2  # 判定「变化」的单通道差值阈值（0–255）


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.int16)


def redness(a, box):
    r = a[box[1]:box[3], box[0]:box[2], :3].astype(np.float32)
    return float((r[..., 0] - (r[..., 1] + r[..., 2]) / 2.0).mean())


def lap_face(a, box):
    g = a[:, :, :3].astype(np.float32).mean(2)
    return float(ndimage.laplace(g)[box[1]:box[3], box[0]:box[2]].std())


def check_one(sp, base, e):
    """返回 (通过名列表, 失败名列表, 指标dict)"""
    fails, info = [], {}
    if e.shape != base.shape:
        return [], ["E1"], {"shape": "%s≠%s" % (e.shape[:2], base.shape[:2])}
    H, W = base.shape[:2]
    a_ok = (e[..., 3] == base[..., 3]).all()
    edge = int(max(e[0, :, 3].max(), e[-1, :, 3].max(), e[:, 0, 3].max(), e[:, -1, 3].max()))
    area = int((e[..., 3] >= 200).sum())
    if not (a_ok and edge <= 16 and area >= 8000):
        fails.append("E1")
    both = (e[..., 3] >= 200) & (base[..., 3] >= 200)
    diff = np.abs(e[..., :3] - base[..., :3]).max(2)
    ch = (diff > TH) & both
    tot = int(ch.sum())
    head_h = int(H * 0.30)
    body_diff = int((ch[head_h:]).sum())
    head = int(ch[:head_h].sum())
    conc = (100.0 * head / tot) if tot else 0.0
    if body_diff != 0:
        fails.append("E2")
    if conc < 90.0:
        fails.append("E3")
    rg = REGION.get(sp, dict(eye=(78, 38, 120, 55), mouth=(84, 52, 114, 68), cheekL=(74, 48, 86, 60), cheekR=(110, 48, 122, 60)))
    eye = int(ch[rg["eye"][1]:rg["eye"][3], rg["eye"][0]:rg["eye"][2]].sum())
    mouth = int(ch[rg["mouth"][1]:rg["mouth"][3], rg["mouth"][0]:rg["mouth"][2]].sum())
    if not (400 <= tot <= 4000 and eye >= 150 and mouth >= 60):
        fails.append("E4")
    lap_b = lap_face(base, (70, 34, 126, 76))
    lap_e = lap_face(e, (70, 34, 126, 76))
    ratio = lap_e / max(1e-6, lap_b)
    if ratio < 0.90:
        fails.append("E6")
    dL = redness(e, rg["cheekL"]) - redness(base, rg["cheekL"])
    dR = redness(e, rg["cheekR"]) - redness(base, rg["cheekR"])
    rgb = e[..., :3].astype(np.float32)
    brgb = base[..., :3].astype(np.float32)
    blue = ((rgb[..., 2] - rgb[..., 0] > 50) & (rgb[..., 2] > 140)) & ~((brgb[..., 2] - brgb[..., 0] > 50) & (brgb[..., 2] > 140))
    red = ((rgb[..., 0] - rgb[..., 1] > 90) & (rgb[..., 0] > 190)) & ~((brgb[..., 0] - brgb[..., 1] > 90) & (brgb[..., 0] > 190))
    blue_n, red_n = int(blue.sum()), int(red.sum())
    if abs(dL) > 6.0 or abs(dR) > 6.0 or blue_n > 0 or red_n > 10:
        fails.append("E7")
    if not a_ok:
        fails.append("E8")
    ok = [g for g in ("E1", "E2", "E3", "E4", "E6", "E7", "E8") if g not in fails]
    info.update(tot=tot, conc=round(conc, 1), body=body_diff, eye=eye, mouth=mouth,
                lap=round(lap_e, 1), lap_ratio=round(ratio, 3), cheekL=round(dL, 1), cheekR=round(dR, 1),
                blue=blue_n, red=red_n, edge=edge, area=area)
    return ok, fails, info


def pairwise(sp, arrs):
    worst = 10 ** 9
    for i in range(len(KEYS)):
        for j in range(i + 1, len(KEYS)):
            a, b = arrs[KEYS[i]], arrs[KEYS[j]]
            dd = int(((np.abs(a[..., :3] - b[..., :3]).max(2) > TH) & (a[..., 3] >= 200) & (b[..., 3] >= 200)).sum())
            worst = min(worst, dd)
    return worst


def self_test():
    """反例：判据必须能拦住『原样复制』与『旧整身重画』"""
    base13 = load(os.path.join(ASSETS, "stand_13.png"))
    _, f_copy, info_copy = check_one(13, base13, base13)
    # 只用单帧检查：E4 应 FAIL（tot=0）
    ok_a = "E4" in f_copy
    # 旧整身重画：expr_10_happy vs stand_10
    b10 = load(os.path.join(ASSETS, "stand_10.png"))
    e10 = load(os.path.join(ASSETS, "expr_10_happy.png"))
    _, f_old, info_old = check_one(10, b10, e10) if e10.shape == b10.shape else ([], ["E1"], {})
    ok_b = ("E2" in f_old) or ("E3" in f_old) or ("E1" in f_old)
    return ok_a, ok_b, info_copy, info_old


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=ASSETS)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    ok_a, ok_b, info_copy, info_old = self_test()
    print("反例A 原样复制立绘 -> E4 FAIL=%s (tot=%s)" % ("OK" if ok_a else "BAD", info_copy.get("tot")))
    print("反例B 旧整身重画 expr_10_happy -> E2/E3/E1 FAIL=%s (conc=%s%% body=%s)" % ("OK" if ok_b else "BAD", info_old.get("conc"), info_old.get("body")))
    npass = nfail = 0
    report = {"species": {}, "selftest": {"copy_blocked": ok_a, "old_fullbody_blocked": ok_b}}
    for sp in SP_ALL:
        bp = os.path.join(ASSETS, "stand_%d.png" % sp)
        base = load(bp)
        files = {}
        arrs = {}
        for k in KEYS:
            p = os.path.join(a.dir, "expr_%d_%s.png" % (sp, k))
            if not os.path.exists(p):
                print("sp%-2d %-5s 缺图 %s" % (sp, k, p))
                nfail += 1
                continue
            e = load(p)
            arrs[k] = e
            files[k] = os.path.getsize(p)
        if len(arrs) < 4:
            report["species"]["sp%d" % sp] = {"missing": 4 - len(arrs)}
            continue
        worst_pair = pairwise(sp, arrs)
        sp_info = {"files": files, "pair_min": worst_pair}
        for k in KEYS:
            ok, fails, info = check_one(sp, base, arrs[k])
            if worst_pair < 300:
                fails = list(dict.fromkeys(fails + ["E5"]))
            good = len(fails) == 0
            npass += 1 if good else 0
            nfail += 0 if good else 1
            sp_info[k] = info
            print("sp%-2d %-5s %s tot=%d 头区%.1f%% 身差%d 眼%d 嘴%d lap%.1f(%.2fx) 颊Δ%+.1f/%+.1f 蓝%d 红%d 两两最小%d %s"
                  % (sp, k, "PASS" if good else "FAIL", info["tot"], info["conc"], info["body"], info["eye"], info["mouth"],
                     info["lap"], info["lap_ratio"], info["cheekL"], info["cheekR"], info["blue"], info["red"], worst_pair,
                     ",".join(fails)))
        report["species"]["sp%d" % sp] = sp_info
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=1)
    st_ok = report["selftest"]["copy_blocked"] and report["selftest"]["old_fullbody_blocked"]
    verdict = "PASS" if (nfail == 0 and st_ok) else "FAIL"
    print("EXPRLOCAL|species=%d|files=%d|pass=%d|fail=%d|selftest=%s|%s"
          % (len(SP_ALL), npass + nfail, npass, nfail, "PASS" if st_ok else "FAIL", verdict))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())