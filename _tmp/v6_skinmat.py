import bpy
m = bpy.data.materials.get("DaoBoy_Body.body")
g = next(n for n in m.node_tree.nodes if n.type == 'GROUP')
print("GRP", g.node_tree.name)
for i in g.inputs:
    try: v = list(i.default_value) if hasattr(i.default_value, "__len__") else i.default_value
    except Exception: v = "?"
    print("IN", i.name, v, "linked", i.is_linked)
for n in g.node_tree.nodes:
    print("NODE", n.type, n.name, getattr(getattr(n, "image", None), "name", ""))
