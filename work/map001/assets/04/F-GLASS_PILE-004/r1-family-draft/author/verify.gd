extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
    checks.append({"name":n,"pass":b})
    if not b:failed.append(n)
func v3(q)->Vector3:return Vector3(q[0],q[1],q[2])
func a3(v:Vector3)->Array:return [v.x,v.y,v.z]
func array_hash(mesh:ArrayMesh)->String:
    var h=HashingContext.new();h.start(HashingContext.HASH_SHA256)
    for i in range(mesh.get_surface_count()):
        var a=mesh.surface_get_arrays(i)
        for k in [Mesh.ARRAY_VERTEX,Mesh.ARRAY_INDEX,Mesh.ARRAY_TEX_UV,Mesh.ARRAY_NORMAL]:h.update(var_to_bytes(a[k]))
    return h.finish().hex_encode()
func points(m:MeshInstance3D)->Dictionary:
    var verts={}
    for i in range(m.mesh.get_surface_count()):
        var a=m.mesh.surface_get_arrays(i)
        for v in a[Mesh.ARRAY_VERTEX]:verts[str(v)]=v
    return verts
func hull(m:MeshInstance3D)->PackedVector2Array:
    var pp=PackedVector2Array()
    for v in points(m).values():
        var p=m.to_global(v);pp.append(Vector2(p.x,p.z))
    return Geometry2D.convex_hull(pp)
func inte(h,axis):
    var lo=INF;var hi=-INF
    for v in h:var a=v.dot(axis);lo=min(lo,a);hi=max(hi,a)
    return Vector2(lo,hi)
func sep(a,b)->float:
    var best=-INF
    for h in [a,b]:
        for j in range(h.size()-1):
            var e=h[j+1]-h[j]
            if e.length_squared()<1e-14:continue
            var n=Vector2(-e.y,e.x).normalized();var x=inte(a,n);var y=inte(b,n);best=max(best,max(x.x-y.y,y.x-x.y))
    return best
func center(h)->Vector2:
    var q=Vector2.ZERO
    for j in range(h.size()-1):q+=h[j]
    return q/max(1.,float(h.size()-1))
func _initialize():call_deferred("run")
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://new-layout.json"))
    var source=(load("res://"+cfg.source_original_scene)as PackedScene).instantiate()as Node3D
    var o=(load("res://"+cfg.candidate_scene_path)as PackedScene).instantiate()as Node3D
    var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);root.add_child(o);o.position=v3(cfg.fixture_origin_m)
    await process_frame;await physics_frame;await physics_frame
    ck("original 7-shard source scene and distinct 5-shard source recipe",source.get_child_count()==14 and o.get_child_count()==5 and o.get_meta("asset_id")=="F-GLASS_PILE-004")
    ck("new original visual-only candidate with no gameplay collision",o.get_meta("baseline_candidate_only") and not o.get_meta("integrated")and o.find_children("*","CollisionObject3D").is_empty())
    var surface=floor.get_node("Near").mesh.generate_triangle_mesh();var space=floor.get_world_3d().direct_space_state;var receipts={};var pair_receipts={};var plan=PackedVector2Array()
    for r in cfg.source_components:
        var n=o.get_node(r.name)as Node3D;var t0=n.transform
        ck(r.name+" original unit scale, authored yaw and local placement",abs(wrapf(rad_to_deg(n.rotation.y)-float(r.yaw_deg),-180.,180.))<.002 and n.position.distance_to(Vector3(r.translate_xz_m[0],0.,r.translate_xz_m[1]))<.000002 and n.scale.distance_to(Vector3.ONE)<.000001)
        var rr={}
        for tier in ["Near","Far"]:
            var m=n.get_node(tier)as MeshInstance3D;var prev=source.get_node(tier+"_"+r.name)as MeshInstance3D;var mesh=m.mesh as ArrayMesh;var key=r.name+" "+tier;var arr=mesh.surface_get_arrays(0);var v0=points(prev);var v1=points(m)
            ck(key+" actual original native mesh resource and indexed arrays identical",mesh==prev.mesh and array_hash(mesh)==array_hash(prev.mesh)and mesh.resource_path=="res://"+r.original_mesh_paths[tier])
            ck(key+" actual original tier-specific material/shader and LOD unchanged",m.material_override==prev.material_override and m.material_override.resource_path=="res://"+r.original_material_paths[tier]and m.visibility_range_begin==prev.visibility_range_begin and m.visibility_range_end==prev.visibility_range_end and m.cast_shadow==prev.cast_shadow and m.sorting_use_aabb_center==prev.sorting_use_aabb_center)
            var lo=INF;var hi=-INF;var raw_support=0;var own=[];var misses=0;var under=0;var support_bad=0;var proxy_bad=0
            for p in v1.values():
                var q=m.to_global(p);lo=min(lo,p.y);hi=max(hi,p.y);plan.append(Vector2(q.x,q.z))
                var hit=surface.intersect_segment(q+Vector3.UP*.2,q-Vector3.UP*.2)
                if hit.is_empty():misses+=1;continue
                var d=(q.y-hit.position.y)*1000.
                if d<-.025:under+=1
                if abs(p.y)<=.000075:
                    raw_support+=1
                    if abs(d)<=.075:
                        own.append(p);var rh=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.12,q-Vector3.UP*.12))
                        if rh.is_empty()or abs(rh.position.y-q.y)>.00012:proxy_bad+=1
                    else:support_bad+=1
            ck(key+" positive actual physical thickness not flat impostor",hi-lo>.001 and abs(lo)<.000075 and arr[Mesh.ARRAY_INDEX].size()/3>20 and v0.size()==v1.size())
            ck(key+" actual source geometry no penetration, nominal original support and true physical receiver",misses==0 and under==0 and support_bad==0 and proxy_bad==0 and own.size()==raw_support and raw_support>0)
            var controls=[];var samples=own.slice(0,min(8,own.size()))
            for dy in [0.,4.,-2.,0.]:
                n.transform=t0;n.position.y+=dy*.001;n.force_update_transform();m.force_update_transform();var nvalid=0
                for x in samples:
                    var q=m.to_global(x);var hit=surface.intersect_segment(q+Vector3.UP*.18,q-Vector3.UP*.18);var h=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.12,q-Vector3.UP*.12))
                    if not hit.is_empty()and not h.is_empty()and abs((q.y-hit.position.y)*1000.-dy)<.075 and abs((q.y-h.position.y)*1000.-dy)<.12:nvalid+=1
                ck(key+" actual moved original geometry/receptor negative control "+str(dy),nvalid==samples.size()and nvalid>0);controls.append({"offset_mm":dy,"valid":nvalid,"samples":samples.size()})
            n.transform=t0;n.force_update_transform();m.force_update_transform()
            rr[tier]={"original_native_hash":array_hash(prev.mesh),"new_native_hash":array_hash(mesh),"triangles":arr[Mesh.ARRAY_INDEX].size()/3,"native_unique_vertices":v1.size(),"original_y_extent_mm":(hi-lo)*1000.,"true_source_material":m.material_override.resource_path,"expected_near_grade_source_vertices":raw_support,"actual_contact_vertices":own.size(),"actual_contact_off_level":support_bad,"actual_native_direct_misses":misses,"actual_under_receiver":under,"proxy_errors":proxy_bad,"actual_controls":controls}
        receipts[r.name]=rr
    for i in range(o.get_child_count()):
        for j in range(i+1,o.get_child_count()):
            var a=o.get_child(i)as Node3D;var b=o.get_child(j)as Node3D;var tb=b.transform;var key=a.name+"__"+b.name;var pair={}
            for at in ["Near","Far"]:
                for bt in ["Near","Far"]:
                    var am=a.get_node(at)as MeshInstance3D;var bm=b.get_node(bt)as MeshInstance3D;var ha=hull(am);var hb=hull(bm);var start=Geometry2D.intersect_polygons(ha,hb);var dd=sep(ha,hb)*1000.;var diff=center(ha)-center(hb);b.global_position+=Vector3(diff.x,0,diff.y);b.force_update_transform();bm.force_update_transform();var wrong=Geometry2D.intersect_polygons(ha,hull(bm));b.transform=tb;b.force_update_transform();bm.force_update_transform();var restored=Geometry2D.intersect_polygons(ha,hull(bm));var tg=at+"/"+bt
                    ck(key+" "+tg+" actual original geometry disjoint and separation >3.4mm",dd>3.4 and start.is_empty())
                    ck(key+" "+tg+" actual deliberately overlapping geometry negative",not wrong.is_empty())
                    ck(key+" "+tg+" actual restored disjoint geometry",restored.is_empty())
                    pair[tg]={"actual_sat_separation_lower_bound_mm":dd,"wrong_overlap_native_polygon_count":wrong.size(),"restored_overlap_count":restored.size()}
            pair_receipts[key]=pair
    var span=Rect2(plan[0],Vector2.ZERO);for x in plan:span=span.expand(x)
    ck("original narrow longitudinal 5-shard layout native aspect ratio >=2.5",span.size.y>span.size.x*2.5)
    var report={"asset_id":cfg.asset_id,"engine":Engine.get_version_info().string,"source_original_native_scene":source.scene_file_path,"scope":"Original source-native geometry reuse and new physical arrangement; original optics/material art held; no rendering, visual QA, performance or integration.","count":checks.size(),"failed":failed,"checks":checks,"natives":receipts,"actual_mixed_LOD_pair_hulls":pair_receipts,"actual_new_plan_m":[span.size.x,span.size.y],"actual_existing_grade_receiver_triangles":floor.get_node("Near").mesh.get_faces().size()/3}
    var out=FileAccess.open(OS.get_environment("GLASS_NATIVE_RESULT"),FileAccess.WRITE);out.store_string(JSON.stringify(report));out.close();source.free();print("BRACKENPASS_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 3)
