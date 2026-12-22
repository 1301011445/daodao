# MPFB2.0.18 无界面练习：用专业人体基础网格 + 骨架，看真实人体比例与五官
import bpy, os, math, addon_utils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

OUT = r"F:\Daodao\形象\Blender练习_20261222\mpfb"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 1.0, "age": 0.42, "muscle": 0.42, "weight": 0.45, "proportions": 0.62,
              "height": 0.55, "cupsize": 0.42, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True,
                               feet_on_ground=True, scale=0.1, macro_detail_dict=macro)
bm.name = "DaoGirl_Body"
print("HUMAN:", bm.name, len(bm.data.vertices), len(bm.data.polygons), "dims:", tuple(round(x, 3) for x in bm.dimensions))

# 骨架
try:
    HumanService.add_builtin_rig(bm, "default")
    print("RIG_OK:", [(o.name, o.type) for o in bpy.data.objects])
except Exception as e:
    print("RIG_FAIL:", e)

# 材质：肤色 + 光滑
m = bpy.data.materials.new("皮肤"); m.use_nodes = True
b = m.node_tree.nodes.get("Principled BSDF")
b.inputs["Base Color"].default_value = (0.80, 0.58, 0.46, 1)
b.inputs["Roughness"].default_value = 0.42
try:
    b.inputs["Subsurface Weight"].default_value = 0.08
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
except Exception as e:
    print("SSS_SKIP", e)
bm.data.materials.clear(); bm.data.materials.append(m)
for p in bm.data.polygons:
    p.use_smooth = True

# 场景
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.70, 0.74, 0.79, 1); bg.inputs[1].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
fl = bpy.context.object; fm = bpy.data.materials.new("地面"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.62, 0.65, 0.69, 1)
fl.data.materials.append(fm)

def light(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector((0, 0, 1.05)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light("主光", (-2.2, -3.0, 3.2), 260, 3.0, (1.0, 0.96, 0.90))
light("辅光", (2.6, -2.4, 2.0), 95, 3.0, (0.88, 0.94, 1.0))
light("轮廓光", (0.6, 3.0, 3.0), 220, 2.0, (0.84, 0.94, 1.0))

cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam; cam_data.lens = 70
def look_from(loc, target=(0, 0, 0.92)):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 20; scene.cycles.use_denoising = True
scene.render.resolution_x = 640; scene.render.resolution_y = 960
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)

for tag, loc in (("front", (0, -4.3, 1.05)), ("34", (2.6, -3.4, 1.2)), ("side", (4.3, 0, 1.05))):
    look_from(loc); scene.render.filepath = os.path.join(OUT, f"mpfb_{tag}.png"); bpy.ops.render.render(write_still=True)
# 头部特写
cam_data.lens = 110; look_from((0.5, -1.9, 1.62), target=(0, 0, 1.56))
scene.render.resolution_x = 720; scene.render.resolution_y = 720
scene.render.filepath = os.path.join(OUT, "mpfb_face.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "mpfb_base.blend"))
print("DONE_MPFB")