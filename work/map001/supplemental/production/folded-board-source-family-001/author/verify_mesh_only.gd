extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
    checks.append({"name":n,"pass":b})
    if not b:failed.append(n)
func v3(a)->Vector3:return Vector3(a[0],a[1],a[2])
func a3(a:Vector3):return [a.x,a.y,a.z]
func _initialize():call_deferred("run")
func extrema(mesh:ArrayMesh,x:float,z:float)->Vector2:
    var lo=INF;var hi=-INF
    for s in range(mesh.get_surface_count()):
        var a=mesh.surface_get_arrays(s);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX]
        for j in range(0,ix.size(),3):
            var p=v[ix[j]];var q=v[ix[j+1]];var r=v[ix[j+2]];var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var det=ux*vz-vx*uz
            if abs(det)<1e-14:continue
            var u=((x-p.x)*vz-vx*(z-p.z))/det;var t=(ux*(z-p.z)-(x-p.x)*uz)/det
            if u>=-.0000001 and t>=-.0000001 and u+t<=1.0000001:var y=p.y+(q.y-p.y)*u+(r.y-p.y)*t;lo=min(lo,y);hi=max(hi,y)
    return Vector2(lo,hi)
func check_asset(a,surface,space):
    checks=[];failed=[];var meshes={};var receipt={};var base=v3(a.grade_pivot_m);var p0=a.actual_meshed_source
    for name in p0:
        var r=p0[name];var m=load("res://"+r.path)as ArrayMesh;meshes[name]=m
        ck(name+" direct actual native OBJ ArrayMesh loads, not whole scene",m!=null and m.resource_path=="res://"+r.path and m.get_surface_count()==1)
        if m==null:continue
        var ar=m.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var u=ar[Mesh.ARRAY_TEX_UV];var no=ar[Mesh.ARRAY_NORMAL];var ix=ar[Mesh.ARRAY_INDEX];var weld={};var uw=[];var wi=[];var bmin=Vector3(INF,INF,INF);var bmax=-bmin;var invalid=0
        ck(name+" exact authored triangles and aligned native UV/normals",ix.size()/3==r.triangles and v.size()==u.size()and u.size()==no.size())
        for j in range(v.size()):
            var p=v[j];var k=Vector3i(roundi(p.x*10000000.),roundi(p.y*10000000.),roundi(p.z*10000000.));if not weld.has(k):weld[k]=uw.size();uw.append(p)
            wi.append(weld[k]);bmin=bmin.min(p);bmax=bmax.max(p)
            if not p.is_finite()or not no[j].is_finite()or abs(no[j].length()-1.)>.003:invalid+=1
        var ed={};var ori={};var vol=0.;var min_area=INF;var min_uv=INF
        for j in range(0,ix.size(),3):
            var i0=ix[j];var i1=ix[j+1];var i2=ix[j+2];var q=v[i0];var b=v[i1];var c=v[i2];vol+=(q.x*(b.y*c.z-b.z*c.y)+q.y*(b.z*c.x-b.x*c.z)+q.z*(b.x*c.y-b.y*c.x))/6.
            min_area=min(min_area,(b-q).cross(c-q).length()*.5);min_uv=min(min_uv,abs((u[i1]-u[i0]).cross(u[i2]-u[i0]))*.5)
            for p in [[wi[i0],wi[i1]],[wi[i1],wi[i2]],[wi[i2],wi[i0]]]:
                var key=Vector2i(mini(p[0],p[1]),maxi(p[0],p[1]));ed[key]=ed.get(key,0)+1;ori[key]=ori.get(key,0)+(1 if p[0]<p[1]else -1)
        var bad_edges=0;for k in ed:if ed[k]!=2 or ori[k]!=0:bad_edges+=1
        ck(name+" actual indexed native mesh closed manifold, valid UV and normals",ed.size()==r.closed_edges and bad_edges==0 and uw.size()==r.vertices and min_area>1e-11 and min_uv>1e-13 and invalid==0)
        ck(name+" exact native source bounds and physical volume",bmin.distance_to(v3(r.bounds_m[0]))<.0000002 and bmax.distance_to(v3(r.bounds_m[1]))<.0000002 and abs(abs(vol)-r.serialized_OBJ_volume_m3)<max(.0000000002,r.serialized_OBJ_volume_m3*.00001))
        var contacts=[];var misses=0;var under=0;var off=0;var proxy=0
        for p in uw:
            var q=base+p;var hit=surface.intersect_segment(q+Vector3.UP*.2,q-Vector3.UP*.2)
            if hit.is_empty():misses+=1;continue
            var dd=(q.y-hit.position.y)*1000.;if dd<-.025:under+=1
            if abs(p.y)<=.000075:
                if abs(dd)<=.075:
                    contacts.append(p);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.12,q-Vector3.UP*.12));if ph.is_empty()or abs(ph.position.y-q.y)>.00012:proxy+=1
                else:off+=1
        ck(name+" actual standalone authored native source vertices fit actual reference receiver",misses==0 and under==0 and off==0 and proxy==0 and contacts.size()==r.grade_foot_vertices)
        var controls=[]
        if name.ends_with("_Bottom"):
            var sample=contacts.slice(0,min(8,contacts.size()))
            for dy in [0.,4.,-2.,0.]:
                var good=0
                for p in sample:
                    var q=base+p+Vector3.UP*dy*.001;var hit=surface.intersect_segment(q+Vector3.UP*.18,q-Vector3.UP*.18);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.12,q-Vector3.UP*.12))
                    if not hit.is_empty()and not ph.is_empty()and abs((q.y-hit.position.y)*1000.-dy)<.075 and abs((q.y-ph.position.y)*1000.-dy)<.12:good+=1
                ck(name+" actual translated standalone source geometry support control "+str(dy),good==sample.size()and good>0);controls.append({"offset_mm":dy,"actual_samples":sample.size(),"pass_samples":good})
        receipt[name]={"native_triangles":ix.size()/3,"native_welded_vertices":uw.size(),"native_bad_edges":bad_edges,"native_min_UV_area":min_uv,"native_abs_volume_m3":abs(vol),"native_bounds_m":[a3(bmin),a3(bmax)],"native_expected_source_foot_vertices":r.grade_foot_vertices,"native_supported_vertices":contacts.size(),"native_receiver_misses":misses,"native_under_receiver":under,"native_off_contact":off,"native_proxy_errors":proxy,"actual_translated_controls":controls}
    var probes={};var shape={}
    for tier in ["Near","Far"]:
        var top=meshes[tier+"_Top"];var bottom=meshes[tier+"_Bottom"];var core=meshes[tier+"_Core"];var rr=[]
        for q in a.source_probe_points:
            var x=q.probe_xz_m[0];var z=q.probe_xz_m[1];var h0=extrema(top,x,z);var h1=extrema(bottom,x,z);var hc=extrema(core,x,z);var valid=h0.is_finite()and h1.is_finite()and hc.is_finite()
            var g=((h0.x-hc.y)if q.type=="crest"else (hc.x-h1.y))*1000.;var opposite=((hc.x-h1.y)if q.type=="crest"else (h0.x-hc.y))*1000.;var wrong=g+(.4 if q.type=="valley"else -.4)
            ck(tier+" physical native indexed real "+q.type+" actual corrugation "+str(x),valid and abs(g)<=.04 and opposite>2.5 and abs(wrong)>.04 and (hc.y-hc.x)>.00025 and (hc.y-hc.x)<.00031 and abs((h0.y-h0.x)-.0005)<.00001 and abs((h1.y-h1.x)-.0005)<.00001)
            rr.append({"type":q.type,"source_xz_m":[x,z],"actual_top_liner_mm":[h0.x*1000.,h0.y*1000.],"actual_bottom_liner_mm":[h1.x*1000.,h1.y*1000.],"actual_core_mm":[hc.x*1000.,hc.y*1000.],"actual_target_contact_gap_mm":g,"actual_opposite_channel_opening_mm":opposite,"actual_displaced_geometry_negative_mm":wrong})
        probes[tier]=rr
        var z=a.recipe.length_m*.43;var e0=extrema(top,0.,-z);var e1=extrema(top,0.,z);var e2=extrema(top,0.,0.);var want=e0.y>.015 and e1.y>.020 and e2.y<.005 if a.recipe.profile=="two_returns"else e0.y<.005 and e1.y>.030 and e2.y<.005
        ck(tier+" native direct indexed source distinct physical fold profile",e0.is_finite()and e1.is_finite()and e2.is_finite()and want);shape[tier]={"first_end_top_mm":e0.y*1000.,"middle_top_mm":e2.y*1000.,"second_end_top_mm":e1.y*1000.}
    var maxerr=0.;for d in ["first_end_top_mm","middle_top_mm","second_end_top_mm"]:maxerr=max(maxerr,abs(shape.Near[d]-shape.Far[d]))
    ck("actual two native tier silhouette fold-site differences <=0.2mm",maxerr<=.2)
    return {"actual_native_fold_sites_max_near_far_mm":maxerr,"asset_id":a.asset_id,"scope":"Actual standalone native meshes and known original receiver only; candidate PackedScene and all original cardboard runtime material bindings NOT IMPORTED, BLOCKED. No visual, whole art, playable/scaled asset integration claim.","count":checks.size(),"failed":failed.duplicate(true),"checks":checks.duplicate(true),"native_standalone_meshes":receipt,"actual_indexed_corrugation_probes":probes,"actual_distinct_fold_profiles":shape}
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://folded-board-geometry-cfg.json"));var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);await process_frame;await physics_frame;await physics_frame
    var surface=floor.get_node("Near").mesh.generate_triangle_mesh();var space=floor.get_world_3d().direct_space_state;var result={"engine":Engine.get_version_info().string,"actual_native_held_source_candidates":2,"completed":0,"integrated":0,"full_native_scene_material_gate":"BLOCKED_EXACT_SOURCE_IMAGE_LOCAL_MATERIALIZATION","native_scope_total":0,"native_scope_failures":0,"assets":{}}
    for a in cfg.assets:
        var v=check_asset(a,surface,space);result.assets[a.asset_id]=v;result.native_scope_total+=v.count;result.native_scope_failures+=v.failed.size();print("FOLDED_BOARD_STANDALONE ",a.asset_id," ",v.count-v.failed.size(),"/",v.count," ",v.failed)
    var out=FileAccess.open(OS.get_environment("FOLDED_BOARD_NATIVE_RESULT"),FileAccess.WRITE);out.store_string(JSON.stringify(result));out.close();quit(0 if result.native_scope_failures==0 else 3)
