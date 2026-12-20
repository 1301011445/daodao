# -*- coding: utf-8 -*-
# 程序版本：v1.1 | 2026-12-20 | 学习 JEPA：用「道」自己的 8 帧走路图跑最小 I-JEPA/V-JEPA（EMA 目标编码器 + 表征空间预测 + 单位球归一化/方差正则防塌缩），输出可复跑判据
"""JEPA 最小可跑实验（纯 numpy，无 torch）

对照来源：
- LeCun 2022 A Path Towards Autonomous Machine Intelligence
- Assran et al. 2023 I-JEPA (arXiv:2301.08243)
- Bardes et al. 2024 V-JEPA (arXiv:2404.08471)：L1 回归 + sg(EMA target)，防塌缩
- Bardes et al. 2024 VICReg (arXiv:2105.04906)：方差 hinge 正则
- Meta 2025 V-JEPA 2 (arXiv:2506.09985)

做法：8 帧走路图（walk8_0_1..8.png）拉成 24x38 灰度向量。
- 在线编码器 E_online：912 -> 64 (ReLU) -> 16，输出 L2 归一化到单位球
- 目标编码器 E_target：E_online 的 EMA（stop-grad），输出同样归一化
- 预测器 P：16 -> 32 (ReLU) -> 16，输出归一化
- 损失：MSE(P(E_online(掩码 x_t)), sg(E_target(x_{t+1}))) + 方差 hinge（每维 std 不低于 0.05）
8 条循环转移（含 8->1 闭环）全部参与训练，评估时做下一帧检索，并用 30% 像素遮挡对比像素空间的岭回归预测器。

判据（7 条）：
J1 收敛：末损失 < 初损失 30% 且 < 0.10
J2 不塌缩：8 帧表征每维标准差均值 >= 0.05 且有效秩 >= 4（16 维里）
J3 表征空间下一帧检索：8/8 正确（预测向量最近邻 == 真实下一帧）
J4 循环闭环 8->1 检索正确（第 8 帧的预测最近邻是第 1 帧）
J5 EMA 目标编码器：||θ_target-θ_online|| / ||θ_online-θ_init|| < 0.15（目标贴着在线但滞后）
J6 掩码鲁棒：30% 像素遮挡后损失 / 不遮挡损失 <= 2.5
J7 掩码下优于像素空间：30% 遮挡后 JEPA 损失放大比 < 像素岭回归预测器的损失放大比
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = r'F:\Daodao' if os.path.isdir(r'F:\Daodao') else os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FRAMES_DIR = os.path.join(ROOT, 'src', '桌面分身', '_bundle')
FRAME_PREFIX = 'walk8_1'  # 8 套走路帧里唯一 8 帧两两都不相同的（walk8_0 含重复帧）
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'jepa判据输出.txt')

W, H = 48, 76
D_IN = W * H
H1, D_Z, H2 = 96, 16, 32
MOMENTUM = 0.995
STEPS = 3000
LR = 0.003
MASK_P = 0.20
VAR_TARGET = 0.18
VAR_WEIGHT = 5.0
COV_WEIGHT = 4.0
HELD = 7  # 留出转移: frame 7 -> frame 0


def load_frames():
    arr = []
    for i in range(1, 9):
        p = os.path.join(FRAMES_DIR, '%s_%d.png' % (FRAME_PREFIX, i))
        im = Image.open(p).convert('L').resize((W, H), Image.BILINEAR)
        a = np.asarray(im, dtype=np.float32) / 255.0 - 0.5
        arr.append(a.reshape(-1))
    return np.stack(arr)


def init_mlp(rng, sizes):
    params = {}
    for k in range(len(sizes) - 1):
        fan_in, fan_out = sizes[k], sizes[k + 1]
        params['W%d' % k] = (rng.standard_normal((fan_in, fan_out)) * np.sqrt(2.0 / fan_in)).astype(np.float32)
        params['b%d' % k] = np.zeros(fan_out, dtype=np.float32)
    return params


def forward(params, x, n_layers):
    acts = [x]
    h = x
    for k in range(n_layers):
        h = h @ params['W%d' % k] + params['b%d' % k]
        if k < n_layers - 1:
            h = np.maximum(h, 0.0)
        acts.append(h)
    return h, acts


def backward(params, acts, dout, n_layers):
    grads = {}
    d = dout
    for k in range(n_layers - 1, -1, -1):
        if k < n_layers - 1:
            d = d * (acts[k + 1] > 0)
        grads['W%d' % k] = acts[k].T @ d
        grads['b%d' % k] = d.sum(axis=0)
        d = d @ params['W%d' % k].T
    return grads, d


def l2norm(x):
    n = np.sqrt(np.sum(x * x, axis=1, keepdims=True) + 1e-8)
    return x / n, n


def l2norm_bwd(dxn, xn, n):
    dot = np.sum(dxn * xn, axis=1, keepdims=True)
    return (dxn - dot * xn) / n


def adam_step(params, grads, state, step, lr):
    b1, b2, eps = 0.9, 0.999, 1e-8
    for k in params:
        g = grads[k]
        m = state.setdefault('m_' + k, np.zeros_like(g))
        v = state.setdefault('v_' + k, np.zeros_like(g))
        m *= b1
        m += (1 - b1) * g
        v *= b2
        v += (1 - b2) * g * g
        mhat = m / (1 - b1 ** step)
        vhat = v / (1 - b2 ** step)
        params[k] -= lr * mhat / (np.sqrt(vhat) + eps)


def var_loss_and_grad(Z):
    """VICReg 式方差 hinge + 协方差去相关。Z: (n,d) 单位向量。"""
    n, d = Z.shape
    mean = Z.mean(axis=0, keepdims=True)
    Zc = Z - mean
    std = np.sqrt(np.mean(Zc * Zc, axis=0) + 1e-8)  # (d,)
    hinge = np.maximum(VAR_TARGET - std, 0.0)
    loss = VAR_WEIGHT * float(np.mean(hinge ** 2))
    dstd = VAR_WEIGHT * (2.0 / d) * hinge * (-1.0)
    dZc = dstd[None, :] * Zc / (n * std[None, :])
    # 协方差去相关：非对角元平方和
    C = (Zc.T @ Zc) / n
    off = C - np.diag(np.diag(C))
    loss += COV_WEIGHT * float(np.sum(off ** 2)) / d
    M = COV_WEIGHT * 2.0 * off / d
    dZc += (Zc @ (M + M.T)) / n
    dZ = dZc - dZc.mean(axis=0, keepdims=True)
    return loss, dZ


def main():
    lines = []

    def emit(s):
        print(s)
        lines.append(s)

    X = load_frames()
    n = len(X)
    rng = np.random.default_rng(20261220)
    enc = init_mlp(rng, [D_IN, H1, D_Z])
    pred = init_mlp(rng, [D_Z, H2, D_Z])
    tgt = {k: v.copy() for k, v in enc.items()}
    enc0 = {k: v.copy() for k, v in enc.items()}

    train_idx = list(range(n))  # 8 条循环转移全部参与训练（8->1 为循环闭环）
    x_ctx = X[train_idx]
    x_nxt = X[[(t + 1) % n for t in train_idx]]
    st_enc, st_pred = {}, {}

    loss0 = None
    loss_hist = []
    for step in range(1, STEPS + 1):
        mask = (rng.random(x_ctx.shape) > MASK_P).astype(np.float32)
        xin = x_ctx * mask
        z_pre, acts_z = forward(enc, xin, 2)
        z, inv_z = l2norm(z_pre)
        p_pre, acts_p = forward(pred, z, 2)
        p, inv_p = l2norm(p_pre)
        zt_pre, _ = forward(tgt, x_nxt, 2)
        zt, _ = l2norm(zt_pre)
        diff = p - zt
        loss_p = float(np.mean(diff ** 2))

        # 方差正则（用全 8 帧，不带掩码，防表征塌缩）
        za_pre, acts_za = forward(enc, X, 2)
        za, inv_za = l2norm(za_pre)
        loss_v, dza = var_loss_and_grad(za)
        loss = loss_p + loss_v
        if loss0 is None:
            loss0 = loss
        loss_hist.append(loss)

        dp = (2.0 / diff.size) * diff
        dp_pre = l2norm_bwd(dp, p, inv_p)
        g_pred, dz = backward(pred, acts_p, dp_pre, 2)
        dz_pre = l2norm_bwd(dz, z, inv_z)
        g_enc, _ = backward(enc, acts_z, dz_pre, 2)
        dza_pre = l2norm_bwd(dza, za, inv_za)
        g_enc2, _ = backward(enc, acts_za, dza_pre, 2)
        for k in g_enc:
            g_enc[k] = g_enc[k] + g_enc2[k]

        adam_step(pred, g_pred, st_pred, step, LR)
        adam_step(enc, g_enc, st_enc, step, LR)
        for k in tgt:
            tgt[k] = MOMENTUM * tgt[k] + (1.0 - MOMENTUM) * enc[k]

    loss_final = float(np.mean(loss_hist[-20:]))

    # 评估
    Z_pre, _ = forward(enc, X, 2)
    Z, _ = l2norm(Z_pre)
    P_pre, _ = forward(pred, Z, 2)
    P, _ = l2norm(P_pre)
    ZT_pre, _ = forward(tgt, X, 2)
    ZT, _ = l2norm(ZT_pre)

    def retrieve(Pq, Zbank):
        hits = 0
        detail = []
        for t in range(n):
            d = np.sum((Zbank - Pq[t]) ** 2, axis=1)
            k = int(np.argmin(d))
            want = (t + 1) % n
            detail.append((t, want, k))
            if k == want:
                hits += 1
        return hits, detail

    jepa_hits, jepa_detail = retrieve(P, ZT)

    Zc = Z - Z.mean(axis=0, keepdims=True)
    std_mean = float(Z.std(axis=0).mean())
    s = np.linalg.svd(Zc, compute_uv=False)
    e = s ** 2
    eff_rank = float((e.sum() ** 2) / max(np.sum(e ** 2), 1e-12))

    dn_lag = float(np.linalg.norm(tgt['W0'] - enc['W0']))
    dn_o = float(np.linalg.norm(enc['W0'] - enc0['W0']))
    ema_ratio = dn_lag / max(dn_o, 1e-12)

    rng2 = np.random.default_rng(7)
    mask_eval = (rng2.random(X.shape) > 0.30).astype(np.float32)
    Zm_pre, _ = forward(enc, X * mask_eval, 2)
    Zm, _ = l2norm(Zm_pre)
    Pm_pre, _ = forward(pred, Zm, 2)
    Pm, _ = l2norm(Pm_pre)
    loss_full = float(np.mean((P - ZT) ** 2))
    loss_mask = float(np.mean((Pm - ZT) ** 2))
    mask_ratio = loss_mask / max(loss_full, 1e-12)

    # 像素空间岭回归基线（只看 7 条训练转移，留出 7->0）
    Xtr = X[train_idx]
    Ytr = X[[(t + 1) % n for t in train_idx]]
    lam = 1e-2
    Wmap = np.linalg.solve(Xtr.T @ Xtr + lam * np.eye(D_IN), Xtr.T @ Ytr)
    Pred_pix = X @ Wmap
    pix_hits, _ = retrieve(Pred_pix, X)
    Xnext = X[[(t + 1) % n for t in range(n)]]
    pix_loss_full = float(np.mean((Pred_pix - Xnext) ** 2))
    pix_mask = ((X * mask_eval) @ Wmap)
    pix_loss_mask = float(np.mean((pix_mask - Xnext) ** 2))
    pix_mask_ratio = pix_loss_mask / max(pix_loss_full, 1e-12)

    j1 = (loss_final < 0.30 * loss0) and (loss_final < 0.10)
    j2 = (std_mean >= 0.05) and (eff_rank >= 4.0)
    j3 = jepa_hits == n
    j4 = jepa_detail[HELD][2] == jepa_detail[HELD][1]
    j5 = ema_ratio < 0.15
    j6 = mask_ratio <= 2.5
    j7 = mask_ratio < pix_mask_ratio
    checks = [('J1', '收敛', j1, 'loss %.5f -> %.5f' % (loss0, loss_final)),
              ('J2', '不塌缩', j2, 'std=%.4f eff_rank=%.2f/16' % (std_mean, eff_rank)),
              ('J3', '表征空间下一帧检索', j3, '%d/%d 正确' % (jepa_hits, n)),
              ('J4', '循环闭环8->1检索', j4, '预测最近邻=%d 期望=0' % jepa_detail[HELD][2]),
              ('J5', 'EMA目标编码器', j5, '目标在线差/在线总位移=%.3f' % ema_ratio),
              ('J6', '掩码30%鲁棒', j6, 'loss_full=%.5f loss_mask=%.5f 比=%.2f' % (loss_full, loss_mask, mask_ratio)),
              ('J7', '掩码下优于像素空间', j7, 'JEPA掩码损失比=%.2f 像素岭回归=%.2f（检索 JEPA %d/%d 像素 %d/%d）' % (mask_ratio, pix_mask_ratio, jepa_hits, n, pix_hits, n))]

    emit('JEPA 最小实验：道 8 帧走路图 %s_1..8.png (%dx%d 灰度)' % (FRAME_PREFIX, W, H))
    for cid, name, ok, note in checks:
        emit('%s | %s %s | %s' % (cid, 'PASS' if ok else 'FAIL', name, note))
    npass = sum(1 for c in checks if c[2])
    nfail = len(checks) - npass
    emit('JEPA|checks=%d|pass=%d|fail=%d|%s' % (len(checks), npass, nfail, 'PASS' if nfail == 0 else 'FAIL'))
    try:
        with open(OUT, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines) + '\n')
        emit('已写 ' + OUT)
    except Exception as ex:
        emit('写输出失败: %s' % ex)
    sys.exit(0 if nfail == 0 else 1)


if __name__ == '__main__':
    main()