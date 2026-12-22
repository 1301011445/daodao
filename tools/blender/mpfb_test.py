# 测试 MPFB 2.0.18 无界面生成人体（Blender 4.5 LTS）
import bpy, os, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
print("ADDON_ENABLE:", addon_utils.enable("bl_ext.user_default.mpfb", default_set=True))
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.locationservice import LocationService
print("MPFB_DATA:", LocationService.get_user_data())
try:
    bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                                   feet_on_ground=True, scale=0.1, macro_detail_dict=None)
    print("HUMAN_OBJ:", bm.name, "verts:", len(bm.data.vertices), "polys:", len(bm.data.polygons))
    print("MATS:", [m.name for m in bm.data.materials])
except Exception as e:
    import traceback; traceback.print_exc()
print("OBJECTS:", [(o.name, o.type) for o in bpy.data.objects])