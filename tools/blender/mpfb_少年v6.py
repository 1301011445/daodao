# 程序版本：v1.0 | 2026-12-31 | MPFB 少年 v6：模型更成熟（年龄/肌肉/骨架比例上调）+ 画面更真实（影棚环幕/四点光/高采样/AgX）+ 角色更灵活（站/挥手/迈步/跃起 四姿）
# 用法：blender.exe -b --python mpfb_少年v6.py -- [--quick] [--no-poses]
import bpy, os, sys, math, addon_utils, time
import numpy as np
from mathutils import Vector, Quaternion
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

UD = r"C:\Users\LDY\AppData\Roaming\Blender Foundation\Blender\4.5\extensions\.user\user_default\mpfb\data"
OUT = r"F:\Daodao\形象\少年v6_20261231"
TEX = os.path.join(OUT, "tex")
os.makedirs(TEX, exist_ok=True)
scene = bpy.context.scene
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUICK = "--quick" in argv
NO_POSES = "--no-poses" in argv
HAIR = "cortu_short_messy_hair"

def A(*parts): return os.path.join(UD, *parts)

# ---------- 1. 男性人体（v6 更成熟：年龄 0.36→0.64、肌肉 0.44→0.60、体重 0.42→0.46、骨架比例 0.68→0.76；height macro 0.84 实测 2.08m 太高，回调 0.63 实测 1.79m） ----------
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 1.0, "age": 0.64, "muscle": 0.60, "weight": 0.46, "proportions": 0.76,
              "height": 0.63})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
body = HumanService.create_human(True, True, True, True, 0.1, macro)
body.name = "DaoBoy_Body"
print("BODY", len(body.data.vertices), round(max(v.co.z for v in body.data.vertices), 3))

# ---------- 2. 皮肤 ----------
skin_mhmat = A("skins", "young_asian_male", "young_asian_male.mhmat")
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

ob_cloth = add_asset(A("clothes", "male_casualsuit06", "male_casualsuit06.mhclo"), "Clothes")
ob_shoes = add_asset(A("clothes", "shoes04", "shoes04.mhclo"), "Clothes")
ob_hair = add_asset(A("hair", HAIR, HAIR + ".mhclo"), "Hair")
ob_eyes = add_asset(A("eyes", "high-poly", "high-poly.mhclo"), "Eyes", 0)
ob_brow = add_asset(A("eyebrows", "mindfront_eyebrows_01", "mindfront_eyebrows_01.mhclo"), "Eyebrows")

# ---------- 5. 贴图换色（沿用 v5 口径：白短袖 + 浅灰长裤 + 黑碎发） ----------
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
    if mt is None or not mt.use_nodes: return
    for n in mt.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB':
            n.image = bpy.data.images.load(new_path); n.image.reload(); print("RECOLOR", mt.name, os.path.basename(new_path)); return
    print("RECOLOR_SKIP", mt.name)

def _boxblur(a, r=14, iters=3):
    for _ in range(iters):
        n = a.shape[1]; p = np.pad(a, ((0, 0), (r, r)), mode='edge')
        c = np.cumsum(np.concatenate([np.zeros((p.shape[0], 1), dtype=np.float32), p], axis=1), axis=1)
        a = (c[:, 2 * r + 1:] - c[:, :n]) / (2 * r + 1)
        n = a.shape[0]; p = np.pad(a, ((r, r), (0, 0)), mode='edge')
        c = np.cumsum(np.concatenate([np.zeros((1, p.shape[1]), dtype=np.float32), p], axis=0), axis=0)
        a = (c[2 * r + 1:] - c[:n]) / (2 * r + 1)
    return a

def recolor_cloth_boy(path, outname):
    im, w, h, px = img_np(path); rgb = px[..., :3].copy()
    L = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    Llow = _boxblur(L.astype(np.float32))
    rows = np.arange(h)[:, None]
    trouser = rows < h * 0.50
    tg = np.clip(0.42 + 0.52 * L, 0, 0.90)
    sw = np.clip(0.90 + 0.09 * Llow, 0, 0.985)
    g = tg[..., None] * np.array([0.985, 0.99, 1.0])
    wv = sw[..., None] * np.array([0.99, 0.995, 1.0])
    out = np.where(trouser[..., None], g, wv)
    px[..., :3] = np.clip(out, 0, 1)
    return save_np(px, w, h, outname)
if ob_cloth is not None and ob_cloth.data.materials:
    cm = ob_cloth.data.materials[0]
    srcs = [n.image.filepath for n in cm.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB']
    if srcs: recolor_material(cm, recolor_cloth_boy(srcs[0], "casual06_dao.png"))

def recolor_hair(path, outname, dark=(0.035, 0.038, 0.048), light=(0.27, 0.29, 0.34)):
    im, w, h, px = img_np(path); rgb = px[..., :3]
    L = np.clip(0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2], 0, 1)
    L = np.clip((L - 0.02) / 0.45, 0, 1) ** 0.65
    d = np.array(dark); l = np.array(light)
    px[..., :3] = d + (l - d) * L[..., None]
    return save_np(px, w, h, outname)

if ob_hair is not None and ob_hair.data.materials:
    hm = ob_hair.data.materials[0]
    srcs = [n.image.filepath for n in hm.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB']
    if srcs: recolor_material(hm, recolor_hair(srcs[0], f"hair_{HAIR}_dao.png"))

if ob_brow is not None and ob_brow.data.materials:
    try:
        for bm in ob_brow.data.materials:
            if not bm or not bm.use_nodes: continue
            for n in bm.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    n.inputs['Base Color'].default_value = (0.045, 0.040, 0.045, 1.0)
                    try: n.inputs['Roughness'].default_value = 0.65
                    except Exception: pass
    except Exception as e:
        print("BROW_ERR", repr(e))

# ---------- 5.5 姿势系统（世界轴旋转；基准 = v5 的自然垂臂站姿） ----------
def rot_world_axes(pb, ops):
    rest = pb.bone.matrix_local.to_3x3().to_quaternion()
    q = Quaternion((1.0, 0.0, 0.0), 0.0)
    for axis, ang in ops:
        q = Quaternion(axis, ang) @ q
    pb.rotation_mode = 'QUATERNION'
    pb.rotation_quaternion = rest.inverted() @ q @ rest

X = (1.0, 0.0, 0.0); Y = (0.0, 1.0, 0.0); Z = (0.0, 0.0, 1.0)

def reset_pose():
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0)
        pb.location = (0.0, 0.0, 0.0)
    rig.location = (0.0, 0.0, 0.0)

def base_relaxed():
    """v5 的自然垂臂站姿。"""
    reset_pose()
    for side, sgn in ((".L", 1.0), (".R", -1.0)):
        rot_world_axes(rig.pose.bones["upperarm01" + side], [(Y, sgn * 0.64), (X, 0.30)])
        rot_world_axes(rig.pose.bones["lowerarm01" + side], [(Y, sgn * 0.06)])

def pose_stand():
    base_relaxed()

def pose_wave():
    """右手抬起挥手打招呼：上臂外展上举、小臂上折、手腕微摆，左手自然下垂，头略偏。"""
    base_relaxed()
    rot_world_axes(rig.pose.bones["upperarm01.R"], [(Y, 1.62), (X, -0.10)])
    rot_world_axes(rig.pose.bones["lowerarm01.R"], [(Y, 0.95), (X, -0.15)])
    rot_world_axes(rig.pose.bones["wrist.R"], [(Y, 0.22), (Z, 0.15)])
    rot_world_axes(rig.pose.bones["neck01"], [(Y, 0.06)])
    rot_world_axes(rig.pose.bones["spine03"], [(Y, 0.05)])

def pose_stride():
    """迈步前行：左腿前迈、右腿后蹬，右臂前摆、左臂后摆，躯干微前倾。"""
    base_relaxed()
    rot_world_axes(rig.pose.bones["upperleg01.L"], [(X, -0.45)])
    rot_world_axes(rig.pose.bones["lowerleg01.L"], [(X, 0.30)])
    rot_world_axes(rig.pose.bones["foot.L"], [(X, -0.10)])
    rot_world_axes(rig.pose.bones["upperleg01.R"], [(X, 0.30)])
    rot_world_axes(rig.pose.bones["lowerleg01.R"], [(X, 0.15)])
    rot_world_axes(rig.pose.bones["foot.R"], [(X, 0.25)])
    rot_world_axes(rig.pose.bones["upperarm01.L"], [(Y, 0.64), (X, 0.30)])
    rot_world_axes(rig.pose.bones["lowerarm01.L"], [(Y, 0.06), (X, 0.10)])
    rot_world_axes(rig.pose.bones["upperarm01.R"], [(Y, -0.64), (X, -0.32)])
    rot_world_axes(rig.pose.bones["lowerarm01.R"], [(Y, -0.06), (X, -0.45)])
    rot_world_axes(rig.pose.bones["spine03"], [(X, -0.07)])
    rot_world_axes(rig.pose.bones["spine01"], [(X, -0.04)])

def pose_jump():
    """跃起：双膝屈起、双臂外展上举，整体腾空 0.26m，躯干微收。"""
    base_relaxed()
    rig.location = (0.0, 0.0, 0.26)
    for side in (".L", ".R"):
        rot_world_axes(rig.pose.bones["upperleg01" + side], [(X, -0.72)])
        rot_world_axes(rig.pose.bones["lowerleg01" + side], [(X, 0.95)])
        rot_world_axes(rig.pose.bones["foot" + side], [(X, 0.25)])
    rot_world_axes(rig.pose.bones["upperarm01.L"], [(Y, -0.78), (X, -0.15)])
    rot_world_axes(rig.pose.bones["lowerarm01.L"], [(Y, -0.35)])
    rot_world_axes(rig.pose.bones["upperarm01.R"], [(Y, 0.78), (X, -0.15)])
    rot_world_axes(rig.pose.bones["lowerarm01.R"], [(Y, 0.35)])
    rot_world_axes(rig.pose.bones["spine03"], [(X, -0.10)])

POSES = [("pose_1_stand", pose_stand, "站立"), ("pose_2_wave", pose_wave, "挥手"),
         ("pose_3_stride", pose_stride, "迈步"), ("pose_4_jump", pose_jump, "跃起")]

# ---------- 5.6 真实世界包围盒（create_human 报的 HTOP 是未套骨架前的局部值，取评估网格实际头顶） ----------
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
TOP = 0.0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("DaoBoy_Body"):
        eo = o.evaluated_get(dg)
        for v in eo.data.vertices:
            z = (eo.matrix_world @ v.co).z
            if z > TOP: TOP = z
print("TOP_EVAL %.3f" % TOP)

# ---------- 6. 场景：影棚环幕 + 四点光（v6 画面更真实） ----------
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.45, 0.50, 0.58, 1); bg.inputs[1].default_value = 0.10

# 环幕（半径 7m 圆柱，无盖；相机全在环内，Cycles 双面渲染）——取代 v5 的纯色世界背景
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=7.0, depth=7.0, end_fill_type='NOTHING', location=(0, 0, 3.5))
cy = bpy.context.object; cy.name = "环幕"
cm2 = bpy.data.materials.new("环幕灰"); cm2.use_nodes = True
b2 = cm2.node_tree.nodes["Principled BSDF"]
b2.inputs["Base Color"].default_value = (0.30, 0.33, 0.38, 1); b2.inputs["Roughness"].default_value = 0.92
cy.data.materials.append(cm2)

bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
fl = bpy.context.object; fl.name = "地面"
fm = bpy.data.materials.new("地面"); fm.use_nodes = True
fb = fm.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = (0.33, 0.35, 0.39, 1); fb.inputs["Roughness"].default_value = 0.38
fl.data.materials.append(fm)

def light(name, loc, energy, size, color=(1, 1, 1), target=None):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc
    tgt = target if target is not None else (0, 0, TOP * 0.58)
    lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return lo

light("主光", (-2.6, -2.5, 3.3), 330, 2.2, (1.0, 0.95, 0.885))    # 暖主光 45° 侧前（侧一点，脸部有明暗塑形）
light("辅光", (2.7, -2.3, 1.9), 60, 3.2, (0.84, 0.92, 1.0))       # 冷辅光 补暗部
light("轮廓光", (0.9, 3.0, 3.1), 360, 1.6, (0.80, 0.92, 1.0))     # 冷轮廓光 勾发丝/肩线
light("顶光", (0.0, -0.4, 3.7), 55, 2.2, (1.0, 0.98, 0.95))        # 顶部柔光 打亮头顶与肩

cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
cam_data.dof.use_dof = False

def look_from(loc, target=None, lens=None, fstop=None):
    if target is None: target = (0, 0, TOP * 0.50)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if lens: cam_data.lens = lens
    if fstop:
        cam_data.dof.use_dof = True; cam_data.dof.focus_distance = (Vector(loc) - Vector(target)).length
        cam_data.dof.aperture_fstop = fstop
    else:
        cam_data.dof.use_dof = False

scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 6
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)

# 取景参数（按真实头顶 TOP 计算）：全身机位
VIEW_Z = TOP * 0.50
VIEW_CAM_Z = TOP * 0.54
FRONT_D = 4.75
FACE_TZ = TOP - 0.145
FACE_CZ = TOP - 0.055

t0 = time.time()

if QUICK:
    scene.cycles.samples = 10
    scene.render.resolution_x = 420; scene.render.resolution_y = 630
    pose_stand(); look_from((0, -FRONT_D, VIEW_CAM_Z), target=(0, 0, VIEW_Z), lens=70)
    scene.render.filepath = os.path.join(OUT, "q6_front.png"); bpy.ops.render.render(write_still=True)
    cam_data.lens = 115; look_from((0.42, -1.9, FACE_CZ), target=(0, 0, FACE_TZ), fstop=3.2)
    scene.render.resolution_x = 480; scene.render.resolution_y = 480
    scene.render.filepath = os.path.join(OUT, "q6_face.png"); bpy.ops.render.render(write_still=True)
    scene.cycles.samples = 8; scene.render.resolution_x = 420; scene.render.resolution_y = 630
    for nm, fn, _ in POSES[1:]:
        fn(); look_from((1.9, -3.9, TOP * 0.56), target=(0, 0, TOP * 0.55), lens=58)
        scene.render.filepath = os.path.join(OUT, "q6_%s.png" % nm); bpy.ops.render.render(write_still=True)
    print("QUICK_DONE %.1fs" % (time.time() - t0))
else:
    scene.cycles.samples = 22
    # 先复位自然站姿、存 blend + 导出 GLB（不等渲染，防止中途超时丢文件）
    pose_stand()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "白衫少年_v6.blend"))
    try:
        bpy.ops.object.select_all(action='DESELECT')
        rig.select_set(True)
        for ch in rig.children:
            ch.select_set(True)
        bpy.context.view_layer.objects.active = rig
        glb = os.path.join(OUT, "白衫少年_v6.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
        print("GLB", os.path.exists(glb), round(os.path.getsize(glb) / 1024) if os.path.exists(glb) else 0, "KB")
    except Exception as e:
        print("GLB_ERR", repr(e))
    # 四视图 800x1200
    for tag, loc in (("front", (0, -FRONT_D, VIEW_CAM_Z)), ("34", (2.7, -3.2, TOP * 0.62)),
                     ("side", (4.2, 0, VIEW_CAM_Z)), ("back", (0, 4.2, VIEW_CAM_Z))):
        look_from(loc, target=(0, 0, VIEW_Z), lens=70); scene.render.resolution_x = 800; scene.render.resolution_y = 1200
        scene.render.filepath = os.path.join(OUT, "v6_%s.png" % tag); bpy.ops.render.render(write_still=True)
    # 面部特写 960x960（浅景深）
    scene.cycles.samples = 28
    cam_data.lens = 115; look_from((0.42, -1.9, FACE_CZ), target=(0, 0, FACE_TZ), fstop=3.2)
    scene.render.resolution_x = 960; scene.render.resolution_y = 960
    scene.render.filepath = os.path.join(OUT, "v6_face.png"); bpy.ops.render.render(write_still=True)
    # 主视觉 hero 900x1200（3/4 微仰 + 浅景深）
    scene.cycles.samples = 28
    look_from((2.2, -3.5, TOP * 0.48), target=(0, 0, TOP * 0.52), lens=78, fstop=4.0)
    scene.render.resolution_x = 900; scene.render.resolution_y = 1200
    scene.render.filepath = os.path.join(OUT, "v6_hero.png"); bpy.ops.render.render(write_still=True)
    # 四姿 600x900
    if not NO_POSES:
        scene.cycles.samples = 14
        for nm, fn, _ in POSES:
            fn(); look_from((1.9, -3.9, TOP * 0.56), target=(0, 0, TOP * 0.55), lens=58)
            scene.render.resolution_x = 600; scene.render.resolution_y = 900
            scene.render.filepath = os.path.join(OUT, "v6_%s.png" % nm); bpy.ops.render.render(write_still=True)
    pose_stand()
    print("FULL_DONE %.1fs" % (time.time() - t0))
print("DONE_MPFB_BOY_V6 TOP=%.3f" % TOP)
