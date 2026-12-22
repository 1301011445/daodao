# 灵兽·梅花鹿（Blender 4.5 专业基础网格法：顶点骨架 + Skin 蒙皮修改器 + 细分曲面 + 表面射线贴合斑点）
# 面向《万象世界》坐骑/灵兽，输出多视图 + GLB
import bpy, bmesh, math, os, sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
OUT = r"F:\Daodao\形象\Blender练习_20261222\灵兽鹿"
os.makedirs(OUT, exist_ok=True)
QUICK = "--quick" in sys.argv

def M(name, rgb, rough=0.6, metal=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    try: b.inputs["Coat Weight"].default_value = coat
    except Exception: pass
    return m

MAT_FUR = M("鹿毛", (0.46, 0.25, 0.10), 0.70)
MAT_BELLY = M("腹部浅毛", (0.88, 0.80, 0.66), 0.75)
MAT_SPOT = M("梅花斑", (0.90, 0.84, 0.70), 0.70)
MAT_HORN = M("鹿角", (0.74, 0.64, 0.46), 0.48)
MAT_HOOF = M("蹄", (0.09, 0.08, 0.07), 0.42)
MAT_EYE = M("眼", (0.03, 0.02, 0.02), 0.08, coat=0.6)
MAT_NOSE = M("鼻", (0.10, 0.07, 0.06), 0.35)

def make_skin(name, verts, radii, edges, root, mat, subsurf=2, branch_smooth=0.25):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    me.update()
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    sk = ob.modifiers.new("Skin", 'SKIN')
    sk.branch_smoothing = branch_smooth
    sk.use_smooth_shade = True
    layer = me.skin_vertices[0].data
    for i, r in enumerate(radii):
        layer[i].radius = (r, r) if isinstance(r, (int, float)) else r
    layer[root].use_root = True
    if subsurf > 0:
        ss = ob.modifiers.new("Subsurf", 'SUBSURF'); ss.levels = subsurf; ss.render_levels = subsurf
    me.materials.append(mat)
    bpy.ops.object.modifier_apply(modifier="Skin")
    if subsurf > 0:
        bpy.ops.object.modifier_apply(modifier="Subsurf")
    for p in ob.data.polygons: p.use_smooth = True
    print("SKIN_OK", name, len(ob.data.vertices), "verts", len(ob.data.polygons), "faces")
    return ob

# ================= 1. 鹿身（顶点骨架 → Skin → Subsurf） =================
# 坐标：面朝 -Y，+Z 向上，+X 为鹿自身左侧；体高（背）≈0.97m，含角≈1.7m
V = []   # (x,y,z)
R = []
def add(p, r):
    V.append(p); R.append(r); return len(V) - 1
i_rump  = add((0.0,  0.44, 0.80), 0.140)
i_mid   = add((0.0,  0.12, 0.82), 0.150)
i_chest = add((0.0, -0.20, 0.82), 0.165)
i_cf    = add((0.0, -0.37, 0.86), 0.125)
i_n1    = add((0.0, -0.49, 1.00), 0.082)
i_n2    = add((0.0, -0.54, 1.13), 0.066)
i_hb    = add((0.0, -0.59, 1.235), 0.070)
i_skull = add((0.0, -0.655, 1.27), 0.086)
i_muz   = add((0.0, -0.765, 1.225), 0.050)
i_nose  = add((0.0, -0.845, 1.207), 0.031)
i_earL0 = add((0.055, -0.615, 1.325), 0.034)
i_earL1 = add((0.180, -0.560, 1.475), (0.055, 0.016))
i_earR0 = add((-0.055, -0.615, 1.325), 0.034)
i_earR1 = add((-0.180, -0.560, 1.475), (0.055, 0.016))
i_tail  = add((0.0, 0.545, 0.735), 0.034)
legs = {}
for tag, sx in (("L", 1.0), ("R", -1.0)):
    fh = add((sx * 0.078, -0.28, 0.64), 0.072)
    fk = add((sx * 0.086, -0.29, 0.40), 0.036)
    ff = add((sx * 0.086, -0.286, 0.125), 0.027)
    fho = add((sx * 0.086, -0.296, 0.035), 0.041)
    bh = add((sx * 0.088, 0.40, 0.70), 0.088)
    bk = add((sx * 0.092, 0.475, 0.43), 0.040)
    bf = add((sx * 0.092, 0.42, 0.15), 0.027)
    bho = add((sx * 0.092, 0.402, 0.035), 0.041)
    legs[tag] = (fh, fk, ff, fho, bh, bk, bf, bho)

E = [(i_rump, i_mid), (i_mid, i_chest), (i_chest, i_cf), (i_cf, i_n1), (i_n1, i_n2), (i_n2, i_hb), (i_hb, i_skull), (i_skull, i_muz), (i_muz, i_nose),
     (i_skull, i_earL0), (i_earL0, i_earL1), (i_skull, i_earR0), (i_earR0, i_earR1), (i_rump, i_tail)]
for tag in ("L", "R"):
    fh, fk, ff, fho, bh, bk, bf, bho = legs[tag]
    E += [(i_chest, fh), (fh, fk), (fk, ff), (ff, fho)]
    E += [(i_rump, bh), (bh, bk), (bk, bf), (bf, bho)]
deer = make_skin("灵鹿_身", V, R, E, i_mid, MAT_FUR, subsurf=2, branch_smooth=0.35)

# ================= 2. 鹿角（Catmull-Rom 曲线 + 变径管放样 Loft 成带锥度的角枝） =================
import bmesh
def catmull(pts, rads, sub=6):
    P=[Vector(p) for p in pts]; R=[float(r) for r in rads]
    outP, outR = [], []
    n=len(P)
    for i in range(n-1):
        p0=P[max(i-1,0)]; p1=P[i]; p2=P[i+1]; p3=P[min(i+2,n-1)]
        for k in range(sub):
            t=k/sub
            outP.append(0.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
            outR.append(R[i]*(1-t)+R[i+1]*t)
    outP.append(P[-1]); outR.append(R[-1])
    return outP, outR

def tube_join(name, branches, mat, seg=10, sub=6):
    bm = bmesh.new()
    for pts, rads in branches:
        P, R = catmull([q[0] for q in pts], [q[1] for q in pts], sub)
        rings=[]; prev_n=None
        for i, p in enumerate(P):
            tan = (P[min(i+1,len(P)-1)] - P[max(i-1,0)]).normalized()
            if prev_n is None:
                a = Vector((1,0,0)) if abs(tan.x) < 0.9 else Vector((0,1,0))
                n = tan.cross(a).normalized()
            else:
                n = (prev_n - tan * prev_n.dot(tan)).normalized()
            prev_n = n; b = tan.cross(n).normalized()
            r = max(R[i], 0.0012)
            ring=[bm.verts.new(p + (n*math.cos(2*math.pi*k/seg) + b*math.sin(2*math.pi*k/seg))*r) for k in range(seg)]
            rings.append(ring)
        for i in range(len(rings)-1):
            for k in range(seg):
                a,b_,c,d = rings[i][k], rings[i][(k+1)%seg], rings[i+1][(k+1)%seg], rings[i+1][k]
                bm.faces.new((a,b_,c,d))
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.update()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    print("TUBE_OK", name, len(me.vertices), "verts")
    return ob

branches = []
for sx in (1.0, -1.0):
    main = [((sx*0.040,-0.620,1.305),0.024), ((sx*0.070,-0.598,1.415),0.019), ((sx*0.102,-0.552,1.53),0.014), ((sx*0.128,-0.498,1.63),0.008), ((sx*0.140,-0.455,1.70),0.0025)]
    tine1 = [((sx*0.070,-0.600,1.415),0.013), ((sx*0.100,-0.652,1.445),0.011), ((sx*0.135,-0.676,1.545),0.006), ((sx*0.150,-0.680,1.615),0.002)]
    tine2 = [((sx*0.102,-0.552,1.530),0.011), ((sx*0.152,-0.586,1.560),0.009), ((sx*0.182,-0.600,1.645),0.005), ((sx*0.192,-0.600,1.700),0.002)]
    branches += [(main[0:2], None), (main, None), (tine1, None), (tine2, None)]
antlers = tube_join("灵鹿_角", branches, MAT_HORN)

# ================= 3. 细节：眼、鼻、蹄、尾尖、腹部浅毛、梅花斑 =================
def ell(name, loc, scale, mat, rot=(0, 0, 0), seg=16, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc, rotation=rot)
    ob = bpy.context.object; ob.name = name; ob.scale = scale
    ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

details = []
for sx in (1.0, -1.0):
    details.append(ell("眼", (sx * 0.064, -0.688, 1.298), (0.016, 0.018, 0.019), MAT_EYE))
    details.append(ell("蹄_F", (sx * 0.086, -0.296, 0.038), (0.046, 0.055, 0.046), MAT_HOOF, seg=14, rings=10))
    details.append(ell("蹄_B", (sx * 0.092, 0.402, 0.038), (0.046, 0.055, 0.046), MAT_HOOF, seg=14, rings=10))
details.append(ell("鼻", (0.0, -0.855, 1.209), (0.026, 0.021, 0.021), MAT_NOSE))
details.append(ell("尾尖", (0.0, 0.558, 0.722), (0.024, 0.030, 0.032), MAT_BELLY))

# 腹部浅毛：贴合身体表面的一片薄椭球（射线打点）
dg = bpy.context.evaluated_depsgraph_get()
def surface_hit(origin, direction):
    ok, loc, nor, idx, obj, mat = scene.ray_cast(dg, Vector(origin), Vector(direction))
    return (loc, nor) if ok else (None, None)

belly_pts = []
for fy in (-0.30, -0.16, -0.02, 0.12, 0.26):
    loc, nor = surface_hit((0.0, fy, 0.40), (0, 0, 1))  # 从下往上打，命中腹部
    if loc: belly_pts.append((loc, nor))
# 腹部贴片已移除（射线打的椭球外凸不自然）

# 梅花斑：从两侧往身体里打射线，在命中面贴扁椭球
spots = 0
grid = [(-0.30, 0.90), (-0.14, 0.96), (0.02, 0.97), (0.18, 0.95), (0.32, 0.88),
        (-0.22, 0.80), (-0.06, 0.85), (0.10, 0.84), (0.24, 0.80)]
for sx in (1.0, -1.0):
    for k, (fy, fz) in enumerate(grid):
        loc, nor = surface_hit((sx * 0.6, fy, fz), (-sx, 0, 0))
        if not loc: continue
        px = loc.x + nor.x * 0.004; py = loc.y; pz = loc.z
        ob = ell(f"斑_{'L' if sx > 0 else 'R'}{k}", (px, py, pz), (0.008, 0.030, 0.024), MAT_SPOT, seg=12, rings=8)
        details.append(ob); spots += 1
print("SPOTS", spots, "DETAILS", len(details))

# ================= 4. 场景/灯光/渲染 =================
world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes.get("Background"); bg.inputs[0].default_value = (0.70, 0.75, 0.80, 1); bg.inputs[1].default_value = 0.40
bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 0, 0))
fl = bpy.context.object; fl.data.materials.append(M("地面", (0.58, 0.63, 0.56), 0.9))
def light(name, loc, energy, size, color=(1, 1, 1), target=(0, 0, 0.9)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); scene.collection.objects.link(lo); lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light("主光", (-2.4, -3.0, 3.4), 260, 3.5, (1.0, 0.96, 0.90))
light("辅光", (3.0, -2.0, 1.8), 70, 3.0, (0.88, 0.94, 1.0))
light("轮廓光", (1.0, 3.2, 3.0), 200, 2.5, (0.85, 0.94, 1.0))

cam_data = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_data)
scene.collection.objects.link(cam); scene.camera = cam
def look_from(loc, target):
    cam.location = loc; cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'
scene.cycles.samples = 14 if QUICK else 28; scene.cycles.use_denoising = True
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)

views = [("34", (2.9, -3.3, 1.35), (0, -0.05, 0.95), 55, 720, 720),
         ("side", (4.2, 0.02, 1.05), (0, -0.05, 0.92), 60, 760, 640),
         ("front", (0.0, -4.0, 1.05), (0, 0, 0.92), 60, 640, 720),
         ("face", (0.75, -1.85, 1.42), (0, -0.62, 1.28), 85, 720, 640)]
for tag, loc, tgt, lens, rx, ry in views:
    cam_data.lens = lens; look_from(loc, tgt)
    scene.render.resolution_x = rx; scene.render.resolution_y = ry
    scene.render.filepath = os.path.join(OUT, f"{'q_' if QUICK else ''}deer_{tag}.png"); bpy.ops.render.render(write_still=True)

if not QUICK:
    try:
        bpy.ops.object.select_all(action='DESELECT')
        for o in bpy.data.objects:
            if o.name.startswith("灵鹿") or o.name.startswith("眼") or o.name.startswith("蹄") or o.name.startswith("鼻") or o.name.startswith("尾") or o.name.startswith("腹") or o.name.startswith("斑"):
                o.select_set(True)
        bpy.context.view_layer.objects.active = deer
        glb = os.path.join(OUT, "灵鹿_梅花鹿.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
        print("GLB", os.path.exists(glb), round(os.path.getsize(glb) / 1024) if os.path.exists(glb) else 0, "KB")
    except Exception as e:
        print("GLB_ERR", repr(e))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "灵鹿_梅花鹿.blend"))
print("DONE_DEER")
