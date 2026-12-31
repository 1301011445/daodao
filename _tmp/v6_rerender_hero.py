import bpy, os
from mathutils import Vector
D = r"F:\Daodao\形象\少年v6_20261231"
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, "白衫少年_v6.blend"))
sc = bpy.context.scene
cam = sc.camera
cam.data.lens = 66
loc = Vector((2.2, -3.6, 0.86)); tgt = Vector((0, 0, 0.90))
cam.location = loc
cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (loc - tgt).length
cam.data.dof.aperture_fstop = 4.0
sc.cycles.samples = 26
sc.render.resolution_x = 900; sc.render.resolution_y = 1200
sc.render.filepath = os.path.join(D, "v6_hero.png")
bpy.ops.render.render(write_still=True)
print("HERO_OK")
