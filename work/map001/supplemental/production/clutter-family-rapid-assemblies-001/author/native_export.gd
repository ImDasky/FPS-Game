extends SceneTree
func vec2arr(v:Vector2)->Array:return [v.x,v.y]
func vec3arr(v:Vector3)->Array:return [v.x,v.y,v.z]
func array_hash(mesh:ArrayMesh)->String:
    var h=HashingContext.new();h.start(HashingContext.HASH_SHA256)
    for i in range(mesh.get_surface_count()):
        var a=mesh.surface_get_arrays(i)
        for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_INDEX,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_NORMAL]:h.update(var_to_bytes(a[k]))
    return h.finish().hex_encode()
func _initialize():call_deferred("run")
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://source-config.json"));var result={"engine":Engine.get_version_info().string,"scope":"Actual original native source arrays; export only existing hull/metrics/hash, no copied mesh arrays in deliverable.","sources":{},"failures":[]}
    for name in cfg.original_component_scenes:
        var source="res://"+cfg.original_component_scenes[name];var sc=load(source)as PackedScene
        if sc==null:result.failures.append(name+" missing original scene");continue
        var n=sc.instantiate()as Node3D;root.add_child(n)
        var r={"scene_path":n.scene_file_path,"asset_id":n.get_meta("asset_id"),"root_transform_identity":n.transform==Transform3D.IDENTITY,"no_collider":n.find_children("*","CollisionObject3D").is_empty(),"tiers":{}}
        if not r.root_transform_identity or not r.no_collider or n.get_child_count()!=2:result.failures.append(name+" original source root policy")
        for tier in ["Near","Far"]:
            var mi=n.get_node(tier)as MeshInstance3D;var m=mi.mesh as ArrayMesh;var points=PackedVector2Array();var unique={};var triangles=0;var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF);var valid=true
            for s in range(m.get_surface_count()):
                var aa=m.surface_get_arrays(s);var a=aa[Mesh.ARRAY_VERTEX];var u=aa[Mesh.ARRAY_TEX_UV];var normal=aa[Mesh.ARRAY_NORMAL];var ind=aa[Mesh.ARRAY_INDEX]
                valid=valid and a.size()==u.size()and a.size()==normal.size()and ind.size()%3==0;triangles+=int(ind.size()/3.)
                for v in a:
                    var p=mi.transform*v;valid=valid and p.is_finite();lo=lo.min(p);hi=hi.max(p);unique[str(p)]=p
            for p in unique.values():points.append(Vector2(p.x,p.z))
            var h=Geometry2D.convex_hull(points);var foot=0
            for v in unique.values():
                if abs(v.y)<=.000075:foot+=1
            var hull=[];for q in h:hull.append(vec2arr(q))
            r.tiers[tier]={"source_mesh_path":m.resource_path,"source_material_path":mi.material_override.resource_path,"source_array_hash":array_hash(m),"surface_count":m.get_surface_count(),"triangles":triangles,"unique_vertices":unique.size(),"grade_foot_vertices":foot,"local_bounds_min_m":vec3arr(lo),"local_bounds_max_m":vec3arr(hi),"original_lod_begin_m":mi.visibility_range_begin,"original_lod_end_m":mi.visibility_range_end,"native_mesh_node_identity":mi.transform.is_equal_approx(Transform3D.IDENTITY),"actual_native_plan_hull_m":hull}
            if not valid or abs(lo.y)>.000075 or foot<1 or not mi.transform.is_equal_approx(Transform3D.IDENTITY)or not FileAccess.file_exists(m.resource_path):result.failures.append(name+" "+tier+" original array/grade/mesh source policy")
        if n.get_node("Near").material_override!=n.get_node("Far").material_override:result.failures.append(name+" original LOD material identity")
        result.sources[name]=r;root.remove_child(n);n.queue_free();await process_frame
    var f=FileAccess.open(OS.get_environment("RAPID_NATIVE_SOURCE_HULLS"),FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close();print("RAPID_SOURCE ",result.sources.size()," failures ",result.failures);quit(0 if result.failures.is_empty()else 3)
