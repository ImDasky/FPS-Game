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
func mesh_hash(a:Array)->String:
    var h=HashingContext.new();h.start(HashingContext.HASH_SHA256);h.update(var_to_bytes(a[Mesh.ARRAY_VERTEX]));h.update(var_to_bytes(a[Mesh.ARRAY_INDEX]));h.update(var_to_bytes(a[Mesh.ARRAY_TEX_UV]));h.update(var_to_bytes(a[Mesh.ARRAY_NORMAL]));return h.finish().hex_encode()
func mesh_record(m:MeshInstance3D,key:String,expected:Dictionary)->Dictionary:
    var mesh=m.mesh as ArrayMesh
    ck(key+" actual mesh raw source path",mesh!=null and mesh.resource_path=="res://"+expected.mesh_path and FileAccess.file_exists("res://"+expected.mesh_path))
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
        ck(key+" same authored material path and applicable PBR",mat!=null and mat.resource_path=="res://"+expected.material_path and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
        if mat!=null:
            if mats.has(expected.role):ck(expected.role+" shared actual near/far material resource identity",mats[expected.role]==mat)
            else:mats[expected.role]=mat
            if expected.role=="face":ck(key+" original graphic texture dimensions",mat.albedo_texture!=null and mat.albedo_texture.get_width()==p.print_size[0]and mat.albedo_texture.get_height()==p.print_size[1])
    ck("actual Far triangle count below half of actual Near",total.Far<total.Near*.5,total)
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
            var m=n.get_node(tier+"_"+varprobe.role)as MeshInstance3D;var q=direct_hit(triangles(m),v3(varprobe.start),v3(varprobe.end));var i=int(varprobe.axis);ck(tier+" distinct direct geometry "+varprobe.name,q!=null and q[i]>=varprobe.range[0]and q[i]<=varprobe.range[1],arr3(q)if q!=null else null)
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
func run()->void:
    profile=JSON.parse_string(FileAccess.get_file_as_string("res://family-profile.json"));var selected=OS.get_environment("FAMILY_PROFILE_SELECTED");var order=profile.assets;var result={"engine":Engine.get_version_info().string,"assets":{},"source_scope":"Same exact verified fixture geometry helper, batch or single. Source/area checks distinct from imported resource closure, specialized receiver and visual quality gates."}
    for p in order:
        if selected!="" and selected!=p.asset_id:continue
        result.assets[p.asset_id]=await run_asset(p)
    var signatures=[];var failures=0;var count=0
    for a in result.assets.values():
        count+=a.checks.size();failures+=a.failed.size();signatures.append(a.get("actual_native_geometry_signature",""))
    var seen={};for_signature_loop(signatures,seen);result.actual_different_geometry_signatures=seen.size();result.asset_checks_total=count;result.failed_total=failures;result.distinct_geometry_signatures=(seen.size()==result.assets.size())
    var path=OS.get_environment("FAMILY_PROFILE_RESULT");var file=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(result));file.close();print("FAMILY_GEOMETRY ",result.assets.size()," ",count-failures,"/",count," distinct ",seen.size());quit(0 if failures==0 and result.distinct_geometry_signatures else 3)
func for_signature_loop(signatures:Array,seen:Dictionary):
    for s in signatures:seen[s]=true
