extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
    checks.append({"name":n,"pass":b})
    if not b:failed.append(n)
func a3(v:Vector3)->Array:return [v.x,v.y,v.z]
func v3(q)->Vector3:return Vector3(q[0],q[1],q[2])
func ray(world,a:Vector3,b:Vector3,mask:int):
    return world.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func direct_source_bottom(faces:PackedVector3Array,x:float,z:float)->Dictionary:
    var lo=INF;var hits=0
    for i in range(0,faces.size(),3):
        var p=faces[i];var q=faces[i+1];var r=faces[i+2]
        if x<min(p.x,min(q.x,r.x))-.00000001 or x>max(p.x,max(q.x,r.x))+.00000001 or z<min(p.z,min(q.z,r.z))-.00000001 or z>max(p.z,max(q.z,r.z))+.00000001:continue
        var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var det=ux*vz-vx*uz
        if abs(det)<1e-14:continue
        var u=((x-p.x)*vz-vx*(z-p.z))/det;var v=(ux*(z-p.z)-(x-p.x)*uz)/det
        if u>=-.0000001 and v>=-.0000001 and u+v<=1.0000001:lo=min(lo,p.y+(q.y-p.y)*u+(r.y-p.y)*v);hits+=1
    return {"y":lo,"actual_triangle_hits":hits}
func _initialize():call_deferred("run")
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://crate-native-cfg.json"));var floor=(load("res://PF_ExactRowanReceiver.tscn")as PackedScene).instantiate()as StaticBody3D;var crate=(load("res://"+cfg.runtime_scene_path)as PackedScene).instantiate()as Node3D;root.add_child(floor);root.add_child(crate);crate.position=v3(cfg.native_reference_receiver_center_m)
    await process_frame;await physics_frame;await physics_frame
    var space=floor.get_world_3d().direct_space_state;var recv=floor.get_node("ActualNearFloorVisual").mesh as ArrayMesh;var floor_bvh=recv.generate_triangle_mesh()
    ck("actual candidate native PackedScene and exact real baked Rowan receiver",crate!=null and crate.get_meta("asset_id")=="C-BOX_CONTAINER-002" and crate.get_meta("baseline_candidate_only")and not crate.get_meta("integrated")and recv.get_faces().size()/3>10000)
    var coll=crate.get_node("StaticFurnitureProxy")as StaticBody3D;ck("actual deliberate static conservative crate proxy shape count/mask",coll.collision_layer==1 and coll.collision_mask==0 and coll.get_child_count()==cfg.source_profile.collision.size())
    for p in cfg.source_profile.collision:
        var c=coll.get_node(p.name)as CollisionShape3D
        ck("actual static proxy exact source box "+p.name,c.shape is BoxShape3D and c.position.distance_to(v3(p.center))<.000001 and c.shape.size.distance_to(v3(p.size))<.000001)
    var results={};var export={};var bvhs={};var mats=[];var pos=crate.position
    for src in cfg.actual_source_meshes:
        var tier=src.lod;var node=crate.get_node(tier+"_wood")as MeshInstance3D;var m=node.mesh as ArrayMesh;var mat=node.material_override as ShaderMaterial;mats.append(mat);var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var uv=a[Mesh.ARRAY_TEX_UV];var nn=a[Mesh.ARRAY_NORMAL];var cut=0;var mixed=0;var deg=0;var gdeg=0;var minuv=INF;var no_bad=0;var serial_v=[];var serial_ix=[]
        ck(tier+" actual original native triangles and aligned UV/normal attributes",m.get_surface_count()==1 and ix.size()/3==src.triangles and v.size()==uv.size()and uv.size()==nn.size())
        for p in v:serial_v.append(a3(p))
        for n in nn:if not n.is_finite()or abs(n.length()-1.)>.003:no_bad+=1
        for j in range(0,ix.size(),3):
            var i0=ix[j];var i1=ix[j+1];var i2=ix[j+2];serial_ix.append([i0,i1,i2]);var n0=int(abs(uv[i0].y)>90.)+int(abs(uv[i1].y)>90.)+int(abs(uv[i2].y)>90.);if n0==3:cut+=1
            if n0!=0 and n0!=3:mixed+=1
            var ua=abs((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]));minuv=min(minuv,ua);if ua<=1e-12:deg+=1
            if (v[i1]-v[i0]).cross(v[i2]-v[i0]).length()<1e-10:gdeg+=1
        var expected_cut=0;for comp in src.components:expected_cut+=int(comp.source_cut_end_triangles)
        ck(tier+" exact actual native grain cut markers, no zero-area UV or geometry",cut==expected_cut and mixed==0 and deg==0 and gdeg==0 and no_bad==0)
        var maps=[["face_color","Wood092_Color.png",Vector2i(1024,1024)],["face_normal","Wood092_NormalGL.png",Vector2i(1024,1024)],["face_rough","Wood092_Roughness.png",Vector2i(1024,1024)],["end_color","Sella_original_endcut.png",Vector2i(256,256)]];var tex={}
        ck(tier+" exact original Sella wood and cut-end shader binding",mat.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres"and mat.shader.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.gdshader")
        for d in maps:
            var tx=mat.get_shader_parameter(d[0])as Texture2D;ck(tier+" exact original stock native texture "+d[0],tx!=null and tx.resource_path=="res://Map001/Props/C-TABLE-003/textures/"+d[1]and Vector2i(tx.get_width(),tx.get_height())==d[2]);tex[d[0]]={"path":tx.resource_path,"actual_size":[tx.get_width(),tx.get_height()]}
        var mesh_box=m.get_aabb();var lo=Vector3(INF,INF,INF);var hi=-lo;for b in src.actual_serialized_component_bounds.values():lo=lo.min(v3(b[0]));hi=hi.max(v3(b[1]))
        ck(tier+" actual precise serialized source metric bounds and grade pivot",abs(mesh_box.position.y)<.000001 and mesh_box.position.distance_to(lo)<.0000002 and mesh_box.end.distance_to(hi)<.0000002)
        ck(tier+" exact source LOD range",abs(node.visibility_range_begin-(0. if tier=="Near"else 4.))<.0001 and abs(node.visibility_range_end-(4. if tier=="Near"else 38.))<.0001)
        var bvh=m.generate_triangle_mesh();bvhs[tier]=bvh;var rr={}
        # Actual original open top, spaced floor slats, side openings, and both bounded handle apertures;
        # matched adjacent solid board negative at every handle/side passage.
        for sign in [-1.,1.]:
            var e=Vector3(sign*.32,.2305,0);var h=bvh.intersect_segment(e,Vector3(0,.2305,0));var wrong_side=bvh.intersect_segment(Vector3(sign*.32,.2305,.105),Vector3(0,.2305,.105));var wrong_top=bvh.intersect_segment(Vector3(sign*.32,.262,0),Vector3(0,.262,0))
            ck(tier+" actual true native mesh open handhold "+str(sign),h.is_empty()and not wrong_side.is_empty()and not wrong_top.is_empty())
            rr["handle"+str(sign)]={"actual_open_ray":h.is_empty(),"adjacent_native_side_block_hit":not wrong_side.is_empty(),"adjacent_native_top_rail_hit":not wrong_top.is_empty()}
        for sign in [-1.,1.]:
            for y in [.112,.194]:
                var h=bvh.intersect_segment(Vector3(0,y,sign*.24),Vector3(0,y,0));var wrong=bvh.intersect_segment(Vector3(0,.0715,sign*.24),Vector3(0,.0715,0));ck(tier+" actual physical visual gap between slats "+str(sign)+"/"+str(y),h.is_empty()and not wrong.is_empty())
        var open=bvh.intersect_segment(Vector3(0,.35,.0305),Vector3(0,.015,.0305));var basehit=bvh.intersect_segment(Vector3(0,.35,0),Vector3(0,.015,0))
        ck(tier+" actual open top and real floor slat gap, adjacent solid board",open.is_empty()and not basehit.is_empty()and abs(basehit.position.y-.041)<.0001)
        # Original actual baked Rowan receiver and real physical visual runner contact.
        var support={}
        for x in [-.19,.19]:
            var good=0;var footfail=0;var source_BVH_wrong=0;var proxybad=0;var miss=0;var under=0;var ymin=INF;var ymax=-INF;var maxfoot=0.;var left=0;var right=0
            for j in range(-3,4):
                for k in range(-4,5):
                    var px=x+j*.004+.00037;var pz=k*.027-.00029;var q=pos+Vector3(px,0,pz)
                    var hit=bvh.intersect_segment(Vector3(px,-.025,pz),Vector3(px,.034,pz))
                    if hit.is_empty()or abs(hit.position.y)>.00005:source_BVH_wrong+=1
                    var direct=direct_source_bottom(m.get_faces(),px,pz)
                    if direct.actual_triangle_hits==0 or abs(direct.y)>.00005:footfail+=1
                    else:maxfoot=max(maxfoot,abs(direct.y)*1000.)
                    var floorh=floor_bvh.intersect_segment(q+Vector3.UP*.05,q-Vector3.UP*.03);var pr=ray(space,q+Vector3.UP*.05,q-Vector3.UP*.03,2)
                    if pr.is_empty()or abs(pr.position.y)>.00005:proxybad+=1
                    if floorh.is_empty():miss+=1;continue
                    ymin=min(ymin,floorh.position.y);ymax=max(ymax,floorh.position.y)
                    if floorh.position.y>.00025:under+=1
                    if abs(floorh.position.y)<=.002:
                        good+=1
                        if k<0:left+=1
                        if k>0:right+=1
            ck(tier+" actual indexed source wooden runner seat and true original BVH receiver support "+str(x),footfail==0 and proxybad==0 and miss==0 and under==0 and good>=51 and left>0 and right>0)
            support[str(x)]={"actual_support_samples":good,"actual_foot_samples":63,"actual_native_mesh_foot_max_error_mm":maxfoot,"actual_runner_foot_fail":footfail,"historical_actual_source_BVH_wrong_or_missing":source_BVH_wrong,"actual_receiver_proxy_fail":proxybad,"actual_visual_receiver_miss":miss,"actual_visual_receiver_under_limit_count":under,"actual_visual_receiver_y_min_max_m":[ymin,ymax],"negative_z_support":left,"positive_z_support":right}
        results[tier]={"actual_native_triangles":ix.size()/3,"native_cut_marker_triangles":cut,"expected_source_cut_marker_triangles":expected_cut,"mixed_branch":mixed,"native_zero_UV_area_count":deg,"actual_min_nonzero_UV_area2":minuv,"native_bad_normals":no_bad,"actual_native_bounds_m":[a3(mesh_box.position),a3(mesh_box.end)],"actual_source_original_wood_texture_bindings":tex,"actual_visual_handle_open_controls":rr,"actual_receiver_runner_support":support}
        export[tier]={"native_vertices":serial_v,"native_indices":serial_ix}
    ck("actual near/Far shared native material exact and Far triangle count reduced",mats[0]==mats[1]and results.Far.actual_native_triangles<results.Near.actual_native_triangles)
    var actual_collision={}
    for sign in [-1.,1.]:
        var q=pos+Vector3(sign*.32,.2305,0);var q2=pos+Vector3(0,.2305,0);var h=ray(space,q,q2,1);var wrong=ray(space,pos+Vector3(sign*.32,.2305,.105),pos+Vector3(0,.2305,.105),1)
        ck("actual static proxy true upper handle aperture "+str(sign),h.is_empty()and not wrong.is_empty())
        actual_collision[str(sign)]={"actual_physical_handle_clear":h.is_empty(),"adjacent_block_proxy_hit":not wrong.is_empty()}
    var gap=ray(space,pos+Vector3(0,.112,.24),pos+Vector3(0,.112,0),1)
    ck("intentional conservative collision does not claim lower side slat projectile holes",not gap.is_empty())
    # Real candidate root vertical displacement deliberately turns original open upper handle into actual solid lower handle rail.
    crate.position=pos+Vector3(0,.0285,0);crate.force_update_transform();await physics_frame;await physics_frame
    var wrong_ray=ray(space,pos+Vector3(.32,.2305,0),pos+Vector3(0,.2305,0),1);var node=crate.get_node("Near_wood");var va=node.to_local(pos+Vector3(.32,.2305,0));var vb=node.to_local(pos+Vector3(0,.2305,0));var vwrong=bvhs.Near.intersect_segment(va,vb)
    ck("actual 28.5mm moved native crate makes original handle ray intersect solid frame; negative",not wrong_ray.is_empty()and not vwrong.is_empty())
    crate.position=pos;crate.force_update_transform();await physics_frame;await physics_frame
    var restored=ray(space,pos+Vector3(.32,.2305,0),pos+Vector3(0,.2305,0),1);ck("actual restored original handle clear again",restored.is_empty())
    var d={"asset_id":cfg.asset_id,"engine":Engine.get_version_info().string,"scope":"Actual original native complete PackedScene, exact wood face/endcut source material, real physical mesh holes and conservative static proxy, original real Rowan visual support and original datum proxy. Independent art/visual/game integration/performance held.","count":checks.size(),"failed":failed,"checks":checks,"tiers":results,"actual_native_original_rowan_triangle_count":recv.get_faces().size()/3,"actual_static_conservative_proxy_shapes":coll.get_child_count(),"actual_collision_handle_controls":actual_collision,"actual_measured_fixture_station_m":a3(pos),"actual_runner_BVH_source_diagnostic_separately_retained":true}
    var fo=FileAccess.open(OS.get_environment("CRATE_NATIVE_RESULT"),FileAccess.WRITE);fo.store_string(JSON.stringify(d));fo.close();var fa=FileAccess.open(OS.get_environment("CRATE_NATIVE_ARRAYS"),FileAccess.WRITE);fa.store_string(JSON.stringify(export));fa.close();print("LYNDMERE_ACTUAL ",checks.size()-failed.size(),"/",checks.size()," ",failed);quit(0 if failed.is_empty()else 3)
