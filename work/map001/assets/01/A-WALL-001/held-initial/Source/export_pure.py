def native_manifest(roots):
    out={}
    for o in roots:
        m=o.data;m.calc_loop_triangles()
        U=m.uv_layers[0].data;N=m.corner_normals
        c=[]
        for f in m.loop_triangles:
            c.append([[m.vertices[i].co.x,m.vertices[i].co.z,-m.vertices[i].co.y,
                       N[j].vector.x,N[j].vector.z,-N[j].vector.y,U[j].uv.x,1-U[j].uv.y]
                         for i,j in zip(f.vertices,f.loops)])
        out[o.name]={"mat":m.materials[0].name,"rows":c,"non_simulated_visual_polygons":len(m.polygons)}
    return out
def emit(rt,roots,out):
    previous={}
    for o in roots:
        m=o.data;m.calc_loop_triangles()
        p=bpy.data.meshes.new(o.name+" explicit oriented artist loop triangles")
        p.from_pydata([tuple(v.co)for v in m.vertices],[],[tuple(v.vertices)for v in m.loop_triangles])
        p.update(calc_edges=True)
        D.must(not p.validate(clean_customdata=False),"portable mesh cannot fix native shape")
        n=[tuple(m.corner_normals[i].vector)for q in m.loop_triangles for i in q.loops]
        u=[tuple(m.uv_layers[0].data[i].uv)for q in m.loop_triangles for i in q.loops]
        v=p.uv_layers.new(name="Metres PBR")
        for i,q in enumerate(u):v.data[i].uv=q
        for f in p.polygons:f.use_smooth=True
        p.materials.append(m.materials[0]);p.normals_split_custom_set(n);p.update();p.calc_tangents(uvmap="Metres PBR")
        previous[o.name]=m;o.data=p
    bpy.ops.object.select_all(action="DESELECT")
    for o in [rt,*roots]:o.select_set(True)
    bpy.context.view_layer.objects.active=rt
    z=bpy.ops.export_scene.gltf(filepath=str(out/PORTABLE),export_format="GLB",use_selection=True,
       export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True,export_extras=True,
       export_materials="EXPORT",export_cameras=False,export_lights=False,export_animations=False)
    D.must(z=={"FINISHED"},"detached actual portable output missing")
    for o in roots:o.data=previous[o.name]
