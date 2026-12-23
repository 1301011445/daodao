import bpy, addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
UD=r"C:\Users\LDY\AppData\Roaming\Blender Foundation\Blender\4.5\extensions\.user\user_default\mpfb\data"
macro=TargetService.get_default_macro_info_dict(); macro.update({"gender":1.0,"age":0.36,"muscle":0.44,"weight":0.42,"proportions":0.68,"height":0.80}); macro["race"]={"asian":1.0,"caucasian":0.0,"african":0.0}
body=HumanService.create_human(True,True,True,True,0.1,macro)
ob=HumanService.add_mhclo_asset(UD+r"\eyebrows\mindfront_eyebrows_01\mindfront_eyebrows_01.mhclo", body, asset_type="Eyebrows", subdiv_levels=1)
print("BROB", ob, type(ob))
mats = ob.data.materials if hasattr(ob,'data') else []
print("BMATS", [m.name if m else None for m in mats])
for m in mats:
    if m and m.use_nodes:
        for n in m.node_tree.nodes:
            print("NODE", n.type, n.name, getattr(n,'image',None) and (n.image.filepath, n.image.colorspace_settings.name))
