# -*- coding: utf-8 -*-
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=r"F:\Daodao\形象\少年v6_20261231\白衫少年_v6.blend")
for ob in bpy.data.objects:
    if ob.type == 'MESH':
        print("OBJ", ob.name, len(ob.data.vertices), [m.name if m else None for m in ob.data.materials])
print("=== MATERIALS ===")
for m in bpy.data.materials:
    if not m.use_nodes: continue
    print("MAT", m.name, "blend", getattr(m,'blend_method',None))
    for n in m.node_tree.nodes:
        print("  NODE", n.type, n.name, getattr(getattr(n,'image',None),'filepath', ''))
        if n.type == 'BSDF_PRINCIPLED':
            for k in ['Base Color','Metallic','Roughness','IOR','Alpha','Subsurface Weight','Subsurface Radius','Subsurface Scale','Specular IOR Level','Coat Weight','Sheen Weight']:
                if k in n.inputs:
                    v = n.inputs[k].default_value
                    try: v = [round(x,3) for x in v]
                    except Exception: v = round(v,3) if isinstance(v,float) else v
                    print("     IN", k, "=", v, "linked", n.inputs[k].is_linked, [l.from_node.name+"."+l.from_socket.name for l in n.inputs[k].links])
    for l in m.node_tree.links:
        print("  LINK", l.from_node.name+"."+l.from_socket.name, "->", l.to_node.name+"."+l.to_socket.name)
