import bpy, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.40, "muscle": 0.40, "weight": 0.42, "proportions": 0.65, "height": 0.55, "cupsize": 0.45, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
print("DIM", tuple(round(x,3) for x in bm.dimensions), "BB", [tuple(round(c,3) for c in v) for v in (bm.bound_box[0], bm.bound_box[6])])
vg = [g.name for g in bm.vertex_groups]
print("VG_EYE", [n for n in vg if any(k in n.lower() for k in ("eye","brow","lash","hair","head","neck","hand","foot"))][:40])
print("VG_COUNT", len(vg))
