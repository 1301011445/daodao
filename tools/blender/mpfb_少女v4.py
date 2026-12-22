# MPFB 专业资产版「青衫少女」v4：人体 + 皮肤(mhmat) + 专业头发/眉毛/睫毛/服装(mhclo)
# 资产来自 MakeHuman Community 资产包（CC0 / CC-BY）
import bpy, os, sys, math, addon_utils
import numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

UD = r"C:\Users\LDY\AppData\Roaming\Blender Foundation\Blender\4.5\extensions\.user\user_default\mpfb\data"
OUT = r"F:\Daodao\形象\Blender练习_20261222\mpfb_v4"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene
QUICK = "--quick" in sys.argv

def A(*parts):
    return os.path.join(UD, *parts)

# ---------- 1. 女性人体（成人比例） ----------
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.45, "muscle": 0.40, "weight": 0.44, "proportions": 0.68,
              "height": 0.70, "cupsize": 0.42, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
body = HumanService.create_human(True, True, True, True, 0.1, macro)
body.name = "DaoGirl_Body"
print("BODY", len(body.data.vertices), round(max(v.co.z for v in body.data.vertices), 3))

# ---------- 2. 皮肤 ----------
skin_mhmat = A("skins", "toigo_light_skin_with_natural_makeup", "toigo_light_skin_with_natural_makeup.mhmat")
if not os.path.exists(skin_mhmat):
    cand = [d for d in os.listdir(A("skins")) if "female" in d or "makeup" in d]
    print("SKIN_FALLBACK", cand[:3]); skin_mhmat = A("skins", cand[0], cand[0] + ".mhmat")
st = "ENHANCED_SSS"
try:
    HumanService.set_character_skin(skin_mhmat, body, skin_type=st)
except Exception as e:
    print("SKIN_ERR", repr(e)); st = "MAKESKIN"; HumanService.set_character_skin(skin_mhmat, body, skin_type=st)
print("SKIN", os.path.basename(skin_mhmat), st, [m.name for m in body.data.materials])

# ---------- 3. 骨架 ----------
HumanService.add_builtin_rig(body, "default")
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("RIG", rig.name)

# ---------- 4. 专业资产：服/发/眉/睫 ----------
assets = []
def add_asset(path, atype, subdiv=1):
    try:
        ob = HumanService.add_mhclo_asset(path, body, asset_type=atype, subdiv_levels=subdiv)
        nm = getattr(ob, "name", str(ob))
        print("ASSET", atype, nm, [m.name for m in ob.data.materials] if hasattr(ob, "data") else "")
        assets.append(ob); return ob
    except Exception as e:
        print("ASSET_ERR", atype, os.path.basename(path), repr(e)); return None

ob_cloth = add_asset(A("clothes", "mindfront_kimono", "mindfront_kimono.mhclo"), "Clothes")
ob_hair = add_asset(A("hair", "faydaen_hair_1", "faydaen_hair_1.mhclo"), "Hair")
ob_brow = add_asset(A("eyebrows", "mindfront_eyebrows_01", "mindfront_eyebrows_01.mhclo"), "Eyebrows")
ob_lash = add_asset(A("eyelashes", "mindfront_eyelashes_02", "mindfront_eyelashes_02.mhclo"), "Eyelashes")
for e in ("eyes", "eyelashes", "eyebrows", "clothes", "hair"):
    p = A(e); print("DIR", e, os.path.isdir(p))

for o in bpy.data.objects:
    if o.type == 'MESH':
        print("OBJ", o.name, len(o.data.vertices), [m.name if m else None for m in o.data.materials])

# ---------- 5. 测试渲染 ----------
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.70, 0.74, 0.79, 1); bg.inputs[1].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
fl = bpy.context.object
fm = bpy.data.materials.new("地面"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.65, 0.69, 1)
fl.data.materials.append(fm)

def light(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.15)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light("主光", (-2.2, -3.0, 3.2), 260, 3.0, (1.0, 0.96, 0.90))
light("辅光", (2.6, -2.4, 2.0), 95, 3.0, (0.88, 0.94, 1.0))
light("轮廓光", (0.6, 3.0, 3.0), 220, 2.0, (0.84, 0.94, 1.0))

cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam; cam_data.lens = 70
def look_from(loc, target=(0, 0, 0.90)):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = 12 if QUICK else 24; scene.cycles.use_denoising = True
scene.render.resolution_x = 640; scene.render.resolution_y = 960
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)

tagv = "q" if QUICK else "v4"
look_from((0, -4.2, 1.0)); scene.render.filepath = os.path.join(OUT, f"{tagv}_front.png"); bpy.ops.render.render(write_still=True)
cam_data.lens = 110; look_from((0.45, -1.9, 1.60), target=(0, 0, 1.52))
scene.render.resolution_x = 720; scene.render.resolution_y = 720
scene.render.filepath = os.path.join(OUT, f"{tagv}_face.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "青衫少女_v4.blend"))
print("DONE_MPFB_V4")