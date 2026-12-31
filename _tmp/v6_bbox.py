import bpy
dg = bpy.context.evaluated_depsgraph_get()
for n in ("DaoBoy_Body","DaoBoy_Body.male_casualsuit06","DaoBoy_Body.cortu_short_messy_hair","DaoBoy_Body.shoes04","DaoBoy_Body.high-poly","DaoBoy_Body.mindfront_eyebrows_01"):
    o = bpy.data.objects.get(n)
    if not o: continue
    eo = o.evaluated_get(dg)
    zs = [(eo.matrix_world @ v.co).z for v in eo.data.vertices]
    ys = [(eo.matrix_world @ v.co).y for v in eo.data.vertices]
    xs = [(eo.matrix_world @ v.co).x for v in eo.data.vertices]
    print("BBOX", n, round(min(xs),3), round(max(xs),3), round(min(ys),3), round(max(ys),3), round(min(zs),3), round(max(zs),3), "worldz", o.matrix_world.translation.z)
