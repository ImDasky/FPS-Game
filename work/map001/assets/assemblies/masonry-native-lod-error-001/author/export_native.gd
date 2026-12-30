extends SceneTree
func _initialize() -> void:
    call_deferred("run")
func v3(v:Vector3)->Array:return [v.x,v.y,v.z]
func v2(v:Vector2)->Array:return [v.x,v.y]
func run()->void:
    var s=JSON.parse_string(FileAccess.get_file_as_string("res://config.json"))
    var report={"engine":Engine.get_version_info().string,"source_scope":"Actual native imported ArrayMesh coordinates and native UV/shading normals; no render or renderer metrics.","assets":{},"errors":[]}
    for asset in s.assets:
        var scene=load("res://"+s.assets[asset]) as PackedScene
        if scene==null:
            report.errors.append(asset+" scene missing")
            continue
        var n=scene.instantiate()as Node3D
        root.add_child(n)
        var result={}
        for tier in ["Near","Far"]:
            var child=n.get_node_or_null(tier)as MeshInstance3D
            if child==null or not child.mesh is ArrayMesh or child.mesh.get_surface_count()!=1:
                report.errors.append(asset+" "+tier+" native array missing")
                continue
            var mesh=child.mesh as ArrayMesh
            var aa=mesh.surface_get_arrays(0);var p=aa[Mesh.ARRAY_VERTEX];var u=aa[Mesh.ARRAY_TEX_UV];var nn=aa[Mesh.ARRAY_NORMAL];var idx=aa[Mesh.ARRAY_INDEX]
            var positions=[];var uv=[];var normals=[];var ids=[]
            for i in range(p.size()):
                positions.append(v3(child.transform*p[i]));uv.append(v2(u[i]));normals.append(v3((child.transform.basis*nn[i]).normalized()))
            for i in idx:ids.append(i)
            result[tier]={"source_mesh":mesh.resource_path,"positions":positions,"uv":uv,"normals":normals,"indices":ids,"native_mesh_count":mesh.get_surface_count(),"native_triangles":ids.size()/3,"native_root_transform_identity":n.transform==Transform3D.IDENTITY,"native_mesh_local_transform_identity":child.transform==Transform3D.IDENTITY,"range_begin_m":child.visibility_range_begin,"range_end_m":child.visibility_range_end}
            if p.size()!=u.size() or p.size()!=nn.size() or ids.size()%3!=0 or ids.size()/3!=(12384 if tier=="Near" else 3856): report.errors.append(asset+" "+tier+" native imported array/count mismatch")
        report.assets[asset]=result
        n.queue_free()
    var f=FileAccess.open(OS.get_environment("MASONRY_LOD_NATIVE_EXPORT"),FileAccess.WRITE)
    f.store_string(JSON.stringify(report));f.close()
    print("MASONRY_LOD_NATIVE_EXPORT ",report.assets.keys()," errors ",report.errors)
    quit(0 if report.errors.is_empty()else 3)
