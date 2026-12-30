extends SceneTree
var checks=[];var failed=[]
func ck(n,b):
    checks.append({"name":n,"pass":b})
    if not b:failed.append(n)
func a3(v:Vector3)->Array:return [v.x,v.y,v.z]
func v3(q)->Vector3:return Vector3(q[0],q[1],q[2])
func ray(world,a:Vector3,b:Vector3,mask:int):
    return world.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func transform_intersection(faces:PackedVector3Array,x:float,z:float)->Dictionary:
    var lo=INF;var hi=-INF;var hits=0
    for i in range(0,faces.size(),3):
        var p=faces[i];var q=faces[i+1];var r=faces[i+2]
        if x<min(p.x,min(q.x,r.x))-.00000001 or x>max(p.x,max(q.x,r.x))+.00000001 or z<min(p.z,min(q.z,r.z))-.00000001 or z>max(p.z,max(q.z,r.z))+.00000001:continue
        var ux=q.x-p.x;var uz=q.z-p.z;var vx=r.x-p.x;var vz=r.z-p.z;var det=ux*vz-vx*uz
        if abs(det)<1e-14:continue
        var u=((x-p.x)*vz-vx*(z-p.z))/det;var v=(ux*(z-p.z)-(x-p.x)*uz)/det
        if u>=-.0000001 and v>=-.0000001 and u+v<=1.0000001:
            var y=p.y+(q.y-p.y)*u+(r.y-p.y)*v;lo=min(lo,y);hi=max(hi,y);hits+=1
    return {"low":lo,"high":hi,"hits":hits}
func _initialize():call_deferred("run")
func check_asset(cfg,table,table_faces,table_bvh,table_y,space)->Dictionary:
    checks=[];failed=[];var o=(load("res://"+cfg.runtime_scene_path)as PackedScene).instantiate()as Node3D;root.add_child(o);o.position=Vector3(0,table_y,0);await process_frame;await physics_frame;await physics_frame
    ck("actual original candidate native scene and held metadata",o.get_meta("asset_id")==cfg.asset_id and o.get_meta("baseline_candidate_only")and not o.get_meta("integrated"))
    var coll=o.get_node("StaticFurnitureProxy")as StaticBody3D;ck("actual original passive static collider source count and layer",coll.collision_layer==1 and coll.collision_mask==0 and coll.get_child_count()==cfg.source_profile.collision.size())
    for p in cfg.source_profile.collision:
        var c=coll.get_node(p.name)as CollisionShape3D;ck("actual exact authored box proxy "+p.name,c.shape is BoxShape3D and c.position.distance_to(v3(p.center))<.000001 and c.shape.size.distance_to(v3(p.size))<.000001)
    var results={};var source_arrays={};var bvhs={};var mats=[];var close_case=cfg.asset_id.ends_with("003")
    for src in cfg.actual_source_meshes:
        var tier=src.lod;var node=o.get_node(tier+"_wood")as MeshInstance3D;var m=node.mesh as ArrayMesh;var mat=node.material_override as ShaderMaterial;mats.append(mat);var a=m.surface_get_arrays(0);var v=a[Mesh.ARRAY_VERTEX];var ix=a[Mesh.ARRAY_INDEX];var uv=a[Mesh.ARRAY_TEX_UV];var nn=a[Mesh.ARRAY_NORMAL];var faces=m.get_faces();var bvh=m.generate_triangle_mesh();bvhs[tier]=bvh;var cut=0;var mixed=0;var deg=0;var gdeg=0;var minuv=INF;var no_bad=0;var serial_v=[];var serial_ix=[]
        ck(tier+" actual source native triangles and aligned normal/UV arrays",m.get_surface_count()==1 and ix.size()/3==src.triangles and v.size()==uv.size()and uv.size()==nn.size())
        for p in v:serial_v.append(a3(p))
        for n in nn:if not n.is_finite()or abs(n.length()-1.)>.003:no_bad+=1
        for j in range(0,ix.size(),3):
            var i0=ix[j];var i1=ix[j+1];var i2=ix[j+2];serial_ix.append([i0,i1,i2]);var n0=int(abs(uv[i0].y)>90.)+int(abs(uv[i1].y)>90.)+int(abs(uv[i2].y)>90.);if n0==3:cut+=1
            if n0!=0 and n0!=3:mixed+=1
            var ua=abs((uv[i1]-uv[i0]).cross(uv[i2]-uv[i0]));minuv=min(minuv,ua);if ua<=1e-12:deg+=1
            if (v[i1]-v[i0]).cross(v[i2]-v[i0]).length()<1e-10:gdeg+=1
        var expected_cut=0;for comp in src.components:expected_cut+=int(comp.source_cut_end_triangles)
        ck(tier+" actual native correctly separated face grain / real cut-end marker, no degenerates",cut==expected_cut and mixed==0 and deg==0 and gdeg==0 and no_bad==0)
        var maps=[["face_color","Wood092_Color.png",Vector2i(1024,1024)],["face_normal","Wood092_NormalGL.png",Vector2i(1024,1024)],["face_rough","Wood092_Roughness.png",Vector2i(1024,1024)],["end_color","Sella_original_endcut.png",Vector2i(256,256)]];var tex={}
        ck(tier+" exact original native Sella grain and cut shader",mat.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.tres"and mat.shader.resource_path=="res://Map001/Props/C-TABLE-003/MAT_SellaWood.gdshader")
        for d in maps:
            var tx=mat.get_shader_parameter(d[0])as Texture2D;ck(tier+" actual original wood PBR source "+d[0],tx!=null and tx.resource_path=="res://Map001/Props/C-TABLE-003/textures/"+d[1]and Vector2i(tx.get_width(),tx.get_height())==d[2]);tex[d[0]]={"path":tx.resource_path,"actual_size":[tx.get_width(),tx.get_height()]}
        var bb=m.get_aabb();var b0=v3(src.actual_serialized_complete_bounds[0]);var b1=v3(src.actual_serialized_complete_bounds[1]);ck(tier+" actual exact serialized imported bounds and grade datum",bb.position.distance_to(b0)<.0000002 and bb.end.distance_to(b1)<.0000002 and abs(bb.position.y)<.000001)
        ck(tier+" native exact source adjacent LOD tier range",abs(node.visibility_range_begin-(0. if tier=="Near"else cfg.source_profile.lod))<.0001 and abs(node.visibility_range_end-(cfg.source_profile.lod if tier=="Near"else 38.))<.0001)
        var aperture={}
        if close_case:
            for side in [-1.,1.]:
                var wall=bvh.intersect_segment(Vector3(.09,.130,side*.25),Vector3(.09,.130,0));var seam=bvh.intersect_segment(Vector3(.09,.149,side*.25),Vector3(.09,.149,0));var lid=bvh.intersect_segment(Vector3(.09,.159,side*.25),Vector3(.09,.159,0))
                var good=not wall.is_empty()and not seam.is_empty()and not lid.is_empty();var inset=(abs(wall.position.z)-abs(seam.position.z))*1000. if good else -999.
                ck(tier+" actual recessed fitted lid perimeter seam and adjacent solid faces "+str(side),good and inset>14. and abs(abs(wall.position.z)-.133)<.001 and abs(abs(seam.position.z)-.115)<.001 and abs(abs(lid.position.z)-.141)<.001)
                aperture["case_seam"+str(side)]={"actual_wall_z_m":wall.position.z if good else null,"actual_inward_seam_support_z_m":seam.position.z if good else null,"actual_lid_outer_z_m":lid.position.z if good else null,"native_real_recess_mm":inset}
            var closed=bvh.intersect_segment(Vector3(0,.25,0),Vector3(0,-.01,0));var batt=bvh.intersect_segment(Vector3(.145,.25,0),Vector3(.145,-.01,0));ck(tier+" actual closed solid fitted lid and distinct batten height",not closed.is_empty()and not batt.is_empty()and abs(closed.position.y-.168)<.0001 and abs(batt.position.y-.176)<.0001)
            aperture["actual_closed_lid_y_m"]=closed.position.y if not closed.is_empty()else null
        else:
            for p in [[-.07,0.],[.11,-.05],[.11,.065]]:
                var q=bvh.intersect_segment(Vector3(p[0],.15,p[1]),Vector3(p[0],-.01,p[1]));ck(tier+" actual open independent organizer cavity reaches floor "+str(p),not q.is_empty()and abs(q.position.y-.016)<.0001)
                aperture[str(p)]={"actual_open_cavity_floor_y_m":q.position.y if not q.is_empty()else null}
            for p in [[.061,0.],[.110,.014]]:
                var q=bvh.intersect_segment(Vector3(p[0],.15,p[1]),Vector3(p[0],-.01,p[1]));ck(tier+" actual native interior partition is solid "+str(p),not q.is_empty()and abs(q.position.y-.072)<.0001)
                aperture["divider"+str(p)]={"actual_solid_divider_top_y_m":q.position.y if not q.is_empty()else null}
            var notch=bvh.intersect_segment(Vector3(0,.060,.20),Vector3(0,.060,0));var flank=bvh.intersect_segment(Vector3(-.10,.060,.20),Vector3(-.10,.060,0));var low=bvh.intersect_segment(Vector3(0,.0275,.20),Vector3(0,.0275,0))
            ck(tier+" actual front notch empty, both native adjacent boards solid",notch.is_empty() and not flank.is_empty()and not low.is_empty());aperture["actual_notch_native_clear"]=notch.is_empty()
            var cross=bvh.intersect_segment(Vector3(-.07,.045,0),Vector3(.11,.045,0));var transverse=bvh.intersect_segment(Vector3(.11,.045,.065),Vector3(.11,.045,-.05));ck(tier+" actual physically separate cavities by two solid orthogonal dividers",not cross.is_empty()and not transverse.is_empty()and abs(cross.position.x-.056)<.0001 and abs(transverse.position.z-.019)<.0001)
        var support=[];var good=0;var source_fail=0;var table_direct_fail=0;var table_bvh_fail=0;var proxy_fail=0;var bvh_source_issue=0;var max_index_error=0.;var max_proxy=0.
        for ix0 in range(-3,4):
            for iz0 in range(-2,3):
                var x=ix0*(.050 if close_case else .040)+.00037;var z=iz0*(.045 if close_case else .040)-.00029
                var native_source=transform_intersection(faces,x,z);var native_receiver=transform_intersection(table_faces,x,z);var q=Vector3(x,table_y,z);var r0=table_bvh.intersect_segment(q+Vector3.UP*.08,q-Vector3.UP*.04);var ph=ray(space,q+Vector3.UP*.05,q-Vector3.UP*.03,2);var block=bvh.intersect_segment(Vector3(x,-.02,z),Vector3(x,.015,z))
                if native_source.hits==0 or abs(native_source.low)>.00005:source_fail+=1
                if block.is_empty()or abs(block.position.y)>.00005:bvh_source_issue+=1
                if native_receiver.hits==0 or abs(native_receiver.high-table_y)>.00005:table_direct_fail+=1
                if r0.is_empty()or abs(r0.position.y-table_y)>.00005:table_bvh_fail+=1
                if ph.is_empty()or abs(ph.position.y-table_y)>.00005:proxy_fail+=1
                if native_source.hits>0 and native_receiver.hits>0:max_index_error=max(max_index_error,abs(table_y+native_source.low-native_receiver.high)*1000.)
                if not ph.is_empty():max_proxy=max(max_proxy,abs(ph.position.y-table_y)*1000.)
                if native_source.hits>0 and abs(native_source.low)<.00005 and native_receiver.hits>0 and abs(native_receiver.high-table_y)<.00005 and not r0.is_empty()and abs(r0.position.y-table_y)<.00005 and not ph.is_empty()and abs(ph.position.y-table_y)<.00005:good+=1
                support.append({"source_local_xz_m":[x,z],"actual_indexed_source_low_m":native_source.low,"actual_original_table_indexed_top_m":native_receiver.high,"actual_table_BVH_top_m":null if r0.is_empty()else r0.position.y,"actual_original_table_static_shape_top_m":null if ph.is_empty()else ph.position.y})
        ck(tier+" actual 35/35 physical tabletop seat source and exact original native receiver/physics, same grade tolerances",good==35 and source_fail==0 and table_direct_fail==0 and table_bvh_fail==0 and proxy_fail==0)
        results[tier]={"actual_triangles":ix.size()/3,"actual_cut_marker_triangle_count":cut,"expected_source_cut_marker_triangle_count":expected_cut,"actual_native_degenerate_UV_count":deg,"actual_native_mixed_cut_branch_count":mixed,"actual_min_UV_area2":minuv,"actual_native_bounds_m":[a3(bb.position),a3(bb.end)],"actual_original_material_texture_references":tex,"actual_native_aperture_geometry":aperture,"actual_table_source_grade_samples":35,"actual_native_table_support_pass":good,"source_indexed_fail":source_fail,"source_BVH_seam_wrong":bvh_source_issue,"actual_table_bvh_fail":table_bvh_fail,"actual_table_physics_proxy_fail":proxy_fail,"actual_indexed_geometry_contact_max_error_mm":max_index_error,"actual_table_proxy_grade_error_max_mm":max_proxy,"actual_table_support_samples":support}
        source_arrays[tier]={"native_vertices":serial_v,"native_indices":serial_ix}
    ck("actual paired native original same wood material and reduced Far tier",mats[0]==mats[1]and results.Far.actual_triangles<results.Near.actual_triangles)
    var pos=o.position;var baseq=pos+Vector3(.01,0,.02);var basehit=ray(space,baseq-Vector3.UP*.005,baseq+Vector3.UP*.006,1)
    ck("actual source passive static base physics seats onto the original table grade",not basehit.is_empty()and abs(basehit.position.y-table_y)<.0001)
    var controls={}
    if close_case:
        var top=ray(space,pos+Vector3(0,.25,0),pos+Vector3(0,-.01,0),1);ck("actual passive closed lid static envelope has solid top",not top.is_empty()and abs(top.position.y-table_y-.168)<.0001);controls["actual_closed_static_lid_y_m"]=top.position.y if not top.is_empty()else null
    else:
        for p in [[-.07,0.],[.11,-.05],[.11,.065]]:
            var top=ray(space,pos+Vector3(p[0],.15,p[1]),pos+Vector3(p[0],-.01,p[1]),1);ck("actual static open three organizer cavity proxy "+str(p),not top.is_empty()and abs(top.position.y-table_y-.016)<.0001)
        var clear=ray(space,pos+Vector3(0,.060,.20),pos+Vector3(0,.060,0),1);var wrong=ray(space,pos+Vector3(-.10,.060,.20),pos+Vector3(-.10,.060,0),1);ck("actual true static front notch aperture, adjacent board negative",clear.is_empty()and not wrong.is_empty());controls["actual_native_physics_notch_clear"]=clear.is_empty()
    o.position=pos+Vector3(0,.030,0);o.force_update_transform();await physics_frame;await physics_frame
    var raised=ray(space,baseq-Vector3.UP*.005,baseq+Vector3.UP*.006,1);ck("actual displaced candidate base seat negative 30mm root move",raised.is_empty())
    if not close_case:
        var wrong=ray(space,pos+Vector3(0,.060,.20),pos+Vector3(0,.060,0),1);var node=o.get_node("Near_wood");var vwrong=bvhs.Near.intersect_segment(node.to_local(pos+Vector3(0,.060,.20)),node.to_local(pos+Vector3(0,.060,0)));ck("actual moved wrong organizer notch ray blocked on solid lower board",not wrong.is_empty()and not vwrong.is_empty())
    o.position=pos;o.force_update_transform();await physics_frame;await physics_frame
    var restored=ray(space,baseq-Vector3.UP*.005,baseq+Vector3.UP*.006,1);ck("actual restored candidate base seat physical collider",not restored.is_empty()and abs(restored.position.y-table_y)<.0001)
    if not close_case:var rest=ray(space,pos+Vector3(0,.060,.20),pos+Vector3(0,.060,0),1);ck("actual restored organizer notch physics aperture",rest.is_empty())
    controls["actual_displaced_base_no_contact"]=raised.is_empty();controls["actual_restored_base_contact"]=not restored.is_empty()
    var result={"asset_id":cfg.asset_id,"scope":"Actual native complete candidate PackedScene, original exact Sella source material, real source physical tabletop plane/actual original receiver collision, actual native aperture/deck geometry and static controls. No whole visual/AAA/integration/performance.","count":checks.size(),"failed":failed.duplicate(true),"checks":checks.duplicate(true),"tiers":results,"native_static_collision_proxy_shapes":coll.get_child_count(),"actual_native_physics_controls":controls,"actual_receiver_table_seat_y_m":table_y,"native_array_export":source_arrays}
    root.remove_child(o);o.queue_free();await process_frame;await physics_frame;return result
func run():
    var cfg=JSON.parse_string(FileAccess.get_file_as_string("res://boxes-cfg.json"));var table=(load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn")as PackedScene).instantiate()as Node3D;root.add_child(table);var shape=table.get_node("StaticCollision")as StaticBody3D;var original_mask=shape.collision_layer;shape.collision_layer=2 # test mask separation only, actual source shape unchanged.
    await process_frame;await physics_frame;await physics_frame
    var tm=table.get_node("Near_laminate")as MeshInstance3D;var table_faces=tm.mesh.get_faces();var table_bvh=tm.mesh.generate_triangle_mesh();var central=transform_intersection(table_faces,0.,0.);var space=table.get_world_3d().direct_space_state;var ph=ray(space,Vector3(0,.90,0),Vector3(0,.60,0),2)
    assert(central.hits>0 and abs(central.high-.7416)<.0001 and not ph.is_empty()and abs(ph.position.y-central.high)<.00005)
    var result={"engine":Engine.get_version_info().string,"receiver_existing_scene":table.scene_file_path,"receiver_original_collision_layer":original_mask,"receiver_fixture_test_layer":2,"receiver_original_laminate_triangles":table_faces.size()/3,"receiver_actual_indexed_table_top_y_m":central.high,"receiver_actual_physics_top_y_m":ph.position.y,"actual_native_checks_total":0,"actual_native_checks_failed":0,"assets":{}};var arrays={}
    for a in cfg.assets:
        var x=await check_asset(a,table,table_faces,table_bvh,central.high,space);arrays[a.asset_id]=x.native_array_export;x.erase("native_array_export");result.assets[a.asset_id]=x;result.actual_native_checks_total+=x.count;result.actual_native_checks_failed+=x.failed.size();print("ACTUAL_BOX_SIBLING ",a.asset_id," ",x.count-x.failed.size(),"/",x.count," ",x.failed)
    var out=FileAccess.open(OS.get_environment("BOX_NATIVE_RESULT"),FileAccess.WRITE);out.store_string(JSON.stringify(result));out.close();var ar=FileAccess.open(OS.get_environment("BOX_NATIVE_ARRAYS"),FileAccess.WRITE);ar.store_string(JSON.stringify(arrays));ar.close();quit(0 if result.actual_native_checks_failed==0 else 3)
