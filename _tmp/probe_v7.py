# -*- coding: utf-8 -*-
import bpy, json
V7 = r"F:\Daodao\形象\少年v7_20261231"
bpy.ops.wm.open_mainfile(filepath=V7 + r"\白衫少年_v7.blend")
out = {"materials": {}, "bump_distance": None, "image_size": None}
for m in bpy.data.materials:
    if m.name in ("DaoBoy_Body.body", "DaoBoy_Body.ears"):
        gn = next((n for n in m.node_tree.nodes if n.type == 'GROUP'), None)
        out["materials"][m.name] = {i.name: round(float(i.default_value), 5) for i in gn.inputs if hasattr(i, 'default_value') and isinstance(i.default_value, float)}
g = bpy.data.node_groups.get("DaoBoy_Body.body")
if g:
    bn = next((n for n in g.nodes if n.type == 'BUMP'), None)
    if bn: out["bump_distance"] = round(float(bn.inputs["Distance"].default_value), 5)
tex = bpy.data.images.get("young_lightskinned_male_diffuse3.png")
out["image_size"] = list(tex.size) if tex else None
# 网格顶点有限检查
nan = 0; nverts = 0
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith("DaoBoy_Body"):
        nverts += len(o.data.vertices)
        for v in o.data.vertices:
            if not all(map(lambda x: x == x and abs(x) < 1e9, (v.co.x, v.co.y, v.co.z))): nan += 1
out["mesh_verts"] = nverts; out["nan"] = nan
json.dump(out, open(V7 + r"\v7_blend_probe.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("PROBE_DONE", json.dumps(out, ensure_ascii=False))
