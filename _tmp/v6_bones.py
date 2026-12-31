import bpy, json
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print("BONES:", ",".join(b.name for b in arm.data.bones))
