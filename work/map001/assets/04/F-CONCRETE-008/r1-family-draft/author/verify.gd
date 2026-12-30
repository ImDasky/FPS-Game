extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
    checks.append({"name":n,"pass":b})
    if not b:failed.append(n)
func v3(a)->Vector3:return Vector3(a[0],a[1],a[2])
func a3(a:Vector3):return [a.x,a.y,a.z]
# Native BVH exact edge/vertex intersections can miss a shared coplanar triangle.
# Inspect every actual native imported indexed triangle in scalar double precision.
# Top vertical intersection includes shared boundaries; a genuine height discrepancy still fails.
func indexed_top(mesh:ArrayMesh,x:float,z:float,vert_shift_m:float=0.0)->float:
    var top=-INF
    for surface in range(mesh.get_surface_count()):
        var a=mesh.surface_get_arrays(surface);var va=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX]
        for j in range(0,ix.size(),3):
            var p=va[ix[j]];var q=va[ix[j+1]];var r=va[ix[j+2]]
            var px=q.x-p.x;var pz=q.z-p.z;var rx=r.x-p.x;var rz=r.z-p.z;var det=px*rz-rx*pz
            if abs(det)<1e-14:continue
            var u=((x-p.x)*rz-rx*(z-p.z))/det;var v=(px*(z-p.z)-(x-p.x)*pz)/det
            if u>=-0.0000001 and v>=-0.0000001 and u+v<=1.0000001:top=max(top,p.y+(q.y-p.y)*u+(r.y-p.y)*v+vert_shift_m)
    return top
func _initialize():call_deferred("run")
func run():
    var src=JSON.parse_string(FileAccess.get_file_as_string("res://halecliff-source-proof.json"));var p="res://work/map001/assets/04/F-CONCRETE-008/r1-family-draft/production/F-CONCRETE-008.tscn";var o=(load(p)as PackedScene).instantiate()as Node3D
    var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);root.add_child(o);o.position=Vector3(1.42,.1,-1.27);await process_frame;await physics_frame;await physics_frame
    ck("native candidate source and no gameplay collision",o.get_meta("asset_id")=="F-CONCRETE-008" and o.get_meta("baseline_candidate_only")and not o.get_meta("integrated")and o.find_children("*","CollisionObject3D").is_empty())
    var surface=floor.get_node("Near").mesh.generate_triangle_mesh();var space=floor.get_world_3d().direct_space_state;var report={};var original_t=o.transform;var vvnear=[];var far_bvh
    for tier in ["Near","Far"]:
        var n=o.get_node(tier)as MeshInstance3D;var m=n.mesh as ArrayMesh;var mat=n.material_override as StandardMaterial3D;var a=m.surface_get_arrays(0);var orig=src[tier];var v=a[Mesh.ARRAY_VERTEX];var uv=a[Mesh.ARRAY_TEX_UV];var normals=a[Mesh.ARRAY_NORMAL];var ix=a[Mesh.ARRAY_INDEX]
        ck(tier+" native actual indexed source triangle count and finite aligned attributes",m.get_surface_count()==1 and ix.size()/3==orig.triangles and v.size()==uv.size()and v.size()==normals.size()and v.size()>0)
        var raw={};var welded=PackedInt32Array();var uniq=[];var bounds_min=Vector3(INF,INF,INF);var bounds_max=-bounds_min;var bad_norm=0
        for j in range(v.size()):
            var q=v[j];var k=Vector3i(roundi(q.x*10000000.),roundi(q.y*10000000.),roundi(q.z*10000000.))
            if not raw.has(k):raw[k]=uniq.size();uniq.append(q)
            welded.append(raw[k]);bounds_min=bounds_min.min(q);bounds_max=bounds_max.max(q)
            if not normals[j].is_finite()or abs(normals[j].length()-1.)>.002:bad_norm+=1
        var edge={};var orient={};var volume=0.;var geo_area=INF;var uv_area=INF;var bad_idx=0
        for j in range(0,ix.size(),3):
            var i0=ix[j];var i1=ix[j+1];var i2=ix[j+2];if i0<0 or i1<0 or i2<0 or max(i0,max(i1,i2))>=v.size():bad_idx+=1;continue
            geo_area=min(geo_area,(v[i1]-v[i0]).cross(v[i2]-v[i0]).length()*.5);uv_area=min(uv_area,abs((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]))*.5);volume+=v[i0].dot(v[i1].cross(v[i2]))/6.
            for pair in [[welded[i0],welded[i1]],[welded[i1],welded[i2]],[welded[i2],welded[i0]]]:
                var k=Vector2i(min(pair[0],pair[1]),max(pair[0],pair[1]));edge[k]=edge.get(k,0)+1;orient[k]=orient.get(k,0)+(1 if pair[0]<pair[1]else -1)
        var bad_edges=0;for k in edge:if edge[k]!=2 or orient[k]!=0:bad_edges+=1
        ck(tier+" actual imported welded closed oriented manifold",bad_edges==0 and edge.size()==orig.closed_oriented_edge_count and uniq.size()==orig.vertices and bad_idx==0 and geo_area>1e-10)
        ck(tier+" original authored volume, dimensions and valid UV/normal arrays",abs(abs(volume)-orig.actual_closed_volume_m3)<.0000000001 and bounds_min.distance_to(v3(orig.actual_bounds_m[0]))<.0000002 and bounds_max.distance_to(v3(orig.actual_bounds_m[1]))<.0000002 and uv_area>1e-11 and bad_norm==0)
        var maps={};var goodmaps=true;var pre="res://work/map001/assets/03/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_"
        for d in [["BaseColor",mat.albedo_texture],["NormalGL",mat.normal_texture],["Roughness",mat.roughness_texture],["AO",mat.ao_texture]]:
            var tx=d[1]as Texture2D;goodmaps=goodmaps and tx!=null and tx.resource_path==pre+d[0]+".png" and tx.get_width()==2048 and tx.get_height()==2048;maps[d[0]]={"path":tx.resource_path,"dimensions":[tx.get_width(),tx.get_height()]}
        ck(tier+" actual original PBR material source resources loaded",goodmaps and mat.normal_enabled and mat.ao_enabled and mat.metallic==0.)
        var support=[];var under=0;var missed=0;var off=0;var proxy_bad=0
        for q in uniq:
            var g=n.to_global(q);var hit=surface.intersect_segment(g+Vector3.UP*.2,g-Vector3.UP*.2)
            if hit.is_empty():missed+=1;continue
            var d=(g.y-hit.position.y)*1000.
            if d<-.025:under+=1
            if abs(q.y)<=.000075:
                if abs(d)<=.075:
                    support.append(q);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(g+Vector3.UP*.12,g-Vector3.UP*.12));if ph.is_empty()or abs(ph.position.y-g.y)>.00012:proxy_bad+=1
                else:off+=1
        ck(tier+" actual all authored foot vertices contact original sidewalk physical mesh and no penetration",support.size()==orig.actual_grade_foot_vertex_count and under==0 and missed==0 and off==0 and proxy_bad==0)
        var controls=[];var sample=support.slice(0,min(8,support.size()))
        for dy in [0.,4.,-2.,0.]:
            o.transform=original_t;o.position.y+=dy*.001;o.force_update_transform();n.force_update_transform();var good=0
            for q in sample:
                var g=n.to_global(q);var hit=surface.intersect_segment(g+Vector3.UP*.18,g-Vector3.UP*.18);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(g+Vector3.UP*.12,g-Vector3.UP*.12))
                if not hit.is_empty()and not ph.is_empty()and abs((g.y-hit.position.y)*1000.-dy)<.075 and abs((g.y-ph.position.y)*1000.-dy)<.12:good+=1
            ck(tier+" actual source translated positive/negative contact control "+str(dy),good==sample.size()and good>0);controls.append({"offset_mm":dy,"pass_samples":good,"actual_samples":sample.size()})
        o.transform=original_t;o.force_update_transform();n.force_update_transform()
        report[tier]={"triangles":ix.size()/3,"actual_welded_vertices":uniq.size(),"closed_edges":edge.size(),"bad_edges":bad_edges,"actual_min_triangle_area_m2":geo_area,"actual_min_uv_area":uv_area,"actual_abs_volume_m3":abs(volume),"actual_bounds_m":[a3(bounds_min),a3(bounds_max)],"actual_source_material":mat.resource_path,"actual_pbr_maps":maps,"actual_foot_contact_count":support.size(),"expected_foot_contact_count":orig.actual_grade_foot_vertex_count,"actual_misses":missed,"actual_under":under,"actual_off_contact":off,"actual_proxy_error":proxy_bad,"actual_displacement_controls":controls}
        if tier=="Near":vvnear=uniq
        else:far_bvh=m.generate_triangle_mesh()
    ck("original near/far shared material, exact adjacent range",o.get_node("Near").material_override==o.get_node("Far").material_override and o.get_node("Near").visibility_range_end==o.get_node("Far").visibility_range_begin)
    var near_mesh=o.get_node("Near").mesh as ArrayMesh;var far_mesh=o.get_node("Far").mesh as ArrayMesh;var near_bvh=near_mesh.generate_triangle_mesh();var diff=[];var hit_miss=0;var negative_max=0.;var boundary_bvh=[];var old_bvh_fail=0;var old_bvh_worst=0.
    for q in vvnear:
        if abs(q.x)>.025 or q.z<-.020 or q.z>.025 or q.y<.008:continue
        var direct0=indexed_top(near_mesh,q.x,q.z);var direct1=indexed_top(far_mesh,q.x,q.z);var wrong1=indexed_top(far_mesh,q.x,q.z,.004)
        var a=near_bvh.intersect_segment(Vector3(q.x,.2,q.z),Vector3(q.x,-.05,q.z));var b=far_bvh.intersect_segment(Vector3(q.x,.2,q.z),Vector3(q.x,-.05,q.z))
        if direct0==-INF or direct1==-INF:hit_miss+=1;continue
        var delta=abs(direct0-direct1)*1000.;diff.append(delta);negative_max=max(negative_max,abs(direct0-wrong1)*1000.)
        if a.is_empty()or b.is_empty():
            old_bvh_fail+=1;boundary_bvh.append({"source_actual_point_m":a3(q),"native_bvh_miss":true,"indexed_near_far_top_mm":[direct0*1000.,direct1*1000.]})
        else:
            var old_delta=abs(a.position.y-b.position.y)*1000.;old_bvh_worst=max(old_bvh_worst,old_delta)
            if old_delta>1.8:
                old_bvh_fail+=1;boundary_bvh.append({"source_actual_point_m":a3(q),"native_BVH_near_far_top_mm":[a.position.y*1000.,b.position.y*1000.],"indexed_near_far_top_mm":[direct0*1000.,direct1*1000.],"actual_native_BVH_error_mm":old_delta,"actual_indexed_error_mm":delta})
    var dmax=0.;var dsum=0.;for v in diff:dmax=max(dmax,v);dsum+=v
    ck("actual indexed native near/far interior geometry fidelity, same 1.8mm threshold and geometric 4mm translated negative",diff.size()>=20 and hit_miss==0 and dmax<=1.8 and negative_max>1.8)
    var out={"asset_id":o.get_meta("asset_id"),"engine":Engine.get_version_info().string,"scope":"Native detached decorative source geometry, physical receiver and indexed manifold checks. No visual quality, collision system, performance or integration approval. Native exact triangle BVH historical grid-edge discrepancy retained separately; source LOD indexed geometry test uses actual imported arrays, unchanged tolerance.","count":checks.size(),"failed":failed,"checks":checks,"tiers":report,"actual_near_far_interior_top_samples":diff.size(),"actual_near_far_indexed_top_misses":hit_miss,"actual_near_far_indexed_top_max_error_mm":dmax,"actual_near_far_indexed_top_mean_error_mm":dsum/max(1.,diff.size()),"four_mm_shifted_negative_max_error_mm":negative_max,"actual_native_BVH_grid_discrepancy_count":old_bvh_fail,"actual_native_BVH_worst_mm":old_bvh_worst,"actual_native_BVH_discrepancy_samples":boundary_bvh}
    var f=FileAccess.open(OS.get_environment("SPALL_NATIVE_RESULT"),FileAccess.WRITE);f.store_string(JSON.stringify(out));f.close();print("HALECLIFF_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 3)
