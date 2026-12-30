# -*- coding: utf-8 -*-
"""按 dao.html 的手机端公式离线渲染 sp12 + 长剑，用于校准 WPN_AX/WPN_AY。"""
from PIL import Image
import numpy as np, math

WPN = Image.open(r'F:\Daodao\_tmp\sp12_probe\weapon_sword.png').convert('RGBA')
CW, CH, CX, CY, TH = 260, 250, 130, 182, 210


def render(char_path, ax, ay, out_path, bg=(60, 160, 200)):
    char = Image.open(char_path).convert('RGBA')
    baseW = int(round(TH * char.size[0] / char.size[1]))  # 140
    canvas = Image.new('RGBA', (CW, CH), bg + (255,))
    ch = char.resize((baseW, TH), Image.LANCZOS)
    canvas.alpha_composite(ch, (int(round(CX - baseW / 2)), CY - TH))
    # 武器
    wpH = TH * 0.40
    wpW = wpH * WPN.size[0] / WPN.size[1]
    wpX = -baseW / 2 + ax * baseW
    wpY = -TH + ay * TH
    th = math.radians(-53)
    c, s = math.cos(th), math.sin(th)
    gx, gy = wpW * 0.79, wpH * 0.19
    # 逐画布像素逆映射
    arr = np.array(canvas)
    wsrc = np.array(WPN.resize((int(round(wpW)), int(round(wpH))), Image.LANCZOS))
    wy, wx = np.mgrid[0:CH, 0:CW]
    lx = wx - CX - wpX
    ly = wy - CY - wpY
    # R^T (逆旋转)
    ux = c * lx + s * ly + gx
    uy = -s * lx + c * ly + gy
    m = (ux >= 0) & (ux < wpW) & (uy >= 0) & (uy < wpH)
    ui = np.clip(ux[m].astype(int), 0, wsrc.shape[1] - 1)
    vi = np.clip(uy[m].astype(int), 0, wsrc.shape[0] - 1)
    pix = wsrc[vi, ui]
    yy, xx = wy[m], wx[m]
    # 简单 alpha 合成（武器叠在角色上）
    dst = arr[yy, xx].astype(float)
    sa = pix[:, 3:4].astype(float) / 255.0
    rgb = pix[:, :3].astype(float) * sa + dst[:, :3] * (1 - sa)
    aa = pix[:, 3].astype(float) + dst[:, 3] * (1 - sa[:, 0])
    arr[yy, xx, :3] = np.clip(rgb, 0, 255).astype(np.uint8)
    arr[yy, xx, 3] = np.clip(aa, 0, 255).astype(np.uint8)
    Image.fromarray(arr).resize((CW * 2, CH * 2), Image.NEAREST).convert('RGB').save(out_path)
    return out_path


if __name__ == '__main__':
    NEW = r'F:\Daodao\_tmp\sp12_probe\FACES_12_new.png'
    OLD = r'F:\Daodao\_tmp\sp12_probe\FACES_12.webp'
    render(OLD, 0.6893, 0.5509, r'F:\Daodao\_tmp\sp12_probe\r_old_oldanchor.png')
    render(NEW, 0.6893, 0.5509, r'F:\Daodao\_tmp\sp12_probe\r_new_oldanchor.png')
    render(NEW, 0.6464, 0.5429, r'F:\Daodao\_tmp\sp12_probe\r_new_newanchor.png')
    # 三联拼
    ims = [Image.open(r'F:\Daodao\_tmp\sp12_probe\r_%s.png' % k) for k in ['old_oldanchor', 'new_oldanchor', 'new_newanchor']]
    tt = Image.new('RGB', (sum(i.size[0] for i in ims) + 30, ims[0].size[1]), (30, 30, 30))
    x = 0
    for i in ims:
        tt.paste(i, (x, 0)); x += i.size[0] + 15
    tt.save(r'F:\Daodao\_tmp\sp12_probe\triptych.png')
    print('done', tt.size)
