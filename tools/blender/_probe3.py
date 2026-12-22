import bpy, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.45, "muscle": 0.40, "weight": 0.44, "proportions": 0.68, "height": 0.70, "cupsize": 0.42, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
for m in bm.modifiers:
    print("MOD", m.name, m.type, getattr(m, 'vertex_group', None))
print("VG_TAIL", [g.name for g in bm.vertex_groups if 'mask' in g.name.lower() or 'helper-l-eye' in g.name][:20])
# 面材质索引数量
print("MAT_SLOTS", len(bm.data.materials), "colls", [c.name for c in bpy.data.collections])
