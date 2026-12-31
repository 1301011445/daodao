# -*- coding: utf-8 -*-
import bpy, addon_utils, time
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

def test(age, muscle, weight, proportions, height):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    macro = TargetService.get_default_macro_info_dict()
    macro.update({"gender": 1.0, "age": age, "muscle": muscle, "weight": weight, "proportions": proportions, "height": height})
    macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
    body = HumanService.create_human(True, True, True, True, 0.1, macro)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    eo = body.evaluated_get(dg)
    zs = [(eo.matrix_world @ v.co).z for v in eo.data.vertices]
    xs = [(eo.matrix_world @ v.co).x for v in eo.data.vertices]
    print("PROBE age=%.2f muscle=%.2f weight=%.2f prop=%.2f height=%.2f -> eval_top=%.3f width=%.3f scale=%s" % (
        age, muscle, weight, proportions, height, max(zs), max(xs) - min(xs), [round(s, 3) for s in body.scale]))

for args in [(0.56, 0.56, 0.45, 0.74, 0.84), (0.56, 0.56, 0.45, 0.74, 0.74), (0.56, 0.56, 0.45, 0.74, 0.70),
             (0.60, 0.58, 0.46, 0.76, 0.72), (0.64, 0.58, 0.46, 0.76, 0.70)]:
    test(*args)
print("PROBE_DONE")
