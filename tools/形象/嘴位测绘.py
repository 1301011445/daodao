# 程序版本：v1.0 | 2026-12-05 | 量每只形象的嘴中心位置，给口型层用（Q-226）
# 用法：python -X utf8 嘴位测绘.py
# 脸框口径与 pet.cs 一致：圆心 (faceAtX*w, faceAtY*h)，半径 = faceAtW*imgW/2（像素）
# 输出：坐标表 + 对照图 嘴位测绘_对照.png
import io
import os

from PIL import Image, ImageDraw

SRC = r"F:\Daodao\src\桌面分身\faces_cut5"
OUT = r"F:\Daodao\形象\_reface_1205\嘴位测绘_对照.png"

FAX = [0.485, 0.492, 0.50, 0.492, 0.50, 0.50, 0.486, 0.498, 0.44, 0.50, 0.51, 0.50]
FAY = [0.250, 0.276, 0.215, 0.266, 0.203, 0.179, 0.219, 0.285, 0.255, 0.430, 0.254, 0.258]
FAW = [0.40, 0.42, 0.46, 0.52, 0.46, 0.42, 0.30, 0.38, 0.26, 0.24, 0.22, 0.44]


def lum(p):
    return 0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]


def measure(path, fax, fay, faw):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    r = faw * w / 2.0
    cxp, cyp = fax * w, fay * h
    x0, y0 = int(max(0, cxp - r)), int(max(0, cyp - r))
    x1, y1 = int(min(w, cxp + r)), int(min(h, cyp + r))
    box = im.crop((x0, y0, x1, y1))
    bw, bh = box.size
    px = box.load()
    # 只在下半张脸找：嘴必然在脸框中线以下
    ystart = int(bh * 0.50)
    cand = []
    for y in range(ystart, bh):
        for x in range(bw):
            c = px[x, y]
            if lum(c) < 92:  # 描线/瞳孔级别的暗
                cand.append((x, y))
    if not cand:
        return None
    # 取最靠下那一簇（嘴/下巴描线）：先按 y 排序取后 35% 的集合做加权中心
    cand.sort(key=lambda t: t[1])
    tail = cand[int(len(cand) * 0.65):]
    mx = sum(t[0] for t in tail) / len(tail)
    my = sum(t[1] for t in tail) / len(tail)
    return dict(img=os.path.basename(path), size=(w, h), box=(x0, y0, x1, y1),
                bw=bw, bh=bh, mx=mx, my=my, r=r, cxp=cxp, cyp=cyp,
                rx=(mx) / bw, ry=(my) / bh)


def main():
    rows = []
    for i, (a, b, c) in enumerate(zip(FAX, FAY, FAW)):
        p = os.path.join(SRC, "face_%d.png" % i)
        if not os.path.exists(p):
            continue
        m = measure(p, a, b, c)
        if m:
            m["sp"] = i
            rows.append(m)
    print("SP|img|faceBox|mouthInBox(x,y 0~1)|dy/半径")
    for m in rows:
        dy = (m["my"] - m["bh"] / 2.0) / (m["r"] / m["bw"] * m["bw"] / 2.0) if m["bw"] else 0
        print("SP%d|%s|%dx%d|%.3f,%.3f|%.2f" % (m["sp"], m["img"], m["bw"], m["bh"], m["rx"], m["ry"], dy))

    # 对照图：每只脸框放大 4 倍，打十字标出量到的嘴位
    tiles = []
    for m in rows:
        im = Image.open(os.path.join(SRC, m["img"])).convert("RGB").crop(m["box"])
        k = 4
        im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        px, py = m["mx"] * k, m["my"] * k
        d.line([(px - 14, py), (px + 14, py)], fill=(255, 0, 0), width=2)
        d.line([(px, py - 14), (px, py + 14)], fill=(255, 0, 0), width=2)
        d.rectangle([0, 0, im.width - 1, im.height - 1], outline=(0, 200, 255))
        d.text((4, 4), "SP%d" % m["sp"], fill=(255, 255, 0))
        tiles.append(im)
    cw = max(t.width for t in tiles)
    chh = max(t.height for t in tiles)
    cols = 4
    rws = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cw * cols, chh * rws), (28, 28, 32))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * cw, (i // cols) * chh))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    print("对照图：%s (%dx%d)" % (OUT, sheet.width, sheet.height))


if __name__ == "__main__":
    main()
