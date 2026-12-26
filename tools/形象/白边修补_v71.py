# -*- coding: utf-8 -*-
# 程序版本：v1.0 | 2026-12-26 | 白边修补：MediaKit 抠图母版 -> 运行时素材（sp12 少年先落地）
r"""为什么会有这轮修补：
  v70 少年站姿/招手/跨坐/骑兽是用「近白连通域去底」抠的，白衬衫高光与白背景同色，
  轮廓被咬出一排白色锯齿（白边）；骑兽图腿间/腹下的白色背景还成块留着。
  旧 tools\形象\白边判据.py v0.4 只量轮廓与内侧的色差中位数，既查不到白衬衫上的
  白锯齿，也查不到白底残块——实查暗底图才看出来（2026-12-26 用户「白边问题，多去查看」）。

做法：
  1) 用 MediaKit remove-image-background（scene=general）对原始白底图/修好剪影的摊平图抠图，
     母版存本地（见 MASTERS），以后可离线复跑；
  2) 按旧素材画布尺寸、旧人物包围盒（高/底/中心）缩放贴合，换图不换显示大小；
  3) expr_12_* 只换 alpha（身体与 stand_12 同源同相位，五官 RGB 保留）；
  4) 覆盖前备份到 _bak\白边v71_20261226\{apk,bundle}\。

用法：
  E:\Python313\python.exe -X utf8 tools\形象\白边修补_v71.py --check   # 只量不写
  E:\Python313\python.exe -X utf8 tools\形象\白边修补_v71.py           # 备份+写
尾行 EDGEFIX71|files=N|pass=P|fail=F|PASS/FAIL
"""
import os, sys, shutil
import numpy as np
from PIL import Image

ROOT = r"F:\Daodao"
APK = os.path.join(ROOT, r"src\_apk\assets")
BUN = os.path.join(ROOT, r"src\桌面分身\_bundle")
BAKROOT = os.path.join(ROOT, r"_bak\白边v71_20261226")
MASTERS = {
    "stand": os.path.join(ROOT, r"形象\立绘_少年_20261220\after\少年_立绘_v71_MediaKit抠图.png"),
    "wave": os.path.join(ROOT, r"形象\v70\after_v71\招手足_MediaKit抠图.png"),
    "ride": os.path.join(ROOT, r"形象\v70\after_v71\跨坐_MediaKit抠图.png"),
    "ridef": os.path.join(ROOT, r"形象\v70\after_v71\骑兽_MediaKit抠图.png"),
}
CHECK_ONLY = "--check" in sys.argv


def bbox40(im):
    a = np.asarray(im.convert("RGBA"))[:, :, 3]
    ys, xs = np.where(a >= 40)
    return int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1


def fit_to_ref(master, ref_path):
    """把抠好的母版套进旧素材画布：人物高=旧内容高，底对齐旧底，水平对齐旧中心。"""
    old = Image.open(ref_path).convert("RGBA")
    W, H = old.size
    ox0, oy0, ox1, oy1 = bbox40(old)
    oh, ow = oy1 - oy0, ox1 - ox0
    mb = bbox40(master)
    crop = master.convert("RGBA").crop(mb)
    scale = oh / float(crop.height)
    if crop.width * scale > W - 2:
        scale = (W - 2) / float(crop.width)
    nw = max(1, int(round(crop.width * scale)))
    nh = max(1, int(round(crop.height * scale)))
    small = crop.resize((nw, nh), Image.LANCZOS)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # 底对齐旧内容底（oy1 为开区间，贴图 y 用 oy1-1 作为最后一行）
    py = (oy1 - 1) - nh + 1
    py = max(1, min(H - nh - 0, py))
    px = int(round((ox0 + ox1) / 2.0 - nw / 2.0))
    px = max(1, min(W - nw - 1, px))
    out.paste(small, (px, py), small)
    return out


def read_alpha(path):
    return np.asarray(Image.open(path).convert("RGBA"))[:, :, 3].copy()


def main():
    masters = {k: Image.open(p).convert("RGBA") for k, p in MASTERS.items()}
    plan = []
    # (目标路径, 类别, 来源)
    plan.append((os.path.join(APK, "stand_12.png"), "fit", "stand"))
    for nm in ("expr_12_happy", "expr_12_sad", "expr_12_angry", "expr_12_sleep"):
        plan.append((os.path.join(APK, nm + ".png"), "alpha_from_stand", None))
    plan.append((os.path.join(APK, "wave_12.png"), "fit", "wave"))
    plan.append((os.path.join(APK, "ride_12.png"), "fit", "ride"))
    plan.append((os.path.join(APK, "ridef_12.png"), "fit", "ridef"))
    plan.append((os.path.join(BUN, "face_12.png"), "fit", "stand"))
    for i in range(1, 9):
        plan.append((os.path.join(BUN, "walk8_12_%d.png" % i), "fit", "stand"))
    plan.append((os.path.join(BUN, "ride_12.png"), "fit", "ride"))
    plan.append((os.path.join(BUN, "ridef_12.png"), "fit", "ridef"))

    results = []
    new_stand_alpha = None
    for path, kind, key in plan:
        nm = os.path.basename(path)
        sub = "apk" if os.path.dirname(path) == APK else "bundle"
        old = Image.open(path).convert("RGBA")
        if kind == "fit":
            out = fit_to_ref(masters[key], path)
            if key == "stand" and path == os.path.join(APK, "stand_12.png"):
                new_stand_alpha = np.asarray(out)[:, :, 3].copy()
        else:
            arr = np.asarray(old).copy()
            arr[:, :, 3] = new_stand_alpha  # 与 stand_12 同尺寸同相位
            out = Image.fromarray(arr, "RGBA")
        # 校验
        ob = bbox40(old); nb = bbox40(out)
        oh, nh = ob[3] - ob[1], nb[3] - nb[1]
        ow, nw = ob[2] - ob[0], nb[2] - nb[0]
        edge_ok = nb[0] >= 1 and nb[1] >= 1 and nb[2] <= old.size[0] - 1 and nb[3] <= old.size[1]
        size_ok = out.size == old.size
        h_ok = abs(nh - oh) <= max(2, int(round(oh * 0.02)))
        alpha_ok = int((np.asarray(out)[:, :, 3] > 8).sum()) > 100
        ok = bool(size_ok and edge_ok and h_ok and alpha_ok)
        note = "size=%dx%d 内容高%+d (%d->%d) 宽%+d 边=%s" % (
            out.size[0], out.size[1], nh - oh, oh, nh, nw - ow, "OK" if edge_ok else "BAD")
        results.append((sub, nm, ok, note))
        if not CHECK_ONLY and ok:
            dst_bak = os.path.join(BAKROOT, sub, nm)
            os.makedirs(os.path.dirname(dst_bak), exist_ok=True)
            if not os.path.exists(dst_bak):
                shutil.copy2(path, dst_bak)
            out.save(path, "PNG", optimize=True)

    npass = sum(1 for r in results if r[2]); nfail = len(results) - npass
    for sub, nm, ok, note in results:
        print("%s %-7s %-20s %s" % ("PASS" if ok else "FAIL", sub, nm, note))
    print("EDGEFIX71|files=%d|pass=%d|fail=%d|%s%s" % (
        len(results), npass, nfail, "PASS" if nfail == 0 else "FAIL",
        "|check-only" if CHECK_ONLY else ""))
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())