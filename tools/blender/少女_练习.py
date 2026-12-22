# Blender 4.5 LTS 无界面练习 v2：手办质感·青衫少女（建模 + 骨架 + 走路循环 + 渲染）
# 用法: blender.exe -b -P 少女_练习.py
import bpy, bmesh, math, os
from mathutils import Vector

OUT = r"F:\Daodao\形象\Blender练习_20261222"
REN = os.path.join(OUT, "renders")
os.makedirs(REN, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------- 材质（色彩按 sRGB 视觉校准，避免过曝发白）----------------
def M(name, rgb, rough=0.55, metal=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try:
        b.inputs["Specular IOR Level"].default_value = spec
    except Exception:
        pass
    return m

MAT_SKIN  = M("皮肤", (0.90, 0.70, 0.58), 0.45)
MAT_HAIR  = M("淡青长发", (0.35, 0.68, 0.76), 0.30, 0.08)
MAT_HAIR2 = M("发带/深青", (0.16, 0.42, 0.50), 0.42)
MAT_ROBE  = M("浅青长裙", (0.50, 0.79, 0.82), 0.50)
MAT_ROBE2 = M("交领深青", (0.19, 0.47, 0.55), 0.48)
MAT_WHITE = M("白腰带/白鞋", (0.93, 0.94, 0.95), 0.38)
MAT_EYE   = M("眼睛", (0.05, 0.07, 0.12), 0.15)
MAT_LIP   = M("嘴唇", (0.82, 0.42, 0.45), 0.42)
MAT_FLOOR = M("地面", (0.62, 0.65, 0.69), 0.85)

PARTS = []   # (obj, bone)

def finish(obj, mat, bone, smooth=True):
    if mat is not None:
        obj.data.materials.append(mat)
    if smooth and obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True
    PARTS.append((obj, bone))
    return obj

def revolve(name, profile, seg=48, mat=None, bone=None, loc=(0, 0, 0), scale=(1, 1, 1)):
    """profile: [(radius, z), ...] 自下而上"""
    verts, faces = [], []
    n = len(profile)
    for (r, z) in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(n - 1):
        for i in range(seg):
            a = j * seg + i; b = j * seg + (i + 1) % seg
            c = (j + 1) * seg + (i + 1) % seg; d = (j + 1) * seg + i
            faces.append((a, b, c, d))
    vc = len(verts); verts.append((0, 0, profile[0][1]))
    for i in range(seg):
        faces.append((vc, (i + 1) % seg, i))
    vc2 = len(verts); verts.append((0, 0, profile[-1][1]))
    base = (n - 1) * seg
    for i in range(seg):
        faces.append((vc2, base + i, base + (i + 1) % seg))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    ob.location = loc; ob.scale = scale
    return finish(ob, mat, bone)

def sphere(name, loc, scale, mat, bone, seg=28, rings=18, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name
    ob.scale = scale
    return finish(ob, mat, bone)

def cyl(name, loc, r, depth, mat, bone, scale=(1, 1, 1), rot=(0, 0, 0), verts=28):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name
    ob.scale = scale
    return finish(ob, mat, bone)

def box(name, loc, scale, mat, bone, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name
    ob.scale = scale
    return finish(ob, mat, bone, smooth=False)

# ================= 角色（面向 -Y，正面在 -Y 一侧）=================
# --- 长裙（浅青，收腰 A 字到脚踝）---
revolve("长裙", [(0.280, 0.150), (0.268, 0.30), (0.246, 0.50), (0.205, 0.70),
                (0.158, 0.88), (0.128, 1.00), (0.120, 1.05)],
        seg=64, mat=MAT_ROBE, bone="skirt")
# 裙摆深青滚边
revolve("裙边", [(0.284, 0.150), (0.286, 0.170), (0.281, 0.195)],
        seg=64, mat=MAT_ROBE2, bone="skirt")
# 上身
revolve("上身", [(0.120, 1.00), (0.112, 1.10), (0.128, 1.25), (0.142, 1.36),
                (0.118, 1.43), (0.072, 1.465)],
        seg=48, mat=MAT_ROBE, bone="chest")
# 白腰带
revolve("白腰带", [(0.132, 0.975), (0.138, 0.995), (0.138, 1.06), (0.128, 1.08)],
        seg=48, mat=MAT_WHITE, bone="hips")
sphere("腰带结", (0, -0.136, 1.028), (0.038, 0.018, 0.036), MAT_WHITE, "hips")
cyl("垂带L", (-0.019, -0.137, 0.90), 0.015, 0.24, MAT_WHITE, "hips", scale=(1, 0.32, 1), rot=(0.05, 0, 0.08))
cyl("垂带R", (0.019, -0.137, 0.89), 0.015, 0.26, MAT_WHITE, "hips", scale=(1, 0.32, 1), rot=(0.05, 0, -0.08))

# 交领（深青两条在胸前交叉成 V）
box("交领左", (0.036, -0.122, 1.325), (0.024, 0.014, 0.225), MAT_ROBE2, "chest", rot=(0.10, 0.40, 0.0))
box("交领右", (-0.036, -0.127, 1.325), (0.024, 0.014, 0.225), MAT_ROBE2, "chest", rot=(0.10, -0.40, 0.0))
box("里领白", (0.0, -0.130, 1.36), (0.045, 0.010, 0.050), MAT_WHITE, "chest")

# 肩颈皮肤过渡
revolve("肩颈", [(0.068, 1.43), (0.056, 1.455), (0.044, 1.49)], seg=32, mat=MAT_SKIN, bone="neck")

# --- 脖子与头 ---
cyl("颈", (0, 0.004, 1.495), 0.040, 0.11, MAT_SKIN, "neck")
sphere("头", (0, 0, 1.625), (0.086, 0.096, 0.112), MAT_SKIN, "head", seg=36, rings=24)
sphere("下巴", (0, -0.034, 1.548), (0.049, 0.054, 0.048), MAT_SKIN, "head")
sphere("耳L", (0.086, 0.006, 1.612), (0.016, 0.020, 0.028), MAT_SKIN, "head")
sphere("耳R", (-0.086, 0.006, 1.612), (0.016, 0.020, 0.028), MAT_SKIN, "head")

# 五官
for sx, tag in ((1, "L"), (-1, "R")):
    sphere("眼白" + tag, (sx * 0.036, -0.0870, 1.622), (0.021, 0.008, 0.015), MAT_WHITE, "head")
    sphere("瞳" + tag, (sx * 0.036, -0.0935, 1.621), (0.0145, 0.007, 0.0155), MAT_EYE, "head")
    box("睫毛" + tag, (sx * 0.036, -0.0952, 1.6355), (0.042, 0.005, 0.0045), MAT_EYE, "head", rot=(0, sx * -0.06, 0.06 * sx))
    sphere("高光" + tag, (sx * 0.036 - 0.004, -0.0995, 1.625), (0.0038, 0.0028, 0.0038), MAT_WHITE, "head")
    box("眉" + tag, (sx * 0.038, -0.0945, 1.653), (0.036, 0.005, 0.0048), MAT_HAIR2, "head", rot=(0, sx * -0.10, 0.10 * sx))
sphere("鼻", (0, -0.099, 1.596), (0.009, 0.011, 0.015), MAT_SKIN, "head")
sphere("唇", (0, -0.091, 1.562), (0.018, 0.007, 0.007), MAT_LIP, "head")

# --- 头发（淡青长发）---
sphere("发帽", (0, 0.014, 1.645), (0.098, 0.104, 0.116), MAT_HAIR, "head", seg=36, rings=24)
# 前额刘海（低伏的一整片，不冒泡）
sphere("刘海L", (-0.034, -0.068, 1.696), (0.046, 0.030, 0.030), MAT_HAIR, "head", seg=28, rot=(0.10, 0, -0.18))
sphere("刘海R", (0.034, -0.068, 1.696), (0.046, 0.030, 0.030), MAT_HAIR, "head", seg=28, rot=(0.10, 0, 0.18))
sphere("发顶", (0, -0.010, 1.715), (0.090, 0.092, 0.052), MAT_HAIR, "head", seg=32, rings=20)
# 鬓发（垂到胸前的锥形长发束）
for sx, tag in ((1, "L"), (-1, "R")):
    revolve("鬓发" + tag, [(0.006, -0.46), (0.016, -0.32), (0.025, -0.12), (0.024, 0.0)],
            seg=18, mat=MAT_HAIR, bone="head", loc=(sx * 0.094, -0.026, 1.645), scale=(0.85, 0.70, 1.0))
# 后长发（垂到腰下，挂 hair 骨）
revolve("后长发", [(0.050, 0.80), (0.082, 0.96), (0.102, 1.25), (0.104, 1.48), (0.086, 1.66)],
        seg=40, mat=MAT_HAIR, bone="hair", loc=(0, 0.070, 0), scale=(1.12, 0.55, 1.0))
box("发带结", (0, 0.138, 1.475), (0.10, 0.028, 0.030), MAT_HAIR2, "hair")

# --- 手臂（广袖）---
for sx, tag in ((1, "L"), (-1, "R")):
    x = sx * 0.165
    sphere("肩" + tag, (x, 0, 1.392), (0.044, 0.048, 0.044), MAT_ROBE, "chest")
    revolve("上袖" + tag, [(0.060, -0.27), (0.064, 0.0)], seg=28, mat=MAT_ROBE, bone="upper_arm." + tag, loc=(x, 0, 1.40))
    revolve("下袖" + tag, [(0.098, -0.23), (0.064, 0.0)], seg=28, mat=MAT_ROBE, bone="forearm." + tag, loc=(x, 0, 1.13))
    revolve("袖口" + tag, [(0.100, -0.245), (0.100, -0.215)], seg=28, mat=MAT_ROBE2, bone="forearm." + tag, loc=(x, 0, 1.13))
    sphere("手" + tag, (x, -0.004, 0.845), (0.030, 0.040, 0.054), MAT_SKIN, "hand." + tag)

# --- 腿与白鞋 ---
for sx, tag in ((1, "L"), (-1, "R")):
    x = sx * 0.080
    cyl("大腿" + tag, (x, 0, 0.69), 0.052, 0.42, MAT_SKIN, "thigh." + tag)
    cyl("小腿" + tag, (x, 0, 0.30), 0.038, 0.40, MAT_SKIN, "shin." + tag)
    sphere("鞋" + tag, (x, -0.040, 0.050), (0.050, 0.112, 0.048), MAT_WHITE, "foot." + tag)
    sphere("鞋头" + tag, (x, -0.128, 0.042), (0.044, 0.048, 0.040), MAT_WHITE, "foot." + tag)

# ================= 骨架 =================
arm_data = bpy.data.armatures.new("DaoRigData")
arm = bpy.data.objects.new("DaoRig", arm_data)
scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode='EDIT')
eb = arm_data.edit_bones

def B(name, head, tail, parent=None, connect=False):
    b = eb.new(name)
    b.head = Vector(head); b.tail = Vector(tail)
    if parent:
        b.parent = eb[parent]; b.use_connect = connect
    return b

B("root", (0, 0, 0), (0, 0, 0.15))
B("hips", (0, 0, 0.95), (0, 0, 1.06), "root")
B("spine", (0, 0, 1.06), (0, 0, 1.28), "hips", True)
B("chest", (0, 0, 1.28), (0, 0, 1.44), "spine", True)
B("neck", (0, 0, 1.44), (0, 0, 1.52), "chest", True)
B("head", (0, 0, 1.52), (0, 0, 1.76), "neck", True)
B("hair", (0, 0.070, 1.50), (0, 0.080, 0.90), "head")
B("skirt", (0, 0, 1.00), (0, 0, 0.20), "hips")
for sx, tag in ((1, "L"), (-1, "R")):
    x = sx * 0.165
    B("upper_arm." + tag, (x, 0, 1.40), (x, 0, 1.13), "chest")
    B("forearm." + tag, (x, 0, 1.13), (x, 0, 0.90), "upper_arm." + tag, True)
    B("hand." + tag, (x, 0, 0.90), (x, 0, 0.79), "forearm." + tag, True)
    lx = sx * 0.080
    B("thigh." + tag, (lx, 0, 0.90), (lx, 0, 0.48), "hips")
    B("shin." + tag, (lx, 0, 0.48), (lx, 0, 0.10), "thigh." + tag, True)
    B("foot." + tag, (lx, 0, 0.10), (lx, -0.16, 0.04), "shin." + tag, True)
bpy.ops.object.mode_set(mode='OBJECT')

# 刚性绑定（手办分件：每部件 100% 绑到对应骨骼）
for ob, bone in PARTS:
    vg = ob.vertex_groups.new(name=bone)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new("Armature", 'ARMATURE')
    md.object = arm
    ob.parent = arm

# ================= 走路循环（24 帧 / 24fps）=================
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 24
for pb in arm.pose.bones:
    pb.rotation_mode = 'XYZ'

def key(bone, frame, rot=None, loc=None):
    pb = arm.pose.bones[bone]
    if rot is not None:
        pb.rotation_euler = rot
        pb.keyframe_insert("rotation_euler", frame=frame)
    if loc is not None:
        pb.location = loc
        pb.keyframe_insert("location", frame=frame)

SW = 0.27      # 大腿摆幅（rad），长裙下收小避免穿裙
KN = 0.95      # 摆动相膝盖最大弯曲
for f in (1, 7, 13, 19, 25):
    p = ((f - 1) / 24.0) % 1.0
    for tag, sh in (("L", 0.0), ("R", 0.5)):
        pp = (p + sh) % 1.0
        thigh = -SW * math.cos(2 * math.pi * pp)
        sw = max(0.0, math.sin(2 * math.pi * (pp - 0.50))) if pp >= 0.5 else 0.0
        knee = 0.08 + KN * sw ** 1.3
        key("thigh." + tag, f, rot=(thigh, 0, 0))
        key("shin." + tag, f, rot=(knee, 0, 0))
        key("foot." + tag, f, rot=(-0.22 * math.cos(2 * math.pi * pp), 0, 0))
    c = math.cos(2 * math.pi * p)
    key("upper_arm.L", f, rot=(0.36 * c, 0, 0.04))
    key("upper_arm.R", f, rot=(-0.36 * c, 0, -0.04))
    key("forearm.L", f, rot=(-0.26 + 0.12 * c, 0, 0))
    key("forearm.R", f, rot=(-0.26 - 0.12 * c, 0, 0))
    bob = -0.020 * math.cos(4 * math.pi * p)
    key("hips", f, rot=(0.02, 0.0, 0.045 * math.sin(2 * math.pi * p)), loc=(0, bob, 0))
    key("spine", f, rot=(0.03, 0.0, -0.055 * math.sin(2 * math.pi * p)))
    key("chest", f, rot=(0.02, 0.0, 0.03 * math.sin(2 * math.pi * p)))
    key("head", f, rot=(-0.03, 0.0, 0.035 * math.sin(2 * math.pi * p)))
    key("skirt", f, rot=(-0.050 * math.cos(2 * math.pi * p) + 0.015, 0.03 * math.sin(2 * math.pi * p), 0))
    key("hair", f, rot=(0.045 * math.sin(2 * math.pi * p - 0.6), 0, 0))

# ================= 场景：地面 / 灯光 / 相机 =================
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
bg.inputs[0].default_value = (0.70, 0.74, 0.79, 1)
bg.inputs[1].default_value = 0.35

# 地面
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
floor = bpy.context.object; floor.name = "地面"
floor.data.materials.append(MAT_FLOOR)

def light(name, loc, energy, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(lo)
    lo.location = loc
    d = Vector((0, 0, 1.05)) - Vector(loc)
    lo.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return lo

light("主光", (-2.2, -3.0, 3.2), 260, 3.0, (1.0, 0.96, 0.90))
light("辅光", (2.6, -2.4, 2.0), 95, 3.0, (0.88, 0.94, 1.0))
light("轮廓光", (0.6, 3.0, 3.0), 220, 2.0, (0.84, 0.94, 1.0))

cam_data = bpy.data.cameras.new("Cam")
cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam_data.lens = 70

def look_from(loc, target=(0, 0, 0.92)):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.image_settings.file_format = 'PNG'
scene.render.resolution_x = 640
scene.render.resolution_y = 960
scene.render.resolution_percentage = 100
try:
    scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print("LOOK_SKIP:", e)

def render_to(path, frame=None):
    if frame is not None:
        scene.frame_set(frame)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

# 静立四视图（REST 姿势）
arm_data.pose_position = 'REST'
look_from((0, -4.3, 1.05)); render_to(os.path.join(REN, "rest_front.png"))
look_from((3.1, -3.1, 1.25)); render_to(os.path.join(REN, "rest_34.png"))
look_from((4.3, 0, 1.05)); render_to(os.path.join(REN, "rest_side.png"))
look_from((0, 4.3, 1.05)); render_to(os.path.join(REN, "rest_back.png"))
# 走路循环四个关键帧
arm_data.pose_position = 'POSE'
look_from((2.9, -3.3, 1.20))
for f in (1, 7, 13, 19):
    render_to(os.path.join(REN, f"walk_{f:02d}.png"), frame=f)
# 正视角走路一帧
look_from((0, -4.3, 1.05))
render_to(os.path.join(REN, "walk_front_01.png"), frame=1)

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "青衫少女_练习.blend"))

# 导出 glTF（带骨骼与走路动画）
for ob in scene.objects:
    ob.select_set(ob in [x[0] for x in PARTS] or ob == arm)
bpy.context.view_layer.objects.active = arm
try:
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "青衫少女_走路.glb"),
                              export_format='GLB', use_selection=True,
                              export_animations=True, export_frame_range=True)
except Exception as e:
    print("GLTF_EXPORT_FAIL:", e)

print("DONE_BLENDER_PRACTICE")
