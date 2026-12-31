# -*- coding: utf-8 -*-
import bpy, json, sys, os

out = {}
sc = bpy.context.scene
out['engine'] = sc.render.engine
out['res'] = [sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage]
out['world'] = sc.world.name if sc.world else None
out['camera'] = sc.camera.name if sc.camera else None
out['objects'] = []
for o in bpy.data.objects:
    d = {'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
         'loc': [round(x, 3) for x in o.location], 'dim': [round(x, 3) for x in o.dimensions],
         'hide_render': o.hide_render}
    if o.type == 'MESH':
        me = o.data
        d['verts'] = len(me.vertices); d['polys'] = len(me.polygons)
        d['mats'] = [m.name if m else None for m in me.materials]
        d['vgroups'] = len(o.vertex_groups)
        d['shapekeys'] = [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else []
        d['mods'] = [(m.name, m.type) for m in o.modifiers]
        d['uv'] = len(me.uv_layers)
    if o.type == 'ARMATURE':
        d['bones'] = len(o.data.bones)
        d['bone_names'] = [b.name for b in o.data.bones][:80]
    out['objects'].append(d)
out['images'] = [(i.name, i.filepath, i.size[0], i.size[1]) for i in bpy.data.images]
out['mats'] = []
for m in bpy.data.materials:
    if not m.use_nodes: continue
    bs = m.node_tree.nodes.get('Principled BSDF')
    info = {'name': m.name}
    if bs:
        for k in ('Base Color', 'Roughness', 'Metallic', 'Subsurface Weight'):
            if k in bs.inputs:
                v = bs.inputs[k].default_value
                try: info[k] = [round(x, 3) for x in v]
                except TypeError: info[k] = round(v, 3)
    info['nodes'] = [n.type for n in m.node_tree.nodes]
    out['mats'].append(info)
out['lights'] = [(o.name, o.data.type, o.data.energy) for o in bpy.data.objects if o.type == 'LIGHT']

dst = r'F:\Daodao\_tmp\v6_inspect.json'
with open(dst, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print('INSPECT_OK', dst)
