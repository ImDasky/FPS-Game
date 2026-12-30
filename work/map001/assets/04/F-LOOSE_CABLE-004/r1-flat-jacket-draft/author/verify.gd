extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
    checks.append({"name":n,"pass":b})
    if not b:failed.append(n)
func v3(a)->Vector3:return Vector3(a[0],a[1],a[2])
func a3(a:Vector3):return [a.x,a.y,a.z]
func _initialize():call_deferred("run")
func indexed_heights(mesh:ArrayMesh,x:float,z:float)->Array:
    var hits=[]
    for s in range(mesh.get_surface_count()):
        var a=mesh.surface_get_arrays(s);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX]
        for j in range(0,ix.size(),3):
            var p=v[ix[j]];var q=v[ix[j+1]];var r=v[ix[j+2]];var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var det=ux*vz-vx*uz
            if abs(det)<1e-14:continue
            var u=((x-p.x)*vz-vx*(z-p.z))/det;var t=(ux*(z-p.z)-(x-p.x)*uz)/det
            if u>=-.0000001 and t>=-.0000001 and u+t<=1.0000001:
                var y=p.y+(q.y-p.y)*u+(r.y-p.y)*t;var dup=false;for h in hits:if abs(h-y)<.000001:dup=true
                if not dup:hits.append(y)
    hits.sort();return hits
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://merewick-authored-source.json"));var o=(load("res://work/map001/assets/04/F-LOOSE_CABLE-004/r1-flat-jacket-draft/production/F-LOOSE_CABLE-004.tscn")as PackedScene).instantiate()as Node3D;var floor=(load("res://host/D-SIDEWALK-003.tscn")as PackedScene).instantiate();root.add_child(floor);root.add_child(o);o.position=v3(cfg.fixture_pivot_m);await process_frame;await physics_frame;await physics_frame
    ck("actual native editable candidate PackedScene, no gameplay collision",o.get_meta("asset_id")=="F-LOOSE_CABLE-004" and o.get_meta("baseline_candidate_only")and not o.get_meta("integrated")and o.find_children("*","CollisionObject3D").is_empty()and o.get_child_count()==2)
    var surface=floor.get_node("Near").mesh.generate_triangle_mesh();var space=floor.get_world_3d().direct_space_state;var report={};var meshmap={};var old=o.transform
    for tier in ["Near","Far"]:
        var node=o.get_node(tier)as MeshInstance3D;var m=node.mesh as ArrayMesh;meshmap[tier]=m;var mat=node.material_override as StandardMaterial3D;var r=cfg.tiers[tier];var ar=m.surface_get_arrays(0);var v=ar[Mesh.ARRAY_VERTEX];var u=ar[Mesh.ARRAY_TEX_UV];var no=ar[Mesh.ARRAY_NORMAL];var ix=ar[Mesh.ARRAY_INDEX];var weld={};var uw=[];var wi=[];var bmin=Vector3(INF,INF,INF);var bmax=-bmin;var invalid=0
        ck(tier+" actual exact source native indexed triangles and attributes",m.get_surface_count()==1 and ix.size()/3==r.triangles and v.size()==u.size()and u.size()==no.size())
        for j in range(v.size()):
            var p=v[j];var k=Vector3i(roundi(p.x*10000000.),roundi(p.y*10000000.),roundi(p.z*10000000.));if not weld.has(k):weld[k]=uw.size();uw.append(p)
            wi.append(weld[k]);bmin=bmin.min(p);bmax=bmax.max(p)
            if not p.is_finite()or not no[j].is_finite()or abs(no[j].length()-1.)>.003:invalid+=1
        var edge={};var ori={};var vol=0.;var ma=INF;var muv=INF
        for j in range(0,ix.size(),3):
            var i0=ix[j];var i1=ix[j+1];var i2=ix[j+2];var q=v[i0];var b=v[i1];var c=v[i2];vol+=(q.x*(b.y*c.z-b.z*c.y)+q.y*(b.z*c.x-b.x*c.z)+q.z*(b.x*c.y-b.y*c.x))/6.;ma=min(ma,(b-q).cross(c-q).length()*.5);muv=min(muv,abs((u[i1]-u[i0]).cross(u[i2]-u[i0]))*.5)
            for p in [[wi[i0],wi[i1]],[wi[i1],wi[i2]],[wi[i2],wi[i0]]]:
                var k=Vector2i(mini(p[0],p[1]),maxi(p[0],p[1]));edge[k]=edge.get(k,0)+1;ori[k]=ori.get(k,0)+(1 if p[0]<p[1]else -1)
        var bad=0;for k in edge:if edge[k]!=2 or ori[k]!=0:bad+=1
        ck(tier+" actual native welded manifold solid thin skin, valid UV normals",bad==0 and edge.size()==r.closed_edges and uw.size()==r.vertices and ma>=1e-10 and muv>=1e-13 and invalid==0)
        ck(tier+" exact serialized original source volume and bounds",abs(abs(vol)-r.serialized_OBJ_volume_m3)<.0000000002 and bmin.distance_to(v3(r.bounds_m[0]))<.0000002 and bmax.distance_to(v3(r.bounds_m[1]))<.0000002)
        var pin1="res://work/map001/assets/03/K-PLASTIC-004/r3/production/TEX_URB_RibbedGraphite_004_";var pin2="res://work/map001/assets/03/K-PLASTIC-003/production/TEX_URB_MouldLay_003_Roughness.png";var verifiedmaps=[["BaseColor",mat.albedo_texture,pin1+"BaseColor.png",Vector2i(288,192)],["MicroNormal",mat.normal_texture,pin1+"NormalGL_Micro.png",Vector2i(1152,96)],["Roughness",mat.roughness_texture,pin2,Vector2i(1024,768)]];var mapreport={}
        for d in verifiedmaps:
            var tx=d[1]as Texture2D;ck(tier+" actual original polymer "+d[0]+" texture resolves",tx!=null and tx.resource_path==d[2]and Vector2i(tx.get_width(),tx.get_height())==d[3]);mapreport[d[0]]={"path":tx.resource_path,"actual_dimensions":[tx.get_width(),tx.get_height()]}
        ck(tier+" genuine nonmetallic polymer native material, no prior sleeve shader",mat.metallic==0. and mat.normal_enabled and mat.resource_path.ends_with("MAT_URB_Merewick_OriginalPolymer.tres"))
        var contacts=[];var misses=0;var under=0;var off=0;var proxy=0
        for p in uw:
            var q=node.to_global(p);var hit=surface.intersect_segment(q+Vector3.UP*.2,q-Vector3.UP*.2)
            if hit.is_empty():misses+=1;continue
            var dd=(q.y-hit.position.y)*1000.;if dd<-.025:under+=1
            if abs(p.y)<=.000075:
                if abs(dd)<=.075:
                    contacts.append(p);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.12,q-Vector3.UP*.12));if ph.is_empty()or abs(ph.position.y-q.y)>.00012:proxy+=1
                else:off+=1
        ck(tier+" actual physical receiver no penetration, all actual grade contacts exact",misses==0 and under==0 and off==0 and proxy==0 and contacts.size()==r.actual_grade_foot_vertices)
        var sample=contacts.slice(0,min(8,contacts.size()));var controls=[]
        for dy in [0.,4.,-2.,0.]:
            o.transform=old;o.position.y+=dy*.001;o.force_update_transform();node.force_update_transform();var good=0
            for p in sample:
                var q=node.to_global(p);var hit=surface.intersect_segment(q+Vector3.UP*.18,q-Vector3.UP*.18);var ph=space.intersect_ray(PhysicsRayQueryParameters3D.create(q+Vector3.UP*.12,q-Vector3.UP*.12))
                if not hit.is_empty()and not ph.is_empty()and abs((q.y-hit.position.y)*1000.-dy)<.075 and abs((q.y-ph.position.y)*1000.-dy)<.12:good+=1
            ck(tier+" actual moved original geometry support negative/control "+str(dy),good==sample.size()and good>0);controls.append({"offset_mm":dy,"count":sample.size(),"actual_good":good})
        o.transform=old;o.force_update_transform();node.force_update_transform()
        var section={};for p in cfg.native_section_probes:
            var h=indexed_heights(m,p.actual_source_bottom_xz_m[0],p.actual_source_bottom_xz_m[1]);var k=str(p.section)+"/"+p.role
            ck(tier+" actual indexed split-flat solid strip (two skin faces, no annular hollow bore) "+k,h.size()==2 and h[1]-h[0]>.00055 and h[1]-h[0]<.0024 and abs(h[0]*1000.-p.actual_authoring_bottom_mm)<.08)
            section[k]={"native_indexed_vertical_face_heights_mm":Array(h).map(func(x):return x*1000.),"actual_faces":h.size()}
        for t in [.25,.5,.75]:
            var middle=section[str(t)+"/seated_middle"].native_indexed_vertical_face_heights_mm;var lift=section[str(t)+"/raised_lip"].native_indexed_vertical_face_heights_mm;var low=section[str(t)+"/low_lip"].native_indexed_vertical_face_heights_mm;ck(tier+" actually open broad flattened profile and asymmetric torn lip "+str(t),middle.size()==2 and lift.size()==2 and low.size()==2 and abs(middle[0])<.075 and lift[0]-middle[0]>4.0 and lift[0]-low[0]>1.0)
        report[tier]={"native_triangles":ix.size()/3,"native_welded_vertices":uw.size(),"native_closed_bad_edges":bad,"native_abs_volume_m3":abs(vol),"native_bounds_m":[a3(bmin),a3(bmax)],"native_pbr_maps":mapreport,"native_expected_foot":r.actual_grade_foot_vertices,"native_supported_foot":contacts.size(),"native_receiver_misses":misses,"native_penetration":under,"native_off_level":off,"native_proxy_errors":proxy,"actual_physical_controls":controls,"native_section_heights":section}
    ck("actual original new shared material and adjacent LOD range",o.get_node("Near").material_override==o.get_node("Far").material_override and o.get_node("Near").visibility_range_end==o.get_node("Far").visibility_range_begin)
    var dmax=0.;var wrongmax=0.
    for k in report.Near.native_section_heights:
        var h0=report.Near.native_section_heights[k].native_indexed_vertical_face_heights_mm;var h1=report.Far.native_section_heights[k].native_indexed_vertical_face_heights_mm
        if h0.size()!=2 or h1.size()!=2:dmax=INF;continue
        for j in range(2):dmax=max(dmax,abs(h0[j]-h1[j]));wrongmax=max(wrongmax,abs(h0[j]-(h1[j]+4.)))
    ck("actual native Near/Far distinct physical split-strip section fidelity and displaced negative",dmax<=.7 and wrongmax>.7)
    var d={"asset_id":o.get_meta("asset_id"),"engine":Engine.get_version_info().string,"scope":"Actual complete native PackedScene and exact source material binding, real closed decorative open-profile thin strip shape. Visual/AAA/performance held. No functional device, gameplay collision or optics.","count":checks.size(),"failed":failed,"checks":checks,"tiers":report,"actual_native_near_far_section_max_mm":dmax,"four_mm_displaced_geometry_negative_max_mm":wrongmax}
    var out=FileAccess.open(OS.get_environment("MEREWICK_NATIVE_RESULT"),FileAccess.WRITE);out.store_string(JSON.stringify(d));out.close();print("MEREWICK_NATIVE ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 3)
