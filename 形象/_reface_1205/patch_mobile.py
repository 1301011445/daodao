# -*- coding: utf-8 -*-
"""手机端换脸：把 dao.html 里 sp10 的 FACES / EXPRS 内嵌 webp 换成新立绘那套。
做法：定位第 11 个 FACES 串、EXPRS 第 11 组的四串（happy/sad/angry/sleep），逐串整串替换，
保住原画布（132x420 / 123x380），不动机体比例，免得版面跳动。顺手把 HTML_VER 推到 200。
用法：python patch_mobile.py [--apply]
不带 --apply 只演练并导出预览。
"""
import base64
import io
import os
import re
import shutil
import sys

from PIL import Image

HTML = r"F:\Daodao\src\_apk\assets\dao.html"
ASSETS = r"F:\Daodao\形象\_reface_1205"
FACE_KEY = ("happy", "sad", "angry", "sleep")


def enc(pil):
    b = io.BytesIO()
    pil.save(b, "WEBP", quality=92, method=6)
    return base64.b64encode(b.getvalue()).decode()


def fit(im, w, h):
    sc = min(w / im.size[0], h / im.size[1])
    n = im.resize((max(1, int(round(im.size[0] * sc))), max(1, int(round(im.size[1] * sc)))), Image.LANCZOS)
    c = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    c.paste(n, ((w - n.size[0]) // 2, (h - n.size[1]) // 2), n)
    return c


def main(apply):
    t = open(HTML, encoding="utf-8").read()
    i = t.index("var FACES = [")
    k = t.index("];", i)
    faces = re.findall(r"data:image/webp;base64,([A-Za-z0-9+/=]+)", t[i:k])
    i2 = t.index("var EXPRS = [")
    k2 = t.index("];", i2)
    exprs = re.findall(r"data:image/webp;base64,([A-Za-z0-9+/=]+)", t[i2:k2])
    assert len(faces) == 14 and len(exprs) == 48, (len(faces), len(exprs))

    old_face = faces[10]
    fw, fh = Image.open(io.BytesIO(base64.b64decode(old_face))).size
    new_face = fit(Image.open(os.path.join(ASSETS, "face_10_512.png")).convert("RGBA"), fw, fh)
    new_face_uri = enc(new_face)
    print("FACE 132 canvas -> %dx%d  b64 %d (old %d)" % (new_face.size[0], new_face.size[1], len(new_face_uri), len(old_face)))

    pairs = []
    for gi, key in enumerate(FACE_KEY):
        old = exprs[40 + gi]
        ew, eh = Image.open(io.BytesIO(base64.b64decode(old))).size
        new = fit(Image.open(os.path.join(ASSETS, "expr512_%s.png" % key)).convert("RGBA"), ew, eh)
        uri = enc(new)
        pairs.append((old, uri))
        print("EXPR %-5s -> %dx%d b64 %d (old %d)" % (key, new.size[0], new.size[1], len(uri), len(old)))
        new.save(os.path.join(ASSETS, "mobile_new_expr10_%s.png" % key))

    new_face.save(os.path.join(ASSETS, "mobile_new_face10.png"))

    if not apply:
        print("DRY|未写入")
        return 0

    bak = HTML + ".bak_20261205"
    if not os.path.exists(bak):
        shutil.copy2(HTML, bak)
    assert t.count(old_face) == 1, "旧立绘串不唯一"
    t = t.replace(old_face, new_face_uri, 1)
    for old, uri in pairs:
        assert t.count(old) == 1, "旧表情串不唯一"
        t = t.replace(old, uri, 1)
    assert t.count("var HTML_VER = '199';") == 1, "HTML_VER 不是 199"
    t = t.replace("var HTML_VER = '199';", "var HTML_VER = '200';", 1)
    open(HTML, "w", encoding="utf-8", newline="\n").write(t)
    print("APPLY|ok  html=%d B" % os.path.getsize(HTML))
    return 0


if __name__ == "__main__":
    raise SystemExit(main("--apply" in sys.argv))
