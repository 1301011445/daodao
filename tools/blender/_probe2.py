import bpy, addon_utils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.45, "muscle": 0.40, "weight": 0.44, "proportions": 0.68, "height": 0.70, "cupsize": 0.42, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
print("DIM", tuple(round(x,3) for x in bm.dimensions), "loc", tuple(round(x,3) for x in bm.location))
mw = bm.matrix_world
names = {g.index: g.name for g in bm.vertex_groups}
want = ["joint-l-eye","joint-r-eye","joint-head","joint-neck","helper-hair","joint-l-hand","joint-l-foot-1","joint-l-eye-target"]
acc = {w: [] for w in want}
for v in bm.data.vertices:
    for g in v.groups:
        n = names.get(g.group)
        if n in acc and g.weight > 0.3:
            acc[n].append(mw @ v.co)
for w in want:
    pts = acc[w]
    if pts:
        c = sum(pts, Vector()) / len(pts)
        zs = [p.z for p in pts]; xs=[p.x for p in pts]; ys=[p.y for p in pts]
        print(w, "n=", len(pts), "c=", tuple(round(k,3) for k in c), "z", round(min(zs),3), round(max(zs),3), "x", round(min(xs),3), round(max(xs),3), "y", round(min(ys),3), round(max(ys),3))
    else:
        print(w, "EMPTY")
# 头围/颈/腰/踝 关键高度截面宽度
import collections
vs = [(mw @ v.co) for v in bm.data.vertices]
H = max(p.z for p in vs)
print("HEIGHT", round(H,3))
for frac in (0.02,0.08,0.25,0.45,0.55,0.62,0.75,0.88,0.92,0.97):
    z = H*frac
    sel = [p for p in vs if abs(p.z - z) < 0.02]
    if sel:
        print("sec z=", round(z,3), "x", round(min(p.x for p in sel),3), round(max(p.x for p in sel),3), "y", round(min(p.y for p in sel),3), round(max(p.y for p in sel),3))
