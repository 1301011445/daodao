# -*- coding: utf-8 -*-
"""侧身（朝右）2D 骨架 + 程序化步态 v1.0（2026-12-21）

用途：走路帧「先骨架、后画面」——由关节角度表驱动，算出 8 个相位的骨架图与关节点，
供 image_edit 作为姿势约束参考，并供 骨架步态判据.py 做数值校验。
世界坐标：x 向前（画面右），y 向上，地面 y=0；输出到 192×384 画布（脚底基线 373）。
8 相位：0 接触｜1 下沉｜2 支撑过渡｜3 前伸｜4 换边接触｜5 换边下沉｜6 换边过渡｜7 换边前伸
远侧腿/臂 = 近侧腿/臂相位 +0.5（4 帧后自动换边，左右严格对称）。
用法：python3 骨架_侧身走路.py <输出目录>
"""
import json
import math
import os
import sys
from PIL import Image, ImageDraw

# ---- 角色比例（体高 H=342，脚底基线 373，画布 192×384）--------------------
H = 342.0
L_THIGH, L_SHANK = 80.0, 80.0     # 大腿 / 小腿
SOLE_H = 16.0                     # 踝关节离地高
FOOT_HEEL, FOOT_TOE = 10.0, 29.0  # 踝→脚跟 / 踝→脚尖（水平，站平）
L_SPINE, L_NECK, R_HEAD = 102.0, 14.0, 26.0
L_UPARM, L_FOREARM = 62.0, 56.0
LEAN_DEG = 5.0                    # 躯干前倾
HIP_SEP, SHO_SEP = 3.0, 3.0       # 近/远侧关节横向错开，侧视不重叠
BASE_Y = 373                      # 画布 y（向下）脚底基线
CX = 96.0

# ---- 8 相位关节角度表（度）-------------------------------------------------
# hip: 大腿前摆为正；knee: 屈膝为正；ankle: 脚尖上翘为正（脚跟落地时 +，蹬离时 -）
PHASES = [
    # 名称       hip   knee  ankle  shoulder  elbow
    ("接触",     17.0,  3.0,  12.0,  -24.0,  14.0),
    ("下沉",     10.0, 14.0,   0.0,  -18.0,  14.0),
    ("支撑过渡",  1.0,  5.0,   0.0,   -6.0,  17.0),
    ("前伸",    -10.0,  5.0,  -6.0,    8.0,  22.0),
    ("换边接触", -16.0, 15.0, -22.0,   23.0,  27.0),  # 近腿蹬离，远腿此时为「接触」
    ("换边下沉",  -8.0, 40.0, -14.0,   17.0,  25.0),
    ("换边过渡",   2.0, 30.0,  -4.0,    5.0,  20.0),
    ("换边前伸",  11.0, 18.0,   4.0,  -10.0,  16.0),
]
# 说明：腿/臂用同一条「近侧肢体相位表」查值；远侧 = 相位 +4 取模。
# 为使 8 帧双臂与双腿严格反相，上面第 4–7 行 shoulder/elbow 已按「同侧臂反相」排好。


def leg_rel(hip_deg, knee_deg, ankle_deg):
    """返回相对髋关节(0,0)的关节点与足底最低点 y（世界 y 向上）。"""
    h = math.radians(hip_deg)
    s = math.radians(hip_deg - knee_deg)
    knee = (L_THIGH * math.sin(h), -L_THIGH * math.cos(h))
    ankle = (knee[0] + L_SHANK * math.sin(s), knee[1] - L_SHANK * math.cos(s))
    phi = math.radians(ankle_deg)

    def rot(x, y):
        return (x * math.cos(phi) - y * math.sin(phi), x * math.sin(phi) + y * math.cos(phi))

    heel = (ankle[0] + rot(-FOOT_HEEL, -SOLE_H)[0], ankle[1] + rot(-FOOT_HEEL, -SOLE_H)[1])
    toe = (ankle[0] + rot(FOOT_TOE, -SOLE_H)[0], ankle[1] + rot(FOOT_TOE, -SOLE_H)[1])
    return knee, ankle, heel, toe, min(heel[1], toe[1])


def arm_rel(sh_deg, el_deg):
    a = math.radians(sh_deg)
    b = math.radians(sh_deg + el_deg)
    elbow = (L_UPARM * math.sin(a), -L_UPARM * math.cos(a))
    wrist = (elbow[0] + L_FOREARM * math.sin(b), elbow[1] - L_FOREARM * math.cos(b))
    hand = (wrist[0] + 14 * math.sin(b), wrist[1] - 14 * math.cos(b))
    return elbow, wrist, hand


def pose(i):
    """计算第 i 相位（0..7）全身关节世界坐标（x 右，y 上）。"""
    n = len(PHASES)
    near = PHASES[i % n]
    far = PHASES[(i + n // 2) % n]
    _, hN, kN, aN, sN, eN = near
    _, hF, kF, aF, sF, eF = far
    kln, aln, hln, tln, lowN = leg_rel(hN, kN, aN)
    klf, alf, hlf, tlf, lowF = leg_rel(hF, kF, aF)
    # 骨盆高度：让两只脚里最低的那只刚好贴地（支撑脚决定骨盆，摆动脚自然离地 → 自动 bob）
    py = -min(lowN, lowF)
    lean = math.radians(LEAN_DEG)
    pelvis = (0.0, py)
    chest = (pelvis[0] + L_SPINE * math.sin(lean), pelvis[1] + L_SPINE * math.cos(lean))
    neck = (chest[0] + L_NECK * 0.5 * math.sin(lean), chest[1] + L_NECK * math.cos(lean))
    head = (neck[0] + (R_HEAD + 2) * math.sin(lean), neck[1] + (R_HEAD + 2) * math.cos(lean))
    sh = (chest[0] - 4 * math.sin(lean), chest[1] - 4 * math.cos(lean))

    def add(p, q, dx=0.0):
        return (p[0] + q[0] + dx, p[1] + q[1])

    # 近侧（靠观众一侧，画面略偏左/后），远侧略偏右/前，避免完全重叠
    hipN = (pelvis[0] - HIP_SEP, pelvis[1])
    hipF = (pelvis[0] + HIP_SEP, pelvis[1])
    J = {
        "pelvis": pelvis, "chest": chest, "neck": neck, "head": head,
        "shoulder_near": (sh[0] - SHO_SEP, sh[1]), "shoulder_far": (sh[0] + SHO_SEP, sh[1]),
        "hip_near": hipN, "hip_far": hipF,
    }
    for tag, hip, kn, an, hl, tl in (("near", hipN, kln, aln, hln, tln), ("far", hipF, klf, alf, hlf, tlf)):
        J["knee_" + tag] = add(hip, kn)
        J["ankle_" + tag] = add(hip, an)
        J["heel_" + tag] = add(hip, hl)
        J["toe_" + tag] = add(hip, tl)
    en, wn, hdn = arm_rel(sN, eN)
    ef, wf, hdf = arm_rel(sF, eF)
    J["elbow_near"] = add(J["shoulder_near"], en)
    J["wrist_near"] = add(J["shoulder_near"], wn)
    J["hand_near"] = add(J["shoulder_near"], hdn)
    J["elbow_far"] = add(J["shoulder_far"], ef)
    J["wrist_far"] = add(J["shoulder_far"], wf)
    J["hand_far"] = add(J["shoulder_far"], hdf)
    meta = dict(phase=i, name=near[0], hip_near=hN, knee_near=kN, ankle_near=aN,
                shoulder_near=sN, elbow_near=eN, bob=py)
    return J, meta


def to_px(p, scale=1.0):
    return ((CX + p[0]) * scale, (BASE_Y - p[1]) * scale)


def render(i, scale=3, clean=False):
    """画骨架预览（576×1152）。clean=True 时纯白底、无文字无箭头，供 image_edit 作姿势参考。"""
    W, Hh = int(192 * scale), int(384 * scale)
    if clean:
        im = Image.new("RGB", (W, Hh), (255, 255, 255))
        FAR, NEAR, BODY = (120, 160, 195), (30, 55, 110), (15, 15, 15)
    else:
        im = Image.new("RGB", (W, Hh), (32, 35, 42))
        FAR, NEAR, BODY = (70, 150, 170), (232, 160, 64), (224, 228, 236)
    d = ImageDraw.Draw(im)
    gy = int(BASE_Y * scale)
    d.line((0, gy, W, gy), fill=(200, 205, 215) if clean else (90, 96, 110), width=2)
    if not clean:
        for gx in range(0, W, int(24 * scale)):
            d.line((gx, gy, gx - int(10 * scale), gy + int(10 * scale)), fill=(64, 68, 80), width=1)
        ay = int(26 * scale)
        d.line((W - int(52 * scale), ay, W - int(14 * scale), ay), fill=(150, 190, 200), width=max(2, int(2 * scale)))
        d.polygon([(W - int(14 * scale), ay), (W - int(22 * scale), ay - int(5 * scale)), (W - int(22 * scale), ay + int(5 * scale))], fill=(150, 190, 200))
        d.text((W - int(116 * scale), ay - int(8 * scale)), "FACE →", fill=(150, 190, 200))

    J, meta = pose(i)
    P = lambda k: to_px(J[k], scale)

    def bone(a, b, c, w):
        d.line((P(a), P(b)), fill=c, width=w)
        r = w * 0.62
        for k in (a, b):
            x, y = P(k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    w = max(2, int(3.2 * scale))
    # 远侧
    bone("shoulder_far", "elbow_far", FAR, w)
    bone("elbow_far", "wrist_far", FAR, w)
    bone("wrist_far", "hand_far", FAR, w)
    bone("hip_far", "knee_far", FAR, w)
    bone("knee_far", "ankle_far", FAR, w)
    bone("heel_far", "toe_far", FAR, w)
    bone("ankle_far", "toe_far", FAR, max(2, w - 2))
    # 躯干
    d.line((P("pelvis"), P("chest")), fill=BODY, width=w + 1)
    d.line((P("chest"), P("neck")), fill=BODY, width=w)
    hx, hy = P("head"); r = R_HEAD * scale
    d.ellipse((hx - r, hy - r, hx + r, hy + r), outline=BODY, width=w)
    # 肩线
    d.line((P("shoulder_far"), P("shoulder_near")), fill=BODY, width=max(2, w - 1))
    # 近侧
    bone("shoulder_near", "elbow_near", NEAR, w)
    bone("elbow_near", "wrist_near", NEAR, w)
    bone("wrist_near", "hand_near", NEAR, w)
    bone("hip_near", "knee_near", NEAR, w)
    bone("knee_near", "ankle_near", NEAR, w)
    bone("heel_near", "toe_near", NEAR, w)
    bone("ankle_near", "toe_near", NEAR, max(2, w - 2))
    # 骨盆点 & 髋线
    for k in ("pelvis",):
        x, y = P(k); rr = w * 0.85
        d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=BODY)
    d.line((P("hip_far"), P("hip_near")), fill=BODY, width=max(2, w - 1))
    # 标签
    if not clean:
        d.text((int(10 * scale), int(8 * scale)), "f%d  %s" % (i + 1, meta["name"]), fill=(236, 238, 242))
    return im


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    data = {"spec": {"H": H, "BASE_Y": BASE_Y, "CX": CX, "canvas": [192, 384],
                     "segments": {"thigh": L_THIGH, "shank": L_SHANK, "spine": L_SPINE,
                                  "uparm": L_UPARM, "forearm": L_FOREARM, "head_r": R_HEAD}},
            "frames": []}
    for i in range(8):
        J, meta = pose(i)
        # 画布坐标（192×384，y 向下）存入 JSON
        cv = {k: [round(CX + x, 2), round(BASE_Y - y, 2)] for k, (x, y) in J.items()}
        contact_near = abs(min(J["heel_near"][1], J["toe_near"][1])) < 0.75
        contact_far = abs(min(J["heel_far"][1], J["toe_far"][1])) < 0.75
        data["frames"].append(dict(meta, joints_world={k: [round(x, 3), round(y, 3)] for k, (x, y) in J.items()},
                                   joints_canvas=cv,
                                   contact_near=bool(contact_near), contact_far=bool(contact_far)))
        render(i).save(os.path.join(out, "骨架_f%d.png" % (i + 1)))
        os.makedirs(os.path.join(out, "gen"), exist_ok=True)
        render(i, clean=True).save(os.path.join(out, "gen", "骨架_f%d_clean.png" % (i + 1)))
    json.dump(data, open(os.path.join(out, "skeleton.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("OK skeleton 8 frames ->", out)


if __name__ == "__main__":
    main()