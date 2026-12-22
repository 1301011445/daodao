# 建筑练习·中式四角攒尖亭（Blender 4.5：曲线屋面放样 + Solidify + 垂脊放样管 + 宝顶 + 台基/柱/枋）
import bpy, bmesh, math, os, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
OUT = r"F:\Daodao\形象\Blender练习_20261222\亭子"
os.makedirs(OUT, exist_ok=True)
QUICK = "--quick" in sys.argv

def M(name, rgb, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    return m
MAT_STONE = M("石台基", (0.42, 0.43, 0.41), 0.85)
MAT_RED = M("朱漆", (0.34, 0.05, 0.04), 0.38)
MAT_TEAL = M("青绿彩画", (0.05, 0.27, 0.28), 0.45)
MAT_TILE = M("黛瓦", (0.05, 0.08, 0.12), 0.48)
MAT_RIDGE = M("屋脊", (0.07, 0.10, 0.13), 0.40)
MAT_GOLD = M("宝顶金", (0.78, 0.55, 0.18), 0.28, 0.85)
MAT_GROUND = M("地面", (0.47, 0.55, 0.44), 0.9)

def box(name, loc, size, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(mat)
    return o
def cyl(name, loc, r, h, mat, verts=32, r2=None):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc)
    o = bpy.context.object; o.name = name; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sph(name, loc, r, mat, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=r, location=loc)
    o = bpy.context.object; o.name = name; o.scale = scale; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---------- 台基与台阶 ----------
box("台基", (0, 0, 0.14), (4.9, 4.9, 0.28), MAT_STONE)
box("台基压边", (0, 0, 0.29), (5.04, 5.04, 0.06), M("压边石", (0.54, 0.54, 0.51), 0.8))
for k in range(3):
    box(f"台阶{k}", (0, -2.45 - 0.17 - 0.33 * k, 0.235 - 0.087 * k), (1.9, 0.36, 0.09 * (3 - k) + 0.0), MAT_STONE)

# ---------- 柱 / 柱础 / 枋 ----------
CX = 1.32; COL_TOP = 2.78; Z0 = 0.32
for sx in (1, -1):
    for sy in (1, -1):
        cyl("柱础", (sx * CX, sy * CX, Z0 + 0.06), 0.19, 0.12, MAT_STONE)
        cyl("朱柱", (sx * CX, sy * CX, (Z0 + COL_TOP) / 2 + 0.06), 0.105, COL_TOP - Z0 - 0.02, MAT_RED)
for s in (1, -1):
    box("额枋", (0, s * CX, COL_TOP - 0.02), (2 * CX + 0.2, 0.17, 0.22), MAT_RED)
    box("额枋", (s * CX, 0, COL_TOP - 0.02), (0.17, 2 * CX + 0.2, 0.22), MAT_RED)
    box("彩画带", (0, s * (CX + 0.075), COL_TOP - 0.02), (2 * CX - 0.1, 0.03, 0.11), MAT_TEAL)
    box("彩画带", (s * (CX + 0.075), 0, COL_TOP - 0.02), (0.03, 2 * CX - 0.1, 0.11), MAT_TEAL)
    box("雀替枋", (0, s * CX, 2.18), (2 * CX, 0.09, 0.09), MAT_RED)
    box("雀替枋", (s * CX, 0, 2.18), (0.09, 2 * CX, 0.09), MAT_RED)
# 挂落（柱间细条）
for s in (1, -1):
    for t in range(-3, 4):
        x = t * 0.30
        if abs(abs(x) - CX) > 0.15:
            box("挂落", (x, s * CX, 2.02), (0.035, 0.035, 0.26), MAT_RED)
            box("挂落", (s * CX, x, 2.02), (0.035, 0.035, 0.26), MAT_RED)
    box("挂落下边", (0, s * CX, 1.90), (2 * CX, 0.045, 0.045), MAT_RED)
    box("挂落下边", (s * CX, 0, 1.90), (0.045, 2 * CX, 0.045), MAT_RED)
# 坐凳栏杆（美人靠简化：坐板 + 靠背斜条）
for s in (1, -1):
    box("坐板", (0, s * CX, 0.74), (2 * CX, 0.26, 0.05), MAT_RED)
    box("坐板", (s * CX, 0, 0.74), (0.26, 2 * CX, 0.05), MAT_RED)
    for t in (-0.8, -0.4, 0, 0.4, 0.8):
        box("靠背条", (t, s * (CX + 0.12), 0.95), (0.03, 0.03, 0.42), MAT_RED, rot=(s * 0.22, 0, 0))
        box("靠背条", (s * (CX + 0.12), t, 0.95), (0.03, 0.03, 0.42), MAT_RED, rot=(0, -s * 0.22, 0))
    box("靠背扶手", (0, s * (CX + 0.165), 1.155), (2 * CX, 0.05, 0.05), MAT_RED)
    box("靠背扶手", (s * (CX + 0.165), 0, 1.155), (0.05, 2 * CX, 0.05), MAT_RED)

# ---------- 攒尖屋面：曲线放样 ----------
A = 2.55            # 檐口半宽
S_TOP = 0.05        # 顶部半宽
Z_EAVE = 2.86
H = 1.62
LIFT = 0.62         # 翼角起翘
N = 20              # 每边段数
M_RINGS = 14
def ring_pt(u_side, k, t):
    s = A * (1 - t) + S_TOP * t
    u = -1 + 2 * k / N
    if u_side == 0: x, y = s, s * u
    elif u_side == 1: x, y = -s * u, s
    elif u_side == 2: x, y = -s, -s * u
    else: x, y = s * u, -s
    c = (abs(x * y) / (s * s)) if s > 0 else 0     # 角部权重 0~1
    z = Z_EAVE + H * (t ** 1.75) + LIFT * ((1 - t) ** 2.2) * (c ** 2.0)
    out = 1 + 0.085 * ((1 - t) ** 2.0) * (c ** 2.5)  # 角部向外探出
    return Vector((x * out, y * out, z))
bm = bmesh.new()
rings = []
for r in range(M_RINGS + 1):
    t = r / M_RINGS
    ring = []
    for side in range(4):
        for k in range(N):
            ring.append(bm.verts.new(ring_pt(side, k, t)))
    rings.append(ring)
P = 4 * N
for r in range(M_RINGS):
    for j in range(P):
        bm.faces.new((rings[r][j], rings[r][(j + 1) % P], rings[r + 1][(j + 1) % P], rings[r + 1][j]))
apex = bm.verts.new((0, 0, Z_EAVE + H + 0.04))
for j in range(P):
    bm.faces.new((rings[-1][j], rings[-1][(j + 1) % P], apex))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("屋面"); bm.to_mesh(me); bm.free(); me.update()
roof = bpy.data.objects.new("攒尖屋面", me); scene.collection.objects.link(roof)
me.materials.append(MAT_TILE)
for p in me.polygons: p.use_smooth = True
bpy.context.view_layer.objects.active = roof; roof.select_set(True)
sol = roof.modifiers.new("厚度", 'SOLIDIFY'); sol.thickness = 0.075; sol.offset = -1
bpy.ops.object.modifier_apply(modifier="厚度")

# ---------- 垂脊（沿四条对角线放样变径管） ----------
def catmull(pts, rads, sub=5):
    Pn = [Vector(p) for p in pts]; Rn = [float(r) for r in rads]
    oP, oR = [], []; n = len(Pn)
    for i in range(n - 1):
        p0 = Pn[max(i - 1, 0)]; p1 = Pn[i]; p2 = Pn[i + 1]; p3 = Pn[min(i + 2, n - 1)]
        for k in range(sub):
            t = k / sub
            oP.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
            oR.append(Rn[i] * (1 - t) + Rn[i + 1] * t)
    oP.append(Pn[-1]); oR.append(Rn[-1]); return oP, oR

def tube_join(name, branches, mat, seg=9, sub=5):
    bm2 = bmesh.new()
    for pts, rads in branches:
        Pn, Rn = catmull([q[0] for q in pts], [q[1] for q in pts], sub)
        prev_n = None; rr = []
        for i, p in enumerate(Pn):
            tan = (Pn[min(i + 1, len(Pn) - 1)] - Pn[max(i - 1, 0)]).normalized()
            if prev_n is None:
                a = Vector((0, 0, 1)) if abs(tan.z) < 0.9 else Vector((1, 0, 0))
                nn = tan.cross(a).normalized()
            else:
                nn = (prev_n - tan * prev_n.dot(tan)).normalized()
            prev_n = nn; bb = tan.cross(nn).normalized()
            ring = [bm2.verts.new(p + (nn * math.cos(2 * math.pi * k / seg) + bb * math.sin(2 * math.pi * k / seg)) * max(Rn[i], 0.001)) for k in range(seg)]
            rr.append(ring)
        for i in range(len(rr) - 1):
            for k in range(seg):
                bm2.faces.new((rr[i][k], rr[i][(k + 1) % seg], rr[i + 1][(k + 1) % seg], rr[i + 1][k]))
        bm2.faces.new(rr[0][::-1]); bm2.faces.new(rr[-1])
    bmesh.ops.recalc_face_normals(bm2, faces=bm2.faces)
    m2 = bpy.data.meshes.new(name); bm2.to_mesh(m2); bm2.free(); m2.update()
    o = bpy.data.objects.new(name, m2); scene.collection.objects.link(o); m2.materials.append(mat)
    for p in m2.polygons: p.use_smooth = True
    print("TUBE_OK", name, len(m2.vertices)); return o

def corner_pt(sx, sy, t, extra_out=1.0, extra_z=0.0):
    s = A * (1 - t) + S_TOP * t
    c = 1.0
    z = Z_EAVE + H * (t ** 1.75) + LIFT * ((1 - t) ** 2.2) + extra_z
    out = (1 + 0.085 * ((1 - t) ** 2.0)) * extra_out
    return (sx * s * out, sy * s * out, z)
branches = []
for sx in (1, -1):
    for sy in (1, -1):
        pts = [(corner_pt(sx, sy, t), 0.075 * (1 - t) + 0.058 * t) for t in (0.02, 0.15, 0.32, 0.5, 0.68, 0.84, 0.95)]
        # 翘角：向外上方挑出
        pts += [(corner_pt(sx, sy, 1.0, extra_out=1.10, extra_z=0.10), 0.05), (corner_pt(sx, sy, 1.0, extra_out=1.17, extra_z=0.24), 0.024)]
        branches.append((pts, None))
tube_join("垂脊", branches, MAT_RIDGE)

# ---------- 筒瓦垄（沿屋坡等距放样的细管，共 4 面 × 9 垄） ----------
rib_branches = []
for side in range(4):
    for k in range(2, N - 1, 2):
        pts = []
        for t in (0.035, 0.12, 0.24, 0.38, 0.52, 0.66, 0.80, 0.92, 0.985):
            p = ring_pt(side, k, t)
            pts.append(((p.x, p.y, p.z + 0.018), 0.036))
        rib_branches.append((pts, None))
tube_join("筒瓦垄", rib_branches, MAT_TILE, seg=7, sub=3)

# ---------- 宝顶（须弥座 + 葫芦珠 + 尖刹） ----------
ZT = Z_EAVE + H + 0.02
cyl("宝顶座", (0, 0, ZT + 0.06), 0.36, 0.16, MAT_RIDGE, r2=0.30)
cyl("宝顶颈", (0, 0, ZT + 0.18), 0.20, 0.10, MAT_GOLD)
sph("宝顶珠", (0, 0, ZT + 0.36), 0.22, MAT_GOLD, scale=(1, 1, 1.08))
sph("宝顶小珠", (0, 0, ZT + 0.62), 0.125, MAT_GOLD)
cyl("刹尖", (0, 0, ZT + 0.92), 0.075, 0.50, MAT_GOLD, r2=0.012)
sph("刹尖珠", (0, 0, ZT + 1.19), 0.035, MAT_GOLD)

# ---------- 场景 ----------
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.62, 0.72, 0.84, 1); bg.inputs[1].default_value = 0.55
box("地面", (0, 0, -0.02), (40, 40, 0.04), MAT_GROUND)
def light(name, loc, energy, size, color=(1, 1, 1), target=(0, 0, 2.0)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light("太阳主光", (-5.0, -7.0, 9.0), 1800, 4.0, (1.0, 0.95, 0.86), (0, 0, 1.5))
light("辅光", (7.0, -5.0, 4.5), 450, 5.0, (0.85, 0.92, 1.0))
light("轮廓光", (2.0, 8.0, 6.0), 700, 3.5, (0.82, 0.92, 1.0))
cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
def look_from(loc, target):
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = 14 if QUICK else 32; scene.cycles.use_denoising = True
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)
views = [("34", (6.8, -8.6, 4.0), (0, 0, 2.35), 40, 800, 800),
         ("front", (0.0, -11.5, 2.6), (0, 0, 2.35), 42, 720, 800),
         ("roof", (4.2, -5.2, 5.6), (0, 0, 4.1), 62, 800, 640),
         ("detail", (2.6, -3.6, 1.7), (0.6, -0.9, 2.4), 55, 800, 640)]
for tag, loc, tgt, lens, rx, ry in views:
    cam_data.lens = lens; look_from(loc, tgt)
    scene.render.resolution_x = rx; scene.render.resolution_y = ry
    scene.render.filepath = os.path.join(OUT, f"{'q_' if QUICK else ''}ting_{tag}.png"); bpy.ops.render.render(write_still=True)
if not QUICK:
    try:
        bpy.ops.object.select_all(action='SELECT')
        glb = os.path.join(OUT, "攒尖亭.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
        print("GLB", round(os.path.getsize(glb) / 1024), "KB")
    except Exception as e: print("GLB_ERR", repr(e))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "攒尖亭.blend"))
print("DONE_TING")