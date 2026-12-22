import bpy
for m in bpy.data.materials:
    if not m.use_nodes:
        print("MAT", m.name, "no nodes"); continue
    print("MAT", m.name, "blend", getattr(m, "blend_method", None))
    for n in m.node_tree.nodes:
        extra = ""
        if n.type == 'TEX_IMAGE' and n.image:
            extra = f"img={n.image.filepath} cs={n.image.colorspace_settings.name} alpha={n.image.alpha_mode}"
        print("   NODE", n.type, n.name, extra)
    for l in m.node_tree.links:
        print("   LINK", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)