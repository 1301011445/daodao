from PIL import Image
import os
root = r"F:\Daodao\形象\Blender练习_20261222"
ren = os.path.join(root, "renders")
def grid(names, out, cols):
    ims = [Image.open(os.path.join(ren, n)).convert("RGB") for n in names]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), (230, 232, 235))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(os.path.join(root, out))
    print(out, sheet.size)
grid(["rest_front.png", "rest_34.png", "rest_side.png", "rest_back.png"], "四视图_静立.png", 4)
grid(["walk_01.png", "walk_07.png", "walk_13.png", "walk_19.png"], "走路循环_四关键帧.png", 4)
for n in ["青衫少女_练习.blend", "青衫少女_走路.glb"]:
    p = os.path.join(root, n)
    print(n, os.path.exists(p), round(os.path.getsize(p)/1024, 1), "KB" if os.path.exists(p) else "")
