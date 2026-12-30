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
func translated_hull(a:PackedVector2Array,v:Vector2)->PackedVector2Array:
    var b=PackedVector2Array();for q in a:b.append(q+v)
    return b
func foot_scan(node:Node3D,feet:Dictionary,surface,space,full:bool)->Dictionary:
    var out={};var total=0;var miss=0;var under=0;var proxy=0;var maxmm=-INF;var minmm=INF;var contact_bad=0
    for t in ["Near","Far"]:
        var m=node.get_node(t)as MeshInstance3D;var pp=feet[t]if not full else points(m).values();var bad=[];var foot=0;var miss0=0;var under0=0;var proxy0=0;var lo=INF;var hi=-INF;var hi_foot=-INF;var lo_foot=INF
        for p in pp:
            var foot_v=abs(p.y)<=.000075
            var g=m.to_global(p);var h=surface.intersect_segment(g+Vector3.UP*.2,g-Vector3.UP*.2)
            if h.is_empty():miss0+=1;continue
            var d=(g.y-h.position.y)*1000.;lo=min(lo,d);hi=max(hi,d)
            if d<-.025:under0+=1
            if foot_v:
                hi_foot=max(hi_foot,d);lo_foot=min(lo_foot,d)
                if abs(d)<=.075:
                    foot+=1
                    if full:
                        var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(g+Vector3.UP*.13,g-Vector3.UP*.13));if ph.is_empty()or abs(ph.position.y-g.y)>.00012:proxy0+=1
                else:bad.append({"source_local_m":a3(p),"world_m":a3(g),"actual_clearance_mm":d,"receiver_y_m":h.position.y})
        total+=feet[t].size();contact_bad+=feet[t].size()-foot;miss+=miss0;under+=under0;proxy+=proxy0;maxmm=max(maxmm,hi_foot);minmm=min(minmm,lo_foot)
        out[t]={"expected_original_source_feet":feet[t].size(),"actual_supported_feet":foot,"under_prior_limit":under0,"receiver_misses":miss0,"proxy_errors":proxy0,"all_vertex_count":pp.size(),"actual_near_grade_source_clearance_mm":[lo_foot,hi_foot],"all_source_clearance_mm":[lo,hi],"exact_failed_source_points":bad}
    return {"valid":contact_bad==0 and miss==0 and under==0 and proxy==0,"strict_actual_foot_total":total,"strict_actual_foot_failed":contact_bad,"actual_without_receiver":miss,"actual_under_minus_0p025mm":under,"actual_proxy_errors":proxy,"foot_clearance_mm":[minmm,maxmm],"actual_tiers":out}
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://assembled-layouts.json")).assets[2];var oldref=JSON.parse_string(FileAccess.get_file_as_string("res://source-native-hulls.json")).sources
    var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);var o=(load("res://"+cfg.canonical_scene_path)as PackedScene).instantiate();root.add_child(o);o.position=v3(cfg.receiver_pivot_m);await process_frame;await physics_frame;await physics_frame
    var surface=floor.get_node("Near").mesh.generate_triangle_mesh();var space=floor.get_world_3d().direct_space_state;var t=o.get_node("Ternwick")as Node3D;var old=t.transform;var feet={};var hulls={};var original_identity=[]
    for c in o.get_children():
        var rr={};for l in ["Near","Far"]:
            var m=c.get_node(l)as MeshInstance3D;var arr=array_hash(m.mesh);var original=oldref[c.name].tiers[l];assert(arr==original.source_array_hash and m.mesh.resource_path==original.source_mesh_path and m.material_override.resource_path==original.source_material_path)
            original_identity.append({"component":c.name,"tier":l,"source_mesh":m.mesh.resource_path,"actual_source_hash":arr,"actual_original_hash":original.source_array_hash,"source_material":m.material_override.resource_path})
            rr[l]=hull(m)
            if c==t:
                var fs=[];for p in points(m).values():if abs(p.y)<=.000075:fs.append(p)
                feet[l]=fs
        hulls[c.name]=rr
    var original=foot_scan(t,feet,surface,space,true);var options=[]
    for ix in range(-16,17):
        for iz in range(-16,17):
            if ix*ix+iz*iz<=256 and not(ix==0 and iz==0):options.append(Vector2i(ix,iz))
    options.sort_custom(func(a,b):var da=a.length_squared();var db=b.length_squared();return a.x<b.x if da==db and a.y==b.y else (a.y<b.y if da==db else da<db))
    var counts={"candidate_grid_points_possible":options.size(),"actual_evaluated":0,"actual_gap_rejected":0,"actual_grade_foot_rejected":0,"actual_full_geometry_rejected":0};var first_rows=[];var chosen=null
    for opt in options:
        var d=Vector2(opt)*.0005;counts.actual_evaluated+=1
        var min_gap=INF;var gaps={}
        for other in ["Karswell","Ormsgate"]:
            var mixed={}
            for a1 in ["Near","Far"]:
                for b1 in ["Near","Far"]:
                    var v=sep(hulls[other][a1],translated_hull(hulls.Ternwick[b1],d))*1000.;min_gap=min(min_gap,v);mixed[a1+"/"+b1]=v
            gaps[other]=mixed
        if min_gap<4.999:
            counts.actual_gap_rejected+=1;continue
        t.transform=old;t.position+=Vector3(d.x,0.,d.y);t.force_update_transform()
        for l in ["Near","Far"]:t.get_node(l).force_update_transform()
        var row=foot_scan(t,feet,surface,space,false)
        if first_rows.size()<12:first_rows.append({"candidate_delta_xz_mm":[d.x*1000.,d.y*1000.],"actual_strict_foot_failed":row.strict_actual_foot_failed,"actual_foot_clearance_mm":row.foot_clearance_mm,"min_changed_pair_hull_gap_mm":min_gap})
        if not row.valid:counts.actual_grade_foot_rejected+=1;continue
        var all=foot_scan(t,feet,surface,space,true)
        if not all.valid:counts.actual_full_geometry_rejected+=1;continue
        # Independently recompute actual native transformed hulls for selected candidate, not only translated predictions.
        var actual_gap=INF;var actual={}
        for other in ["Karswell","Ormsgate"]:
            var mixed={}
            for a1 in ["Near","Far"]:
                for b1 in ["Near","Far"]:
                    var sep0=sep(hull(o.get_node(other).get_node(a1)),hull(t.get_node(b1)))*1000.;actual_gap=min(actual_gap,sep0);mixed[a1+"/"+b1]=sep0
            actual[other]=mixed
        if actual_gap<4.999:counts.actual_full_geometry_rejected+=1;continue
        chosen={"delta_local_m":[d.x,0.,d.y],"old_native_local_position_m":a3(old.origin),"new_actual_native_local_position_m":a3(t.position),"actual_native_complete_changed_subtree":all,"actual_min_changed_pair_hull_gap_mm":actual_gap,"actual_changed_pair_hull_gaps_mm":actual,"actual_search_grid_step_mm":.5,"actual_translation_distance_mm":d.length()*1000.};break
    t.transform=old;t.force_update_transform()
    var restored=foot_scan(t,feet,surface,space,true)
    var result={"scope":"Predeclared bounded placement-only local XZ search at fixed original exact receiver world station. No y/yaw/scale change, no modified original source geometry, same actual full source input array hashes, strict unchanged .075mm foot and minus-.025mm lower guard; original 5mm mixed LOD gap preserved within 0.001mm native float roundoff. Minimal radius-first deterministic grid search. No optical verification.","original_full_changed_subtree":original,"restored_original_full_changed_subtree":restored,"actual_original_component_native_identities":original_identity,"bounds":{"radius_mm":8,"step_mm":.5,"minimum_design_pair_gap_mm":5.,"gap_roundoff_mm":.001,"strict_foot_max_mm":.075,"strict_under_mm":-.025,"proxy_mm":.12,"vertical_translation_m":0.},"counts":counts,"first_twelve_tested_grade_rows":first_rows,"chosen":chosen}
    var f=FileAccess.open(OS.get_environment("COBBLEWICK_XZ_SEARCH_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close();print("COBBLEWICK_PLACEMENT_SEARCH ",counts," oldfootfails ",original.strict_actual_foot_failed," chosen ",chosen);quit(0 if chosen!=null else 3)
