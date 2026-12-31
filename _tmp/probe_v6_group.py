# -*- coding: utf-8 -*-
import bpy
bpy.ops.wm.open_mainfile(filepath=r"F:\Daodao\形象\少年v6_20261231\白衫少年_v6.blend")
for g in bpy.data.node_groups:
    print("GROUP", g.name)
    for n in g.nodes:
        print("  NODE", n.type, n.name, getattr(n,'operation',''), getattr(n,'blend_type',''), getattr(n,'noise_dimensions',''))
        if n.type == 'TEX_IMAGE' and n.image: print("     IMG", n.image.filepath, n.image.size[:], n.image.colorspace_settings.name)
        if n.type == 'BSDF_PRINCIPLED':
            for k in ['Base Color','Metallic','Roughness','IOR','Alpha','Subsurface Weight','Subsurface Radius','Subsurface Scale','Specular IOR Level','Coat Weight','Sheen Weight']:
                if k in n.inputs:
                    v = n.inputs[k].default_value
                    try: v = [round(x,3) for x in v]
                    except Exception: v = round(v,3) if isinstance(v,float) else v
                    print("     IN", k, "=", v, "linked", n.inputs[k].is_linked)
        for i in n.inputs:
            if not i.is_linked and hasattr(i,'default_value'):
                try:
                    v=i.default_value
                    try: v=[round(x,3) for x in v]
                    except Exception: v=round(v,3) if isinstance(v,float) else v
                    print("     VAL", i.name, "=", v)
                except Exception: pass
    for l in g.links:
        print("  LINK", l.from_node.name+"."+l.from_socket.name, "->", l.to_node.name+"."+l.to_socket.name)
