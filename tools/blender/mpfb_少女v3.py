# MPFB 人体 + 程序化衣装/发型练习 v3（青衫少女）
import bpy, bmesh, math, os, addon_utils
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService

OUT = r"F:\Daodao\形象\Blender练习_20261222\mpfb_v3"
os.makedirs(OUT, exist_ok=True)
scene = bpy.context.scene

def M(name, rgb, rough=0.5, metal=0.0, sss=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss > 0:
        try:
            b.inputs["Subsurface Weight"].default_value = sss
            b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
        except Exception as e: print("SSS_SKIP", e)
    return m

MAT_SKIN = M("皮肤", (0.86, 0.64, 0.52), 0.42, sss=0.08)
MAT_HAIR = M("淡青长发", (0.33, 0.66, 0.74), 0.30, metal=0.08)
MAT_ROBE = M("浅青长裙", (0.50, 0.79, 0.82), 0.50)
MAT_ROBE_D = M("深青领边", (0.17, 0.44, 0.52), 0.46)
MAT_WHITE = M("白腰带/白鞋", (0.93, 0.94, 0.95), 0.38)
MAT_EYE = M("瞳", (0.06, 0.08, 0.13), 0.15)
MAT_WHITE_EYE = M("眼白", (0.94, 0.94, 0.93), 0.25)

# ---------- 1. 生成女性人体 ----------
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 0.0, "age": 0.45, "muscle": 0.40, "weight": 0.44, "proportions": 0.68,
              "height": 0.70, "cupsize": 0.42, "firmness": 0.6})
macro["race"] = {"asian": 1.0, "caucasian": 0.0, "african": 0.0}
body = HumanService.create_human(True, True, True, True, 0.1, macro)
body.name = "DaoGirl_Body"
print("BODY", len(body.data.vertices), round(max((body.matrix_world @ v.co).z for v in body.data.vertices), 3))

def vg_index(obj, name):
    g = obj.vertex_groups.get(name)
    return g.index if g else -1

def keep_only_vgroup_faces(obj, group_name):
    """复制 obj 的网格，只保留完全属于指定顶点组的面"""
    me = obj.data.copy()
    ob = bpy.data.objects.new(obj.name + "_" + group_name, me)
    scene.collection.objects.link(ob)
    gi = vg_index(obj, group_name)
    if gi < 0:
        print("NO_GROUP", group_name); return ob
    ok = set()
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi and g.weight > 0.5:
                ok.add(v.index); break
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    dele = [v for v in bm.verts if v.index not in ok]
    bmesh.ops.delete(bm, geom=dele, context='VERTS')
    bm.to_mesh(me); bm.free()
    return ob

# ---------- 2. 头发：从 helper-hair 取头皮+长发助手几何 ----------
hair = keep_only_vgroup_faces(body, "helper-hair")
hair.name = "DaoGirl_Hair"
# 只保留 z 在头顶以上的头皮部分 + 另做后长发，避免助手几何怪异
me = hair.data
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
# 先看整体范围
zs = [v.co.z for v in bm.verts]
print("HAIR helper z range", round(min(zs), 3), round(max(zs), 3), "verts", len(bm.verts))
# 全部保留，沿法线外扩 0.012
for v in bm.verts:
    v.co += v.normal * 0.014
bm.to_mesh(me); bm.free()
me.materials.clear(); me.materials.append(MAT_HAIR)
for p in me.polygons: p.use_smooth = True

# ---------- 3. 衣服：复制身体网格裁剪 + 法线外扩成广袖长裙 ----------
BODY_GI = vg_index(body, 'body')
body_ok = set(v.index for v in body.data.vertices if any(g.group == BODY_GI and g.weight > 0.5 for g in v.groups))
cloth = body.copy(); cloth.data = body.data.copy(); cloth.name = 'DaoGirl_Robe'
scene.collection.objects.link(cloth)
me = cloth.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in body_ok], context='VERTS')
bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if (
    f.calc_center_median().z > 1.385 or f.calc_center_median().z < 0.075 or abs(f.calc_center_median().x) > 0.375)], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.normal_update()
for v in bm.verts:
    z = v.co.z; ax = abs(v.co.x)
    off = 0.014
    if z < 0.98:
        off += (0.98 - z) * 0.22          # 长裙 A 字下摆
    if ax > 0.20:
        off += (ax - 0.20) * 0.55          # 广袖袖口外扩
    if z > 1.30 and ax < 0.16:
        off += 0.006                       # 上胸略宽松
    v.co += v.normal * off
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(me); bm.free()
me.materials.clear(); me.materials.append(MAT_ROBE)
for p in me.polygons: p.use_smooth = True
ss = cloth.modifiers.new("Subdiv", 'SUBSURF'); ss.levels = 0; ss.render_levels = 1
print("ROBE verts", len(me.vertices), "polys", len(me.polygons))

# 腰带：取腰段面片外扩
sash = body.copy(); sash.data = body.data.copy(); sash.name = "DaoGirl_Sash"
scene.collection.objects.link(sash)
me = sash.data
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in body_ok], context='VERTS')
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (0.975 <= f.calc_center_median().z <= 1.055)], context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
bm.normal_update()
sash_front_y = 0.0
for v in bm.verts:
    v.co += v.normal * 0.030
    if abs(v.co.z - 1.015) < 0.04 and abs(v.co.x) < 0.05:
        sash_front_y = min(sash_front_y, v.co.y)
bm.to_mesh(me); bm.free()
me.materials.clear(); me.materials.append(MAT_WHITE)
for p in me.polygons: p.use_smooth = True
print("SASH front y", round(sash_front_y, 3))

# ---------- 4. 眼睛、眉、睫、口（专业人体五官补全）----------
def sphere(name, loc, scale, mat, parent_rig=None, rot=(0, 0, 0), seg=20, rings=14):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name; ob.scale = scale
    ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

def box(name, loc, scale, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name; ob.scale = scale
    ob.data.materials.append(mat)
    return ob

EYE_L = Vector((0.031, -0.125, 1.546)); EYE_R = Vector((-0.031, -0.125, 1.546))
extras = []
for sx, E, tag in ((1, EYE_L, "L"), (-1, EYE_R, "R")):
    extras.append(sphere("眼白" + tag, (E.x, E.y - 0.008, E.z), (0.014, 0.008, 0.0105), MAT_WHITE_EYE))
    extras.append(sphere("瞳" + tag, (E.x, E.y - 0.0135, E.z), (0.0072, 0.004, 0.0072), MAT_EYE))
    extras.append(sphere("高光" + tag, (E.x - 0.0025, E.y - 0.017, E.z + 0.0028), (0.0022, 0.0016, 0.0022), MAT_WHITE_EYE))
    extras.append(box("睫毛" + tag, (E.x, E.y - 0.012, E.z + 0.0105), (0.032, 0.004, 0.0032), MAT_EYE, rot=(0, sx * -0.10, sx * 0.08)))
    extras.append(box("眉" + tag, (E.x, E.y - 0.006, E.z + 0.030), (0.034, 0.004, 0.0036), MAT_HAIR, rot=(0, sx * -0.12, sx * 0.10)))
print("EXTRAS", len(extras))

# ---------- 5. 鞋：取脚部顶点范围生成白鞋 ----------
vs = [(body.matrix_world @ v.co) for v in body.data.vertices if (body.matrix_world @ v.co).z < 0.085]
if vs:
    cx = sum(p.x for p in vs) / len(vs); cy = sum(p.y for p in vs) / len(vs)
    hx = max(p.x for p in vs) - min(p.x for p in vs); hy = max(p.y for p in vs) - min(p.y for p in vs)
    print("FEET bbox x", round(min(p.x for p in vs), 3), round(max(p.x for p in vs), 3), "y", round(min(p.y for p in vs), 3), round(max(p.y for p in vs), 3))
shoes = []
for sx, tag in ((1, "L"), (-1, "R")):
    pts = [p for p in vs if p.x * sx > 0]
    if pts:
        c = sum(pts, Vector()) / len(pts)
        sxz = max(p.x for p in pts) - min(p.x for p in pts)
        syz = max(p.y for p in pts) - min(p.y for p in pts)
        shoes.append(sphere("鞋" + tag, (c.x, c.y - 0.01, 0.045), (sxz * 0.55 + 0.012, syz * 0.55 + 0.02, 0.048), MAT_WHITE))

# ---------- 6. 骨架绑定 ----------
HumanService.add_builtin_rig(body, "default")
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
print("RIG", rig.name)
# 人体材质
body.data.materials.clear(); body.data.materials.append(MAT_SKIN)
for p in body.data.polygons: p.use_smooth = True

print("BONES", [b.name for b in rig.data.bones])
def bind_to_rig(ob, bone=None):
    if not ob.vertex_groups:
        name = bone or "head"
        if name not in rig.data.bones:
            cands = [b.name for b in rig.data.bones if "head" in b.name.lower()]
            name = cands[0] if cands else rig.data.bones[0].name
        vg = ob.vertex_groups.new(name=name)
        vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    md = ob.modifiers.new("Armature", 'ARMATURE'); md.object = rig
    ob.parent = rig

for ob in (cloth, sash, hair):
    bind_to_rig(ob)
# 眼睛/眉毛：刚性绑 head 骨；鞋：绑 foot 骨
for ob in extras:
    bind_to_rig(ob, "head")
for ob in shoes:
    tag = ob.name[-1]
    cand = [b.name for b in rig.data.bones if "foot" in b.name.lower() and b.name.endswith("." + tag)]
    bind_to_rig(ob, cand[0] if cand else None)

# ---------- 7. 场景 ----------
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.70, 0.74, 0.79, 1); bg.inputs[1].default_value = 0.35
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, 0))
fl = bpy.context.object; fl.data.materials.append(M("地面", (0.62, 0.65, 0.69), 0.85))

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

scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 24; scene.cycles.use_denoising = True
scene.render.resolution_x = 640; scene.render.resolution_y = 960
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)

for tag, loc in (("front", (0, -4.2, 1.0)), ("34", (2.7, -3.2, 1.2)), ("side", (4.2, 0, 1.0)), ("back", (0, 4.2, 1.0))):
    look_from(loc); scene.render.filepath = os.path.join(OUT, f"v3_{tag}.png"); bpy.ops.render.render(write_still=True)
cam_data.lens = 115; look_from((0.45, -1.9, 1.60), target=(0, 0, 1.55))
scene.render.resolution_x = 720; scene.render.resolution_y = 720
scene.render.filepath = os.path.join(OUT, "v3_face.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "青衫少女_mpfb.blend"))
print("DONE_MPFB_V3")

