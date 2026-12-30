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
func check_assembly(cfg,original,surface,space)->Dictionary:
    checks=[];failed=[];var path="res://"+cfg.canonical_scene_path;var pf=load(path)as PackedScene;ck("actual new assembly PackedScene source body exists and loads",pf!=null and FileAccess.file_exists(path))
    if pf==null:return {"asset_id":cfg.asset_id,"checks":checks,"failed":failed}
    var o=pf.instantiate()as Node3D;root.add_child(o);o.position=v3(cfg.receiver_pivot_m);await process_frame;await physics_frame;await physics_frame
    ck("actual new distinct native original three-child source-only assembly",o.get_meta("asset_id")==cfg.asset_id and o.get_meta("baseline_candidate_only")==true and o.get_meta("integrated")==false and o.get_child_count()==3 and o.find_children("*","CollisionObject3D").is_empty())
    var result={};var bound=AABB();var first=true;var source_paths={};var positions=[]
    for l in cfg.components:
        var node=o.get_node(l.name)as Node3D;var ref=original[l.name];var t0=node.transform;var actual_source=node.scene_file_path
        ck(l.name+" exact original referenced live scene and retained original art identity",actual_source=="res://"+l.source_scene and node.get_meta("asset_id")==l.asset_id and node.get_child_count()==2 and node.find_children("*","CollisionObject3D").is_empty())
        var yaw=rad_to_deg(node.rotation.y);var delta=abs(wrapf(yaw-float(l.yaw_deg),-180.,180.));ck(l.name+" original authored yaw/local packing transform and unit scale",node.position.distance_to(v3(l.local_position_m))<.000002 and delta<.002 and node.scale.distance_to(Vector3.ONE)<.000001)
        source_paths[l.name]=actual_source;var detail={};var mats=[]
        for tier in ["Near","Far"]:
            var n=node.get_node(tier)as MeshInstance3D;var r=ref.tiers[tier];var m=n.mesh;var mat=n.material_override
            ck(l.name+" "+tier+" exact original actual mesh and material path/array identity",m.resource_path==r.source_mesh_path and mat.resource_path==r.source_material_path and array_hash(m)==r.source_array_hash)
            ck(l.name+" "+tier+" exact original LOD range and mesh local transform",is_equal_approx(n.visibility_range_begin,r.original_lod_begin_m)and is_equal_approx(n.visibility_range_end,r.original_lod_end_m)and n.transform.is_equal_approx(Transform3D.IDENTITY));mats.append(mat)
            var vv=points(n);var contacts=[];var missed=0;var under=0;var minmm=INF;var maxmm=-INF;var proxy_miss=0;var dt_count=0
            for v in vv.values():
                var gp=n.to_global(v);var hit=surface.intersect_segment(gp+Vector3.UP*.2,gp-Vector3.UP*.2)
                if hit.is_empty():missed+=1;continue
                var d=(gp.y-hit.position.y)*1000.;minmm=min(minmm,d);maxmm=max(maxmm,d)
                if d<-.025:under+=1
                if abs(v.y)<=.000075:
                    if abs(d)<=.075:
                        contacts.append(v);var proxy=space.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.13,gp-Vector3.UP*.13));if proxy.is_empty()or abs(proxy.position.y-gp.y)>.00012:proxy_miss+=1
                    else:dt_count+=1
            ck(l.name+" "+tier+" all actual source vertices above original receiver, all original physical foot contacts exact",missed==0 and under==0 and proxy_miss==0 and dt_count==0 and contacts.size()==int(r.grade_foot_vertices)and contacts.size()>0)
            # Actual original source child is moved and restored, sample up to eight distinct real original foot vertices. Full positive support tested all vertices above.
            var sampled=[];var stride=max(1,int(floor(contacts.size()/8.)))
            for i in range(0,contacts.size(),stride):
                if sampled.size()>=8:break
                sampled.append(contacts[i])
            var controls=[]
            for dz in [0.,4.,-2.,0.]:
                node.transform=t0;node.position.y+=dz*.001;node.force_update_transform();n.force_update_transform();var valid=0;var wrong=0
                for pt in sampled:
                    var gp=n.to_global(pt);var hit=surface.intersect_segment(gp+Vector3.UP*.18,gp-Vector3.UP*.18);var rh=space.intersect_ray(PhysicsRayQueryParameters3D.create(gp+Vector3.UP*.12,gp-Vector3.UP*.12))
                    if hit.is_empty()or rh.is_empty():wrong+=1;continue
                    var dm=(gp.y-hit.position.y)*1000.;var dp=(gp.y-rh.position.y)*1000.
                    if abs(dm-dz)<.075 and abs(dp-dz)<.12:valid+=1
                    else:wrong+=1
                ck(l.name+" "+tier+" actual moved source contact/grade proxy control "+str(dz),sampled.size()>0 and valid==sampled.size()and wrong==0);controls.append({"actual_offset_mm":dz,"actual_control_samples":sampled.size(),"valid":valid,"wrong":wrong})
            node.transform=t0;node.force_update_transform();n.force_update_transform();var bb=n.global_transform*m.get_aabb();bound=bb if first else bound.merge(bb);first=false
            detail[tier]={"actual_original_native_triangles":r.triangles,"actual_all_unique_source_vertices":vv.size(),"expected_physical_foot_vertices":r.grade_foot_vertices,"actual_supported_foot_vertices":contacts.size(),"actual_direct_receiver_misses":missed,"actual_under_receiver_count":under,"actual_contact_off_level":dt_count,"actual_proxy_contact_errors":proxy_miss,"actual_clearance_mm":[minmm,maxmm],"actual_displacement_controls":controls,"source_array_hash":r.source_array_hash,"original_lod_begin_end":[n.visibility_range_begin,n.visibility_range_end]}
        ck(l.name+" original paired LOD material actual resource shared identity",mats[0]==mats[1]);result[l.name]=detail
    var pairs={}
    for i in range(3):
        for k in range(i+1,3):
            var x=o.get_child(i)as Node3D;var y=o.get_child(k)as Node3D;var tr=y.transform;var key=x.name+"__"+y.name;var mixed={}
            for t1 in ["Near","Far"]:
                for t2 in ["Near","Far"]:
                    var a=x.get_node(t1)as MeshInstance3D;var b=y.get_node(t2)as MeshInstance3D;var ha=hull(a);var hb=hull(b);var d=sep(ha,hb)*1000.;var before=Geometry2D.intersect_polygons(ha,hb);var move=center(ha)-center(hb);y.global_position+=Vector3(move.x,0,move.y);y.force_update_transform();b.force_update_transform();var wrong=Geometry2D.intersect_polygons(ha,hull(b));y.transform=tr;y.force_update_transform();b.force_update_transform();var after=Geometry2D.intersect_polygons(ha,hull(b));var s=t1+"/"+t2;ck(key+" "+s+" actual disjoint mixed original LOD plan hull",d>1. and before.is_empty());ck(key+" "+s+" actual moved overlapping original subtree negative",not wrong.is_empty());ck(key+" "+s+" actual restored disjoint plan hull",after.is_empty());mixed[s]={"actual_separation_lower_bound_mm":d,"original_polygon_intersection_count":before.size(),"actual_overlap_control_count":wrong.size(),"actual_restored_intersection_count":after.size()}
            pairs[key]=mixed
    var out={"asset_id":cfg.asset_id,"scope":"Actual new original native source-component placement. Original receiver grade and separate native proxy verified; no visual/AAA or integration claim; full original held dependency quality unchanged.","checks":checks.duplicate(true),"failed":failed.duplicate(),"count":checks.size(),"actual_source_scene_paths":source_paths,"actual_original_component_geometry":result,"actual_all_mixed_LOD_pair_hulls":pairs,"actual_world_bounds_min_max_m":[a3(bound.position),a3(bound.end)],"actual_local_footprint_width_depth_m":[bound.size.x,bound.size.z],"no_new_component_mesh_material_or_collision_body":true};root.remove_child(o);o.queue_free();await process_frame;await physics_frame;return out
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://assembled-layouts.json"));var original=JSON.parse_string(FileAccess.get_file_as_string("res://source-native-hulls.json")).sources;var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);await process_frame;await physics_frame;await physics_frame;var surface=floor.get_node("Near").mesh.generate_triangle_mesh();var space=floor.get_world_3d().direct_space_state;var output={"engine":Engine.get_version_info().string,"actual_existing_receiver_native_triangles":floor.get_node("Near").mesh.get_faces().size()/3,"assets":{},"new_component_mesh_bytes":0,"new_component_texture_bytes":0};var total=0;var failures=0
    for a in cfg.assets:
        var r=await check_assembly(a,original,surface,space);output.assets[a.asset_id]=r;total+=r.count;failures+=r.failed.size();print("RAPID_NATIVE_DRAFT ",a.asset_id," ",r.count-r.failed.size(),"/",r.count," failing ",r.failed)
    output.actual_family_checks_total=total;output.actual_family_failed_count=failures;var f=FileAccess.open(OS.get_environment("RAPID_ASSEMBLY_RESULT"),FileAccess.WRITE);f.store_string(JSON.stringify(output));f.close();quit(0 if failures==0 else 3)
