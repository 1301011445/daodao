# 程序版本：v1.0 | 2026-12-31 | 少年 v7 皮肤材质写实升级：仅调整皮肤 PBR（毛孔/粗糙度/清漆/明暗对比/血色/次表面散射），模型/骨架/服装/灯光/机位不变；产出 v7 blend/glb/多角度+面部特写+对比图
# 用法：blender.exe -b --python mpfb_少年v7皮肤.py -- [--test]
import bpy, os, sys, time, json, shutil

V6_DIR = r"F:\Daodao\形象\少年v6_20261231"
OUT = r"F:\Daodao\形象\少年v7_20261231"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TEST = "--test" in argv
TESTFACE = "--testface" in argv
if TEST or TESTFACE:
    OUT = r"F:\Daodao\_tmp\v7_test"
os.makedirs(OUT, exist_ok=True)
if not (TEST or TESTFACE):
    src_tex = os.path.join(V6_DIR, "tex"); dst_tex = os.path.join(OUT, "tex")
    if os.path.isdir(src_tex) and not os.path.isdir(dst_tex):
        shutil.copytree(src_tex, dst_tex)
    # 相对路径 tex 在 v7 目录可解析
bpy.ops.wm.open_mainfile(filepath=os.path.join(V6_DIR, "白衫少年_v6.blend"))
scene = bpy.context.scene

SKIN_TARGET = {
    "Pore scale": 1300.0,
    "Pore detail": 4.0,
    "Pore distortion": 0.70,
    "Pore strength": 0.68,
    "Roughness": 0.55,
    "Clearcoat": 0.02,
    "Clearcoat Roughness": 0.45,
    "Brightness": -0.020,
    "Contrast": 0.10,
    "colorMixInStrength": 0.052,
    "SSS strength": 0.30,
    "SSS radius scale": 0.12,
}
PARAMS = {"v6": {}, "v7": {}, "note": "皮肤材质组节点参数：毛孔更清晰、降低塑料清漆高光、略降亮度并加对比与血色、增强次表面散射"}
for mname in ("DaoBoy_Body.body", "DaoBoy_Body.ears"):
    m = bpy.data.materials.get(mname)
    if not m:
        print("MAT_MISS", mname); continue
    gn = next((n for n in m.node_tree.nodes if n.type == 'GROUP'), None)
    if not gn:
        print("GROUP_MISS", mname); continue
    PARAMS["v6"][mname] = {}
    PARAMS["v7"][mname] = {}
    for k, v in SKIN_TARGET.items():
        if k in gn.inputs:
            old = gn.inputs[k].default_value
            try: old = round(float(old), 4)
            except Exception: pass
            PARAMS["v6"][mname][k] = old
            gn.inputs[k].default_value = v
            PARAMS["v7"][mname][k] = v
        else:
            print("INPUT_MISS", mname, k)
print("SKIN_APPLIED", json.dumps(PARAMS, ensure_ascii=False))
# 皮肤节点组共用的 Bump 距离 0.001→0.0015（毛孔凹凸更可读；唇/指甲的 Pore strength 极低基本不受影响）
gn_tree = bpy.data.node_groups.get("DaoBoy_Body.body")
if gn_tree:
    bn = next((n for n in gn_tree.nodes if n.type == 'BUMP'), None)
    if bn:
        old_d = round(float(bn.inputs["Distance"].default_value), 5)
        bn.inputs["Distance"].default_value = 0.0015
        PARAMS["bump_distance"] = {"v6": old_d, "v7": 0.0015}
        print("BUMP_DISTANCE", old_d, "->", 0.0015)

# 灯光保持 v6；仅肤色材质变化
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1.0, 0.0, 0.0, 0.0); pb.location = (0.0, 0.0, 0.0)
rig.location = (0.0, 0.0, 0.0)
for side, sgn in ((".L", 1.0), (".R", -1.0)):
    rest = rig.pose.bones["upperarm01" + side].bone.matrix_local.to_3x3().to_quaternion()
    from mathutils import Quaternion
    q = Quaternion((0.0, 1.0, 0.0), sgn * 0.64)
    q = Quaternion((1.0, 0.0, 0.0), 0.30) @ q
    rig.pose.bones["upperarm01" + side].rotation_quaternion = rest.inverted() @ q @ rest
    rest = rig.pose.bones["lowerarm01" + side].bone.matrix_local.to_3x3().to_quaternion()
    q = Quaternion((0.0, 1.0, 0.0), sgn * 0.06)
    rig.pose.bones["lowerarm01" + side].rotation_quaternion = rest.inverted() @ q @ rest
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

cam = scene.camera
cam_data = cam.data
def look_from(loc, target=None, lens=None, fstop=None):
    from mathutils import Vector
    if target is None: target = (0, 0, TOP * 0.50)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if lens: cam_data.lens = lens
    if fstop:
        cam_data.dof.use_dof = True; cam_data.dof.focus_distance = (Vector(loc) - Vector(target)).length
        cam_data.dof.aperture_fstop = fstop
    else:
        cam_data.dof.use_dof = False

scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.use_denoising = True
scene.render.image_settings.file_format = 'PNG'
try: scene.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("LOOK_SKIP", e)
VIEW_Z = TOP * 0.50; VIEW_CAM_Z = TOP * 0.54; FRONT_D = 4.75
FACE_TZ = TOP - 0.145; FACE_CZ = TOP - 0.055
t0 = time.time()

if TESTFACE:
    scene.cycles.samples = 14
    cam_data.lens = 115; look_from((0.42, -1.9, FACE_CZ), target=(0, 0, FACE_TZ), fstop=3.2)
    scene.render.resolution_x = 960; scene.render.resolution_y = 960
    scene.render.filepath = os.path.join(OUT, "q7_face960.png"); bpy.ops.render.render(write_still=True)
    print("TESTFACE_DONE %.1fs" % (time.time() - t0))
elif TEST:
    scene.cycles.samples = 10
    cam_data.lens = 115; look_from((0.42, -1.9, FACE_CZ), target=(0, 0, FACE_TZ), fstop=3.2)
    scene.render.resolution_x = 480; scene.render.resolution_y = 480
    scene.render.filepath = os.path.join(OUT, "q7_face.png"); bpy.ops.render.render(write_still=True)
    cam_data.lens = 70; look_from((0, -FRONT_D, VIEW_CAM_Z), target=(0, 0, VIEW_Z))
    scene.render.resolution_x = 420; scene.render.resolution_y = 630
    scene.render.filepath = os.path.join(OUT, "q7_front.png"); bpy.ops.render.render(write_still=True)
    print("TEST_DONE %.1fs" % (time.time() - t0))
else:
    # 先存 v7 blend + glb
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "白衫少年_v7.blend"))
    try:
        bpy.ops.object.select_all(action='DESELECT')
        rig.select_set(True)
        for ch in rig.children: ch.select_set(True)
        bpy.context.view_layer.objects.active = rig
        glb = os.path.join(OUT, "白衫少年_v7.glb")
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True)
        print("GLB", os.path.exists(glb), round(os.path.getsize(glb) / 1024) if os.path.exists(glb) else 0, "KB")
    except Exception as e:
        print("GLB_ERR", repr(e))
    # 四视图 800x1200
    scene.cycles.samples = 24
    for tag, loc in (("front", (0, -FRONT_D, VIEW_CAM_Z)), ("34", (2.7, -3.2, TOP * 0.62)),
                     ("side", (4.2, 0, VIEW_CAM_Z)), ("back", (0, 4.2, VIEW_CAM_Z))):
        look_from(loc, target=(0, 0, VIEW_Z), lens=70)
        scene.render.resolution_x = 800; scene.render.resolution_y = 1200
        scene.render.filepath = os.path.join(OUT, "v7_%s.png" % tag); bpy.ops.render.render(write_still=True)
    # 面部特写 960x960（浅景深，与 v6_face 同机位）
    scene.cycles.samples = 28
    cam_data.lens = 115; look_from((0.42, -1.9, FACE_CZ), target=(0, 0, FACE_TZ), fstop=3.2)
    scene.render.resolution_x = 960; scene.render.resolution_y = 960
    scene.render.filepath = os.path.join(OUT, "v7_face.png"); bpy.ops.render.render(write_still=True)
    # 主视觉 900x1200（与 v6_hero 同机位）
    look_from((2.2, -3.5, TOP * 0.48), target=(0, 0, TOP * 0.52), lens=78, fstop=4.0)
    scene.render.resolution_x = 900; scene.render.resolution_y = 1200
    scene.render.filepath = os.path.join(OUT, "v7_hero.png"); bpy.ops.render.render(write_still=True)
    json.dump({"top": TOP, "params": PARAMS, "time": time.strftime("%Y-%m-%d %H:%M:%S")},
              open(os.path.join(OUT, "v7_skin_params.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("FULL_DONE %.1fs" % (time.time() - t0))
print("DONE_V7 SKIN")
