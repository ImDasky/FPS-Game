extends SceneTree
func _initialize():call_deferred("run")
func a3(a:Vector3):return [a.x,a.y,a.z]
func v3(a):return Vector3(a[0],a[1],a[2])
func arrhash(m:ArrayMesh)->String:
    var h=HashingContext.new();h.start(HashingContext.HASH_SHA256)
    for i in range(m.get_surface_count()):
        var a=m.surface_get_arrays(i)
        for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_INDEX,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_NORMAL]:h.update(var_to_bytes(a[k]))
    return h.finish().hex_encode()
func direct(x:float,z:float,triangles:Array)->Dictionary:
    var best=-INF;var hit={};var candidates=0
    for t in triangles:
        if x<t.min_x-.00000001 or x>t.max_x+.00000001 or z<t.min_z-.00000001 or z>t.max_z+.00000001:continue
        var p=t.p as Vector3;var q=t.q as Vector3;var r=t.r as Vector3
        var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var den=ux*vz-vx*uz
        if abs(den)<1e-14:continue
        var u=((x-p.x)*vz-vx*(z-p.z))/den;var w=(ux*(z-p.z)-(x-p.x)*uz)/den
        if u<-.0000001 or w<-.0000001 or u+w>1.0000001:continue
        candidates+=1;var y=p.y+(q.y-p.y)*u+(r.y-p.y)*w
        if y>best:best=y;hit={"surface":t.surface,"triangle_index":t.index,"actual_triangle_world_vertices_m":[a3(p),a3(q),a3(r)],"actual_barycentric":[1-u-w,u,w],"absolute_top_y_m":y}
    if not hit.is_empty():hit["actual_overlapping_indexed_triangle_count"]=candidates
    return hit
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://assembled-layouts.json")).assets[2];var oldref=JSON.parse_string(FileAccess.get_file_as_string("res://source-native-hulls.json")).sources
    var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);var obj=(load("res://"+cfg.canonical_scene_path)as PackedScene).instantiate();root.add_child(obj);obj.position=v3(cfg.receiver_pivot_m);await process_frame;await physics_frame;await physics_frame
    var recv=floor.get_node("Near")as MeshInstance3D;var mesh=recv.mesh as ArrayMesh;var bvh=mesh.generate_triangle_mesh();var t=obj.get_node("Ternwick");var triangles=[];var total_triangles=0;var min_x=INF;var min_z=INF;var max_x=-INF;var max_z=-INF;var allfeet={};var identity={}
    for tier in ["Near","Far"]:
        var m=t.get_node(tier);var a=m.mesh.surface_get_arrays(0);var orig=oldref.Ternwick.tiers[tier];assert(arrhash(m.mesh)==orig.source_array_hash and m.mesh.resource_path==orig.source_mesh_path and m.material_override.resource_path==orig.source_material_path);var feet={}
        for p in a[Mesh.ARRAY_VERTEX]:
            if abs(p.y)>.000075:continue
            var q=m.to_global(p);feet[str(p)]=[p,q];min_x=min(min_x,q.x);max_x=max(max_x,q.x);min_z=min(min_z,q.z);max_z=max(max_z,q.z)
        allfeet[tier]=feet.values();identity[tier]={"mesh_path":m.mesh.resource_path,"actual_original_source_array_hash":arrhash(m.mesh),"actual_material_path":m.material_override.resource_path}
    for s in range(mesh.get_surface_count()):
        var a=mesh.surface_get_arrays(s);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX]
        for i in range(0,ix.size(),3):
            total_triangles+=1;var p=recv.to_global(v[ix[i]]);var q=recv.to_global(v[ix[i+1]]);var r=recv.to_global(v[ix[i+2]]);var lox=min(p.x,min(q.x,r.x));var hix=max(p.x,max(q.x,r.x));var loz=min(p.z,min(q.z,r.z));var hiz=max(p.z,max(q.z,r.z))
            if hix<min_x-.00000001 or lox>max_x+.00000001 or hiz<min_z-.00000001 or loz>max_z+.00000001:continue
            triangles.append({"surface":s,"index":i/3,"p":p,"q":q,"r":r,"min_x":lox,"max_x":hix,"min_z":loz,"max_z":hiz})
    var out={};var total=0;var actual_bvh_fail=0;var actual_direct_fail=0
    for tier in ["Near","Far"]:
        var fs=allfeet[tier];var df=0;var bf=0;var dm=0;var bm=0;var bd=[];var max_delta=0.;var max_direct=-INF;var max_bvh=-INF;var min_direct=INF;var min_bvh=INF
        for fp in fs:
            var p=fp[0]as Vector3;var q=fp[1]as Vector3;var b=bvh.intersect_segment(q+Vector3.UP*.2,q-Vector3.UP*.2);var h=direct(q.x,q.z,triangles);if b.is_empty():bm+=1;continue
            if h.is_empty():dm+=1;continue
            var v0=(q.y-b.position.y)*1000.;var v1=(q.y-h.absolute_top_y_m)*1000.
            max_delta=max(max_delta,abs(v0-v1));max_direct=max(max_direct,v1);max_bvh=max(max_bvh,v0);min_direct=min(min_direct,v1);min_bvh=min(min_bvh,v0)
            if abs(v0)>.075:bf+=1
            if abs(v1)>.075:df+=1
            if abs(v0)>.075 or abs(v1)>.075:
                bd.append({"source_local_m":a3(p),"actual_native_world_source_m":a3(q),"actual_BVH_receiver_y_m":b.position.y,"actual_BVH_clearance_mm":v0,"actual_native_indexed_clearance_mm":v1,"actual_receiver_triangle_hit":h,"same_strict_tolerance_mm":.075})
        total+=fs.size();actual_bvh_fail+=bf+bm;actual_direct_fail+=df+dm
        out[tier]={"original_source_actual_feet":fs.size(),"BVH_fail":bf,"native_indexed_fail":df,"BVH_miss":bm,"indexed_miss":dm,"BVH_min_max_mm":[min_bvh,max_bvh],"indexed_min_max_mm":[min_direct,max_direct],"actual_BVH_vs_native_indexed_max_mm":max_delta,"actual_differing_or_failed_samples":bd}
    var result={"scope":"Original exact unchanged assembly and receiver; direct actual native indexed triangle grade diagnosis from scalar barycentric world interpolation at identical original source feet; strict .075mm unchanged, no source mutation, no placement revision or native BVH gate pass. Diagnostic only.","original_native_input_identity":identity,"actual_full_receiver_triangles":total_triangles,"actual_indexed_triangle_candidates_near_source_footprint":triangles.size(),"actual_original_source_foot_count":total,"actual_BVH_failure_or_miss":actual_bvh_fail,"actual_direct_indexed_failure_or_miss":actual_direct_fail,"actual_tiers":out,"original_receiver_pivot_m":cfg.receiver_pivot_m}
    var f=FileAccess.open(OS.get_environment("COBBLEWICK_INDEXED_DIAG_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close();print("COBBLEWICK_INDEXED_DIAGNOSTIC ",total," BVH fail ",actual_bvh_fail," indexed fail ",actual_direct_fail);quit()
