# -*- coding: utf-8 -*-
import bpy
bpy.ops.wm.open_mainfile(filepath=r"F:\Daodao\形象\少年v6_20261231\白衫少年_v6.blend")
for m in bpy.data.materials:
    if m.name in ('DaoBoy_Body.body','DaoBoy_Body.ears','DaoBoy_Body.lips','DaoBoy_Body.fingernails'):
        print("MAT", m.name)
        for n in m.node_tree.nodes:
            if n.type == 'GROUP':
                print("  GROUPNODE", n.node_tree.name)
                for i in n.inputs:
                    if hasattr(i,'default_value'):
                        try:
                            v=i.default_value
                            try: v=[round(x,3) for x in v]
                            except Exception: v=round(v,3) if isinstance(v,float) else v
                            print("    ", i.name, "=", v, "linked", i.is_linked)
                        except Exception: pass
