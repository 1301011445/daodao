# MPFB 专业资产版「青衫少女」v5：亚洲少女人体 + 专业皮肤/眼睛/眉睫/头发/交领长袍/白鞋 + 材质换色(淡青长发·浅青长裙·白腰带)
import bpy, os, sys, math, addon_utils
import numpy as np
from mathutils import Vector, Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

UD = r"C:\Users\LDY\AppData\Roaming\Blender Foundation\Blender\4.5\extensions\.user\user_default\mpfb\data"
OUT = r"F:\Daodao\形象\Blender练习_20261222\mpfb_v5"
TEX = os.path.join(OUT, "tex")
os.makedirs(TEX, exist_ok=True)
scene = bpy.context.scene
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUICK = "--quick" in argv
HAIR = "elvs_daisy_hair"
for i, a in enumerate(argv):
    if a == "--hair" and i + 1 < len(argv): HAIR = argv[i + 1]
TAG = ("q_" + HAIR) if QUICK else HAIR

def A(*parts): return os.path.join(UD, *parts)

# ---------- 1. 女性人体（成人比例） ----------
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.45, "muscle": 0.40, "weight": 0.44, "proportions": 0.68,
              "height": 0.70, "cupsize": 0.42, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
body = HumanService.create_human(True, True, True, True, 0.1, macro)
body.name = "DaoGirl_Body"
print("BODY", len(body.data.vertices), round(max(v.co.z for v in body.data.vertices), 3))

# ---------- 2. 皮肤 ----------
skin_mhmat = A("skins", "young_asian_female", "young_asian_female.mhmat")
try:
    HumanService.set_character_skin(skin_mhmat, body, skin_type="ENHANCED_SSS")
    print("SKIN ok", [m.name for m in body.data.materials])
except Exception as e:
    print("SKIN_ERR", repr(e)); HumanService.set_character_skin(skin_mhmat, body, skin_type="MAKESKIN")

# ---------- 3. 骨架 ----------
HumanService.add_builtin_rig(body, "default")
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("RIG", rig.name)

# ---------- 4. 专业资产 ----------
assets = []
def add_asset(path, atype, subdiv=1):
    try:
        ob = HumanService.add_mhclo_asset(path, body, asset_type=atype, subdiv_levels=subdiv)
        print("ASSET", atype, getattr(ob, "name", ob), [m.name for m in ob.data.materials] if hasattr(ob, "data") else "")
        assets.append(ob); return ob
    except Exception as e:
        print("ASSET_ERR", atype, os.path.basename(path), repr(e)); return None

ob_cloth = add_asset(A("clothes", "mindfront_kimono", "mindfront_kimono.mhclo"), "Clothes")
ob_shoes = add_asset(A("clothes", "shoes05", "shoes05.mhclo"), "Clothes")
ob_hair = add_asset(A("hair", HAIR, HAIR + ".mhclo"), "Hair")
if ob_hair is not None and not ob_hair.data.materials:
    print("HAIR_NO_MAT")
ob_eyes = add_asset(A("eyes", "high-poly", "high-poly.mhclo"), "Eyes", 0)
ob_brow = add_asset(A("eyebrows", "mindfront_eyebrows_01", "mindfront_eyebrows_01.mhclo"), "Eyebrows")
ob_lash = add_asset(A("eyelashes", "mindfront_eyelashes_02", "mindfront_eyelashes_02.mhclo"), "Eyelashes")

# ---------- 5. 贴图换色（numpy，保留 alpha） ----------
def img_np(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
    return im, w, h, px.reshape(h, w, 4)

def save_np(px, w, h, name):
    im = bpy.data.images.new(name, w, h, alpha=True)
    im.pixels.foreach_set(px.reshape(-1).astype(np.float32))
    im.file_format = 'PNG'; im.filepath_raw = os.path.join(TEX, name); im.save()
    return os.path.join(TEX, name)

def recolor_material(mt, new_path):
    """把材质里第一张彩色贴图换成 new_path"""
    if mt is None or not mt.use_nodes: return
    for n in mt.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB':
            old = n.image; n.image = bpy.data.images.load(new_path); n.image.reload(); print("RECOLOR", mt.name, os.path.basename(new_path)); return
    print("RECOLOR_SKIP", mt.name)

# 5a. 长袍：橙边→深青滚边，粉布→浅青，淡粉→白(腰带/领缘)
def recolor_cloth(path, outname):
    im, w, h, px = img_np(path); rgb = px[..., :3]
    mx = rgb.max(2); mn = rgb.min(2); s = (mx - mn) / np.maximum(mx, 1e-6)
    out = np.zeros_like(rgb)
    m_trim = s >= 0.65
    m_mid = (s >= 0.25) & (s < 0.65)
    m_lite = s < 0.25
    out[m_trim] = (mx[m_trim] / 0.94)[:, None] * np.array([0.10, 0.40, 0.50])
    out[m_mid] = (mx[m_mid] / 0.834)[:, None] * np.array([0.56, 0.84, 0.88])
    out[m_lite] = (mx[m_lite] / 0.88)[:, None] * np.array([0.93, 0.95, 0.97])
    px[..., :3] = np.clip(out, 0, 1)
    return save_np(px, w, h, outname)

if ob_cloth is not None:
    src = [n.image.filepath for n in ob_cloth.data.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and 'COL' in n.image.filepath][0]
    recolor_material(ob_cloth.data.materials[0], recolor_cloth(src, "kimono_dao.png"))

# 5b. 头发：任意发色 → 淡青渐变（暗部深青、亮部浅青）
def recolor_hair(path, outname, dark=(0.20, 0.52, 0.64), light=(0.72, 0.92, 0.96)):
    im, w, h, px = img_np(path); rgb = px[..., :3]
    L = np.clip(0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2], 0, 1)
    L = np.clip((L - 0.03) / 0.50, 0, 1) ** 0.6
    d = np.array(dark); l = np.array(light)
    px[..., :3] = d + (l - d) * L[..., None]
    return save_np(px, w, h, outname)

if ob_hair is not None and ob_hair.data.materials:
    hm = ob_hair.data.materials[0]
    srcs = [n.image.filepath for n in hm.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB']
    if srcs: recolor_material(hm, recolor_hair(srcs[0], f"hair_{HAIR}_dao.png"))

# 5c. 鞋：去色→白鞋
def recolor_white(path, outname, level=0.93):
    im, w, h, px = img_np(path); rgb = px[..., :3]
    L = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    L = 0.45 + 0.55 * L
    for c, k in enumerate((0.97, 0.985, 1.0)): px[..., c] = np.clip(L * level * k, 0, 1)
    return save_np(px, w, h, outname)

if ob_shoes is not None and ob_shoes.data.materials:
    sm = ob_shoes.data.materials[0]
    srcs = [n.image.filepath for n in sm.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB']
    if srcs: recolor_material(sm, recolor_white(srcs[0], "shoes_white.png"))

for o in bpy.data.objects:
    if o.type == 'MESH':
        print("OBJ", o.name, len(o.data.vertices), [m.name if m else None for m in o.data.materials])

# ---------- 5.5 放松站姿：双臂从 A-pose 自然垂下 ----------
def rot_world(pb, axis, angle):
    rest = pb.bone.matrix_local.to_3x3().to_quaternion()
    q = Quaternion((0.0, 1.0, 0.0), angle)
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = rest.inverted() @ q @ rest

def rot_world_axes(pb, ops):
    rest = pb.bone.matrix_local.to_3x3().to_quaternion()
    q = Quaternion((1.0, 0.0, 0.0), 0.0)
    for axis, ang in ops:
        q = Quaternion(axis, ang) @ q
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = rest.inverted() @ q @ rest

try:
    for side, sgn in ((".L", 1.0), (".R", -1.0)):
        # 先绕 Y 下放，再绕 Z 后收（A-pose 的手原本偏前，不后收会像端着手走路）
        rot_world_axes(rig.pose.bones["upperarm01" + side], [((0.0, 1.0, 0.0), sgn * 0.64), ((1.0, 0.0, 0.0), 0.30)])
        rot_world_axes(rig.pose.bones["lowerarm01" + side], [((0.0, 1.0, 0.0), sgn * 0.06)])
    print("POSE ok")
except Exception as e:
    print("POSE_ERR", repr(e))
# ---------- 6. 场景与渲染 ----------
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
light("主光", (-2.2, -3.0, 3.2), 190, 3.0, (1.0, 0.96, 0.90))
light("辅光", (2.6, -2.4, 2.0), 60, 3.0, (0.88, 0.94, 1.0))
light("轮廓光", (0.6, 3.0, 3.0), 180, 2.0, (0.84, 0.94, 1.0))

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

if QUICK:
    look_from((0, -4.2, 1.0)); scene.render.filepath = os.path.join(OUT, f"{TAG}_front.png"); bpy.ops.render.render(write_still=True)
    look_from((4.2, 0, 1.0)); scene.render.filepath = os.path.join(OUT, f'{TAG}_side.png'); bpy.ops.render.render(write_still=True)
    cam_data.lens = 110; look_from((0.42, -1.9, 1.58), target=(0, 0, 1.535))
    scene.render.resolution_x = 720; scene.render.resolution_y = 720
    scene.render.filepath = os.path.join(OUT, f"{TAG}_face.png"); bpy.ops.render.render(write_still=True)
else:
    scene.cycles.samples = 24
    for tag, loc in (("front", (0, -4.2, 1.0)), ("34", (2.7, -3.2, 1.2)), ("side", (4.2, 0, 1.0)), ("back", (0, 4.2, 1.0))):
        look_from(loc); scene.render.resolution_x = 640; scene.render.resolution_y = 960
        scene.render.filepath = os.path.join(OUT, f"v5_{tag}.png"); bpy.ops.render.render(write_still=True)
    cam_data.lens = 115; look_from((0.42, -1.9, 1.58), target=(0, 0, 1.535))
    scene.render.resolution_x = 720; scene.render.resolution_y = 720
    scene.render.filepath = os.path.join(OUT, "v5_face.png"); bpy.ops.render.render(write_still=True)
    # 导出游戏用 GLB（仅角色 + 骨架）
    try:
        bpy.ops.object.select_all(action='DESELECT')
        rig.select_set(True)
        for ch in rig.children:
            ch.select_set(True)
        bpy.context.view_layer.objects.active = rig
        glb = os.path.join(OUT, "青衫少女_mpfb.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
        print("GLB", os.path.exists(glb), round(os.path.getsize(glb) / 1024) if os.path.exists(glb) else 0, "KB")
    except Exception as e:
        print("GLB_ERR", repr(e))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "青衫少女_v5.blend"))
print("DONE_MPFB_V5")


