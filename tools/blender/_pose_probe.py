import bpy
rig=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
dg=bpy.context.evaluated_depsgraph_get()
for nm in ['upperarm01.L','lowerarm01.L','wrist.L','hand.L']:
    pb=rig.pose.bones.get(nm)
    if not pb: continue
    b=pb.bone
    print("BONE",nm,"rest head",[round(v,3) for v in b.head_local],"tail",[round(v,3) for v in b.tail_local])
    print("   posed head",[round(v,3) for v in pb.head],"tail",[round(v,3) for v in pb.tail])
    print("   rest3x3 X",[round(v,2) for v in b.matrix_local.col[0][:3]],"Y",[round(v,2) for v in b.matrix_local.col[1][:3]],"Z",[round(v,2) for v in b.matrix_local.col[2][:3]])
