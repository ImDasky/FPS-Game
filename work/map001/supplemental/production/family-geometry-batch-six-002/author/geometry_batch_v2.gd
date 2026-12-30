extends SceneTree
# Data-driven current family geometry interface QA. This is not a replacement for variation-specific source, exact receiver or actual established optical tests.
var profile:Dictionary
var output:Dictionary={}
var checks:Array=[]
var debt:Array=[]
func ck(label:String,passed:bool,observed:Variant=null)->void:
    checks.append({"name":label,"pass":passed,"observed":observed})
func v3(q)->Vector3:return Vector3(float(q[0]),float(q[1]),float(q[2]))
func v2(q)->Vector2:return Vector2(float(q[0]),float(q[1]))
func arr3(q:Vector3)->Array:return [q.x,q.y,q.z]
func arr2(q:Vector2)->Array:return [q.x,q.y]
func _initialize()->void:call_deferred("run")
func exact_source_body(path:String,expected:String)->bool:
    return FileAccess.file_exists(path) and FileAccess.get_sha256(path)==expected
func mesh_hash(a:Array)->String:
    var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(var_to_bytes(a[Mesh.ARRAY_VERTEX]));h.update(var_to_bytes(a[Mesh.ARRAY_INDEX]));h.update(var_to_bytes(a[Mesh.ARRAY_TEX_UV]));h.update(var_to_bytes(a[Mesh.ARRAY_NORMAL]));return h.finish().hex_encode()
func mesh_record(m:MeshInstance3D,key:String,expected:Dictionary)->Dictionary:
    var mesh=m.mesh as ArrayMesh
    ck(key+" actual mesh raw source path",mesh!=null and mesh.resource_path=="res://"+expected.mesh_path and exact_source_body("res://"+expected.mesh_path,expected.exact_source_sha256))
    if mesh==null:return {}
    var surfaces=mesh.get_surface_count()
    ck(key+" actual source object-group surface count",surfaces==int(expected.expected_source_component_groups),{"native_surfaces":surfaces,"raw_source_object_groups":expected.expected_source_component_groups})
    var finite=true;var ulo=Vector2(INF,INF);var uhi=Vector2(-INF,-INF);var lo=Vector3(INF,INF,INF);var hi=Vector3(-INF,-INF,-INF);var valid_index=true;var complete=true;var tangent_ok=true;var degenerate_uv=0;var degenerate_geom=0;var triangles_count=0;var vertex_count=0;var uv_count=0;var normal_count=0;var tangent_count=0;var surface_hashes=[];var primitive=true;var surface_records=[]
    for surf in range(surfaces):
        primitive=primitive and mesh.surface_get_primitive_type(surf)==Mesh.PRIMITIVE_TRIANGLES
        var a=mesh.surface_get_arrays(surf);var vertices:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var normals:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var tangent:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ids:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        var valid=true
        for i in ids:
            if i<0 or i>=vertices.size():valid=false
        valid_index=valid_index and valid and ids.size()%3==0 and ids.size()>0
        var ok=vertices.size()==uv.size() and vertices.size()==normals.size() and tangent.size()==4*vertices.size()
        complete=complete and ok;vertex_count+=vertices.size();uv_count+=uv.size();normal_count+=normals.size();tangent_count+=tangent.size();triangles_count+=int(ids.size()/3.);surface_hashes.append(mesh_hash(a));surface_records.append({"surface":surf,"native_vertices":vertices.size(),"native_triangles":ids.size()/3,"actual_arrays_complete":ok,"actual_index_valid":valid})
        if not ok or not valid:continue
        for i in range(vertices.size()):
            var q=m.transform*vertices[i];lo=lo.min(q);hi=hi.max(q);ulo=ulo.min(uv[i]);uhi=uhi.max(uv[i]);finite=finite and q.is_finite() and uv[i].is_finite() and normals[i].is_finite() and abs(normals[i].length()-1.)<.005
        for t in tangent:
            if not is_finite(t):tangent_ok=false
        for j in range(0,ids.size(),3):
            var a0=ids[j];var b0=ids[j+1];var c0=ids[j+2]
            if abs((uv[b0]-uv[a0]).cross(uv[c0]-uv[a0]))<float(profile.uv_zero_area_threshold):degenerate_uv+=1
            if (vertices[b0]-vertices[a0]).cross(vertices[c0]-vertices[a0]).length_squared()<1e-24:degenerate_geom+=1
    ck(key+" all actual indexed triangle surfaces and complete UV/normal/tangent arrays",primitive and complete and valid_index and triangles_count==int(expected.expected_triangles),{"triangles":triangles_count,"vertices":vertex_count,"uv":uv_count,"normal":normal_count,"tangent_scalars":tangent_count})
    if not complete or not valid_index:return {}
    ck(key+" finite source positions/normals/UV/tangents with nondegenerate actual geometry",finite and tangent_ok and degenerate_geom==0,degenerate_geom)
    ck(key+" documented native tiling/graphic UV extents",ulo.distance_to(v2(expected.expected_source_native_uv_min))<profile.uv_extent_tolerance and uhi.distance_to(v2(expected.expected_source_native_uv_max))<profile.uv_extent_tolerance,{"min":arr2(ulo),"max":arr2(uhi),"policy":expected.uv_policy})
    ck(key+" existing source UV degenerate count reproduced; not quality approval",degenerate_uv==int(expected.original_source_uv_zero_area_triangles),{"observed":degenerate_uv,"original_source":expected.original_source_uv_zero_area_triangles})
    if degenerate_uv>0:debt.append({"role":key,"issue":"Inherited actual zero-area UV triangles; compatibility check not a repaired or quality-approved UV unwrap. Keep variation-specific art/normal review.","native_count":degenerate_uv,"original_source_count":expected.original_source_uv_zero_area_triangles})
    ck(key+" original role scale and local shape bounds",lo.distance_to(v3(expected.expected_local_min_m))<profile.shape_bounds_tolerance_m and hi.distance_to(v3(expected.expected_local_max_m))<profile.shape_bounds_tolerance_m,{"min_m":arr3(lo),"max_m":arr3(hi)})
    ck(key+" local pivot/axis identity",m.transform.is_equal_approx(Transform3D.IDENTITY))
    return {"role":expected.role,"tier":expected.tier,"actual_mesh_path":mesh.resource_path,"actual_native_geometry_hash":JSON.stringify(surface_hashes).sha256_text(),"triangles":triangles_count,"native_surface_records":surface_records,"native_bounds_min_m":arr3(lo),"native_bounds_max_m":arr3(hi),"native_uv_min":arr2(ulo),"native_uv_max":arr2(uhi),"uv_degenerate":degenerate_uv,"material_path":m.material_override.resource_path if m.material_override else ""}
# Direct indexed native source faces, not PhysicsServer proxy. Scale to millimetres to avoid small-source numerical seam bias.
func triangles(m:MeshInstance3D)->PackedVector3Array:
    var f=m.mesh.get_faces();var out=PackedVector3Array();out.resize(f.size())
    for i in range(f.size()):out[i]=m.to_global(f[i])*profile.direct_surface_world_m_to_mm
    return out
func direct_hit(f:PackedVector3Array,a:Vector3,b:Vector3)->Variant:
    var start=a*profile.direct_surface_world_m_to_mm;var end=b*profile.direct_surface_world_m_to_mm;var best:Variant=null;var dist=INF
    for i in range(0,f.size(),3):
        var q=Geometry3D.segment_intersects_triangle(start,end,f[i],f[i+1],f[i+2])
        if q!=null:
            var d=start.distance_squared_to(q)
            if d<dist:dist=d;best=q/profile.direct_surface_world_m_to_mm
    return best
func proxy_hit(n:Node3D,a:Vector3,b:Vector3,mask:int)->Variant:
    var q=n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
    return q.get("position") if not q.is_empty() else null
func probe_result(p:Variant,axis:int,target:float,tol:float)->bool:
    return p!=null and abs(p[axis]-target)<tol
func seat_segment(point:Array,axis:int,shift:float=0.)->Array:
    var a=v3(point);var b=v3(point);a[axis]=-.03;b[axis]=shift+.008;return [a,b]
func collision_data_valid(shape:Shape3D)->bool:
    if shape is ConvexPolygonShape3D:
        if shape.points.size()<4:return false
        for v in shape.points:
            if not v.is_finite():return false
        return true
    if shape is ConcavePolygonShape3D:
        var f=shape.get_faces();if f.size()<3 or f.size()%3!=0:return false
        for v in f:
            if not v.is_finite():return false
        return true
    if shape is BoxShape3D:return shape.size.is_finite() and shape.size.x>0 and shape.size.y>0 and shape.size.z>0
    return false
func run_asset(p:Dictionary)->Dictionary:
    var began=Time.get_ticks_usec();checks=[];debt=[];var sc=load("res://"+p.scene_path)as PackedScene
    ck("actual source scene loaded",sc!=null and FileAccess.file_exists("res://"+p.scene_path))
    if sc==null:return {"checks":checks.duplicate(true),"failed":["actual source scene loaded"],"quality_debt":[]}
    var n=sc.instantiate()as Node3D;root.add_child(n);await process_frame;await physics_frame;await physics_frame
    ck("asset original identity and authored root pivot",n.get_meta("asset_id")==p.asset_id and n.transform.is_equal_approx(Transform3D.IDENTITY))
    ck("natively passive static dressing",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    var results={};var total={"Near":0,"Far":0};var mats={};var roles_seen=n.find_children("*","MeshInstance3D",true,false)
    ck("exact native family role node count",roles_seen.size()==p.roles.size(),roles_seen.size())
    for key in p.roles:
        var expected=p.roles[key];var role=n.get_node_or_null(key)as MeshInstance3D;ck(key+" expected actual role",role!=null)
        if role==null:continue
        var r=mesh_record(role,key,expected);results[key]=r
        if r.is_empty():continue
        total[expected.tier]+=r.triangles
        var lod=p.lod[0 if expected.tier=="Near"else 1]
        ck(key+" original authored LOD swap/range (not renderer culling)",is_equal_approx(role.visibility_range_begin,float(lod[0]))and is_equal_approx(role.visibility_range_end,float(lod[1]))and role.visibility_range_begin_margin==0 and role.visibility_range_end_margin==0 and role.visibility_range_fade_mode==0,[role.visibility_range_begin,role.visibility_range_end])
        var mat=role.material_override as StandardMaterial3D
        var applicable=mat!=null and mat.resource_path=="res://"+expected.material_path
        if mat!=null:
            for channel in expected.required_pbr_channels:applicable=applicable and mat.get(channel)!=null
        ck(key+" same authored material path and all exact applicable PBR",applicable,expected.required_pbr_channels)
        if mat!=null:
            if mats.has(expected.role):ck(expected.role+" shared actual near/far material resource identity",mats[expected.role]==mat)
            else:mats[expected.role]=mat
            if p.print_sizes.has(expected.role):
                var ps=p.print_sizes[expected.role];ck(key+" original graphic texture dimensions",mat.albedo_texture!=null and mat.albedo_texture.get_width()==ps[0]and mat.albedo_texture.get_height()==ps[1])
            if p.asset_id=="B-STREETLIGHT-003":ck(key+" original passive nonemissive surface",not mat.emission_enabled)
    ck("actual expected source triangle totals and established original per-asset Far budget",total.Near==p.expected_total_triangles.Near and total.Far==p.expected_total_triangles.Far and total.Far<=total.Near*p.far_max_ratio,total)
    var body=n.get_node_or_null(p.collision.body_path)as StaticBody3D;ck("specific actual static collision count and layer/mask",body!=null and body.get_child_count()==p.collision.shape_types.size()and body.collision_layer==p.collision.layer and body.collision_mask==p.collision.mask,body.get_child_count()if body else -1)
    if body!=null:
        for s in p.collision.shape_types:
            var c=body.get_node_or_null(s)as CollisionShape3D
            ck(s+" exact typed actual native static shape data",c!=null and c.shape!=null and not c.disabled and c.shape.get_class()==p.collision.shape_types[s]and collision_data_valid(c.shape),c.shape.get_class()if c and c.shape else "")
    var axis=int(p.seat_axis);var tol=float(profile.seat_plane_tolerance_m);var seat={}
    for tier in ["Near","Far"]:
        var m=n.get_node(tier+"_"+p.seat_role)as MeshInstance3D;seat[tier]=triangles(m)
        for point in p.seat_points:
            var seg=seat_segment(point,axis);var q=direct_hit(seat[tier],seg[0],seg[1]);ck(tier+" direct actual indexed mounting plane "+str(point),probe_result(q,axis,0.,tol),arr3(q)if q!=null else null)
    for point in p.seat_points:
        var seg=seat_segment(point,axis);var q=proxy_hit(n,seg[0],seg[1],int(p.collision.layer));ck("separate actual native static proxy seat "+str(point),probe_result(q,axis,0.,tol),arr3(q)if q!=null else null)
    for varprobe in p.distinct_probes:
        for tier in ["Near","Far"]:
            var faces=PackedVector3Array()
            if varprobe.role=="all":
                for node_key in p.roles:
                    if p.roles[node_key].tier==tier:faces.append_array(triangles(n.get_node(node_key)))
            else:faces=triangles(n.get_node(tier+"_"+varprobe.role))
            var q=direct_hit(faces,v3(varprobe.start),v3(varprobe.end))
            if varprobe.get("expect_empty",false):ck(tier+" distinct actual open geometry "+varprobe.name,q==null,arr3(q)if q!=null else null)
            else:
                var i=int(varprobe.axis);ck(tier+" distinct direct geometry "+varprobe.name,q!=null and q[i]>=varprobe.range[0]and q[i]<=varprobe.range[1],arr3(q)if q!=null else null)
    if p.has("distinct_role_z_span_m"):
        var e=p.distinct_role_z_span_m
        for t in ["Near","Far"]:
            var r=results.get(t+"_"+e.role,{});var zspan=r.native_bounds_max_m[2]-r.native_bounds_min_m[2] if r.has("native_bounds_max_m") else -1.;ck(t+" true original emblem depth span",zspan>=e.min and zspan<=e.max,zspan)
    # Actual translated source geometry and actual proxy with fixed reference plane. This is NOT a substitute for existing Wicklow/grade receiver tests.
    var pos=n.position;pos[axis]+=p.negative_shift_m;n.position=pos;await physics_frame;await physics_frame
    var seg=seat_segment(p.seat_points[0],axis,p.negative_shift_m)
    var wrong=direct_hit(triangles(n.get_node("Near_"+p.seat_role)),seg[0],seg[1]);var wrongproxy=proxy_hit(n,seg[0],seg[1],int(p.collision.layer))
    ck("actual displaced source geometry negative, fixed mount plane must reject",probe_result(wrong,axis,p.negative_shift_m,tol)and not probe_result(wrong,axis,0.,tol),arr3(wrong)if wrong!=null else null)
    ck("separate actual displaced proxy negative",probe_result(wrongproxy,axis,p.negative_shift_m,tol)and not probe_result(wrongproxy,axis,0.,tol),arr3(wrongproxy)if wrongproxy!=null else null)
    n.position=Vector3.ZERO;await physics_frame;await physics_frame
    var restoreseg=seat_segment(p.seat_points[0],axis);var restored=direct_hit(triangles(n.get_node("Near_"+p.seat_role)),restoreseg[0],restoreseg[1]);var restoredproxy=proxy_hit(n,restoreseg[0],restoreseg[1],int(p.collision.layer));ck("actual original mounting plane and proxy restored",probe_result(restored,axis,0.,tol)and probe_result(restoredproxy,axis,0.,tol))
    var hash_parts=[]
    for key in results:
        if results[key].has("actual_native_geometry_hash"):hash_parts.append(results[key].actual_native_geometry_hash)
    var signature=JSON.stringify(hash_parts).sha256_text();var fail=checks.filter(func(q):return not q.pass)
    var out={"asset_id":p.asset_id,"family_interface":p.family_interface,"scope":"Native source shape/UV/LOD/collision and exact direct plane checks only. Actual registered object receiver tests and optical quality remain separate.","checks":checks.duplicate(true),"failed":fail,"quality_debt":debt.duplicate(true),"native_role_records":results,"totals":total,"actual_native_geometry_signature":signature,"elapsed_us":Time.get_ticks_usec()-began,"old_specialized_native_receipt_passed":p.original_native_receipt_passed}
    root.remove_child(n);n.queue_free();await process_frame;await physics_frame
    return out
func run_special(asset:Dictionary,pins:Dictionary,paths:Dictionary)->Dictionary:
    var sid=asset.asset_id;var spec:Dictionary={}
    for s in pins.specialized:
        if s.asset_id==sid:spec=s;break
    var local=paths[sid];var source_path=local.specialized_script_local;var original=FileAccess.get_file_as_string(source_path)
    var original_verified=exact_source_body(source_path,spec.source_script_sha256) and exact_source_body(local.prior_receipt_local,spec.old_native_receipt.sha256)
    if not original_verified:return {"failed":["exact retained original validator / receipt body missing"],"original_script_verified":false,"passed":0,"expected":spec.old_gate_count}
    var adapted="";var gate_body_lines_original=[];var gate_body_lines_adapted=[]
    for line in original.split("\n"):
        if line.begins_with("extends SceneTree"):
            adapted+="extends Node\nvar root:Node3D\n";continue
        if line.begins_with("func _initialize()"):continue
        if line.contains('FileAccess.open("res://') and line.contains('FileAccess.WRITE'):continue
        if line.strip_edges().begins_with("f.store_string("):continue
        var s=line.replace("await process_frame","await get_tree().process_frame").replace("await physics_frame","await get_tree().physics_frame").replace('load("res://PF_ExactWicklowCollisionReceiver.tscn")','load(OS.get_environment("FAMILY_EXACT_RECEIVER_ABS"))').replace("quit(1);return","return").replace("quit(1 if fails else 0)","return")
        if line.contains("gate("):
            gate_body_lines_original.append(line)
            gate_body_lines_adapted.append(s)
        adapted+=s+"\n"
    var gate_lines_unchanged=gate_body_lines_original==gate_body_lines_adapted
    if not gate_lines_unchanged:return {"failed":["original actual named gate lines unexpectedly changed"],"original_script_verified":true,"passed":0,"expected":spec.old_gate_count}
    var g=GDScript.new();g.source_code=adapted;var err=g.reload()
    if err!=OK:return {"failed":["adapter compile error "+str(err)],"original_script_verified":true,"gate_lines_unchanged":gate_lines_unchanged,"expected":spec.old_gate_count,"passed":0,"adapter_sha256":adapted.sha256_text()}
    var host=Node3D.new();root.add_child(host);var adapter=Node.new();adapter.set_script(g);adapter.set("root",host);root.add_child(adapter)
    var begin=Time.get_ticks_usec();await adapter.call("run")
    var gates=adapter.get("gates");var names=[];var failures=[]
    for r in gates:
        names.append(r.name)
        if not r.pass:failures.append(r.name)
    var old=JSON.parse_string(FileAccess.get_file_as_string(local.prior_receipt_local));var old_names=[]
    for r in old.gates:old_names.append(r.name)
    var same=names==old_names and names==spec.old_gate_names
    var result={"original_script_verified":true,"original_script_sha256":spec.source_script_sha256,"original_gate_lines_unchanged":gate_lines_unchanged,"actual_named_gate_sequence_equals_original_receipt":same,"adapter_sha256":adapted.sha256_text(),"actual_named_gates":gates.duplicate(true),"failed":failures.duplicate(),"passed":gates.size()-failures.size(),"expected":spec.old_gate_count,"actual":gates.size(),"elapsed_us":Time.get_ticks_usec()-begin}
    if not same:result.failed.append("exact prior gate name/order mismatch")
    if gates.size()!=spec.old_gate_count:result.failed.append("exact prior gate count mismatch")
    root.remove_child(adapter);root.remove_child(host);adapter.queue_free();host.queue_free();await process_frame;await physics_frame;await physics_frame
    return result
func uv_degenerate_count(a:Array)->int:
    var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX];var count=0
    for j in range(0,idx.size(),3):
        if abs((u[idx[j+1]]-u[idx[j]]).cross(u[idx[j+2]]-u[idx[j]]))<profile.uv_zero_area_threshold:count+=1
    return count
func run_negative_controls(config:Dictionary)->Dictionary:
    # Actual original raw body intentionally omitted only from this separate scratch witness; exact scene and existing import sidecar remain present.
    var orig="res://"+config.missing_control.original_fixture_path;var rpath=config.missing_control.actual_omitted_absolute_path;var side=config.missing_control.actual_preserved_sidecar_absolute_path;var sc=config.missing_control.actual_original_scene_copy_absolute_path
    var original_exact=exact_source_body(orig,config.missing_control.original_sha256);var side_exact=exact_source_body(side,config.missing_control.sidecar_sha256);var scene_exact=exact_source_body(sc,config.missing_control.scene_sha256);var source_reference=FileAccess.get_file_as_string(sc).contains(orig)
    var missing_detected=original_exact and side_exact and scene_exact and source_reference and not FileAccess.file_exists(rpath) and not exact_source_body(rpath,config.missing_control.original_sha256)
    # Actual native source array copies: change UV of a real valid triangle, and separately translate actual source vertices.
    var mesh=load(orig)as ArrayMesh
    var a=mesh.surface_get_arrays(0);var idx:PackedInt32Array=a[Mesh.ARRAY_INDEX];var u:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var chosen=-1
    for i in range(0,idx.size(),3):
        if abs((u[idx[i+1]]-u[idx[i]]).cross(u[idx[i+2]]-u[idx[i]]))>1e-6:chosen=i;break
    var uv_copy=a.duplicate();var mutated_uv=u.duplicate();mutated_uv[idx[chosen+1]]=mutated_uv[idx[chosen]];mutated_uv[idx[chosen+2]]=mutated_uv[idx[chosen]];uv_copy[Mesh.ARRAY_TEX_UV]=mutated_uv;var uv_mesh=ArrayMesh.new();uv_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,uv_copy)
    var original_uv_count=uv_degenerate_count(a);var mutated_uv_count=uv_degenerate_count(uv_mesh.surface_get_arrays(0));var uv_detected=mutated_uv_count>original_uv_count
    var geom_copy=a.duplicate();var positions:PackedVector3Array=a[Mesh.ARRAY_VERTEX].duplicate()
    for i in range(positions.size()):positions[i].x+=.025
    geom_copy[Mesh.ARRAY_VERTEX]=positions;var moved=ArrayMesh.new();moved.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,geom_copy)
    var original_surface=ArrayMesh.new();original_surface.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,a);var delta=moved.get_aabb().position-original_surface.get_aabb().position;var geom_detected=abs(delta.x-.025)<.00001 and delta.length()>profile.shape_bounds_tolerance_m
    var unchanged=uv_degenerate_count(mesh.surface_get_arrays(0))==original_uv_count and exact_source_body(orig,config.missing_control.original_sha256)
    return {"actual_raw_source_omission_detected_despite_preserved_import_sidecar":missing_detected,"actual_uv_collapse_copy_detected":uv_detected,"actual_vertex_geometry_displacement_copy_detected":geom_detected,"exact_original_raw_and_native_uv_unchanged":unchanged,"actual_confirmed_source_missing_raw_path":rpath,"exact_preserved_scene_reference":source_reference,"original_native_uv_bad_count":original_uv_count,"mutated_native_uv_bad_count":mutated_uv_count,"actual_copied_native_aabb_delta_m":arr3(delta),"chosen_nonzero_source_triangle_index":chosen,"pass":missing_detected and uv_detected and geom_detected and unchanged}
func run()->void:
    profile=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("FAMILY_PROFILE_JSON")));var pins=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("FAMILY_SPECIALIZED_JSON")));var config=JSON.parse_string(FileAccess.get_file_as_string(OS.get_environment("FAMILY_RUN_CONFIG_JSON")));var paths=config.local_paths;var result={"engine":Engine.get_version_info().string,"assets":{},"specialized_exact_gate_replays":{},"scope":"Extended actual geometry family compatibility and exact original specialized gate-body replay in one shared imported host. No source mutation, visuals, GPU or approval."}
    for p in profile.assets:
        result.assets[p.asset_id]=await run_asset(p)
        result.specialized_exact_gate_replays[p.asset_id]=await run_special(p,pins,paths)
    var seen={};var failures=0;var count=0;var spec_count=0;var spec_fails=0
    for a in result.assets.values():
        count+=a.checks.size();failures+=a.failed.size();seen[a.get("actual_native_geometry_signature","")]=true
    for a in result.specialized_exact_gate_replays.values():
        spec_count+=a.get("actual",0);spec_fails+=a.failed.size()
    result.actual_different_geometry_signatures=seen.size();result.asset_checks_total=count;result.failed_total=failures;result.specialized_gate_count=spec_count;result.specialized_gate_fails=spec_fails;result.distinct_geometry_signatures=(seen.size()==result.assets.size());result.negative_controls=run_negative_controls(config)
    var path=OS.get_environment("FAMILY_PROFILE_RESULT");var file=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(result));file.close();print("FAMILY_SIX_GEOMETRY ",result.assets.size()," ",count-failures,"/",count," special ",spec_count-spec_fails,"/",spec_count," negative ",result.negative_controls.pass);quit(0 if failures==0 and spec_fails==0 and result.distinct_geometry_signatures and result.negative_controls.pass else 3)
