extends SceneTree
var checks:Array=[];var fails:Array=[]
func ck(b:bool,s:String)->void:
    if b:checks.append(s)
    else:fails.append(s);push_error(s)
func _initialize():call_deferred("go")
func phys(sp:PhysicsDirectSpaceState3D,p:Vector3,q:Vector3)->Dictionary:return sp.intersect_ray(PhysicsRayQueryParameters3D.create(p,q,1))
func front(m:TriangleMesh,x:float,y:float)->bool:return not m.intersect_segment(Vector3(x,y,.16),Vector3(x,y,-.16)).is_empty()
func vert(m:TriangleMesh,x:float,y:float,z:float)->bool:return not m.intersect_segment(Vector3(x,y+.055,z),Vector3(x,y-.055,z)).is_empty()
func go()->void:
    var outp:=OS.get_cmdline_user_args()[0];var host:=Node3D.new();root.add_child(host);var fixture:=load("res://PF_Map001_BurnetCourt_ActualFourPostJoin.tscn") as PackedScene
    ck(fixture!=null,"real 6m join scene loads");if not fixture:quit(1);return
    var row=fixture.instantiate();host.add_child(row)
    var orig=load("res://art/PF_URB_BurnetCourt_2m.tscn") as PackedScene
    var sample=orig.instantiate();sample.position=Vector3(10.,0.,0.);host.add_child(sample)
    var onlypost=load("res://art/PF_URB_BurnetCourt_SeparatePost.tscn").instantiate();onlypost.position=Vector3(15,0,0);host.add_child(onlypost)
    ck(onlypost.has_node("PostA") and not onlypost.has_node("PostB") and not onlypost.has_node("Span"),"independent original post prefab has no panel or duplicate endpoint")
    var posts:=0
    for i in [1,2,3]:
        var p=row.get_node("Section"+str(i))
        if p.has_node("PostA"):posts+=1
        if p.has_node("PostB"):posts+=1
        ck(p.get_node("Span/Near/Reeds").mesh==sample.get_node("Span/Near/Reeds").mesh and p.get_node("PostA/Far/Body").mesh==sample.get_node("PostA/Far/Body").mesh,"section "+str(i)+" actual same loaded mesh resources")
    ck(posts==4,"three adjoining spans use exactly four supports")
    var tiers:={}
    for tier in ["Near","Far"]:
        var rr=sample.get_node("Span/"+tier+"/PiercedRails") as MeshInstance3D;var reeds=sample.get_node("Span/"+tier+"/Reeds") as MeshInstance3D
        var rb=rr.mesh.generate_triangle_mesh();var pk=reeds.mesh.generate_triangle_mesh();var post=sample.get_node("PostA/"+tier+"/Body").mesh.generate_triangle_mesh()
        var reject=load("res://controls/FilledReject-"+tier+".obj").generate_triangle_mesh()
        var clear:=0;var false_hits:=0;var actual_side_hits:=0;var gaps:=0;var picket_hits:=0;var fits:=0
        for j in 13:
            var x:=lerpf(.146,1.854,float(j)/12.)
            for y:float in [.260,.817]:
                for pt:Vector2 in [Vector2(.0092,0),Vector2(-.0092,0),Vector2(0,.00560),Vector2(0,-.00560)]:
                    var wx:=x+pt.x;var wz:=pt.y
                    if not vert(rb,wx,y,wz) and not vert(pk,wx,y,wz):clear+=1
                    if vert(reject,wx,y,wz):false_hits+=1
                if vert(rb,x+.014,y,0.):actual_side_hits+=1
            if front(pk,x,.51):picket_hits+=1
            if j!=12:
                var mid:=x+(1.854-.146)/24.
                if not front(pk,mid,.51) and not front(rb,mid,.51):gaps+=1
        # Post boundary precisely matches incoming rail; positive hits after 2mm traversals to/from contact.
        for y:float in [.26,.817]:
            for z:float in [-.009,0.,.009]:
                var pp=post.intersect_segment(Vector3(.033,y,z),Vector3(.029,y,z));var p0=rb.intersect_segment(Vector3(-.48,y,z),Vector3(.19,y,z));var p1=rb.intersect_segment(Vector3(2.48,y,z),Vector3(1.81,y,z))
                if pp.size()>0 and p0.size()>0 and p1.size()>0:
                    var a:Vector3=pp.position;var b:Vector3=p0.position;var c:Vector3=p1.position
                    if absf(a.x-b.x)<.00006 and absf(c.x-(2-a.x))<.00006:fits+=1
        ck(clear==104 and false_hits==104,tier+" real through-clearance around all 13 reeds in two rails vs closed-rail rejects")
        ck(actual_side_hits==26 and picket_hits==13 and gaps==12,tier+" intact margins, central stock and actual openings between uprights")
        ck(fits==6,tier+" source post face/left and right end contact at real rail cross-sections")
        var tri:=0;var surfaces:=0;var rel:={}
        for pair in [["Span","Reeds"],["Span","PiercedRails"],["PostA","Body"],["PostA","ShoePins"]]:
            var mi=sample.get_node(pair[0]+"/"+tier+"/"+pair[1]) as MeshInstance3D;var m=mi.mesh;var t=0
            for s in m.get_surface_count():
                var aa=m.surface_get_arrays(s);var pp:PackedVector3Array=aa[Mesh.ARRAY_VERTEX];var nn:PackedVector3Array=aa[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=aa[Mesh.ARRAY_TEX_UV];var tg:PackedFloat32Array=aa[Mesh.ARRAY_TANGENT];t+=aa[Mesh.ARRAY_INDEX].size()/3
                ck(nn.size()==pp.size() and uv.size()==pp.size() and tg.size()==pp.size()*4,tier+" "+pair[1]+" native normal, UV and full tangent attributes")
            ck(mi.material_override is StandardMaterial3D and mi.material_override.albedo_texture!=null and mi.material_override.normal_texture!=null and mi.material_override.roughness_texture!=null,tier+" "+pair[1]+" genuine retained PBR at runtime")
            var mt=mi.material_override as StandardMaterial3D
            if pair[1]=="ShoePins":ck(mt.metallic_texture!=null and mt.ao_texture!=null and mt.metallic==1.,"bounded bare zinc pin role")
            else:ck(mt.metallic==0. and mt.metallic_texture==null,"pigmented coating dielectric, not zinc painted everywhere")
            tri+=t;surfaces+=m.get_surface_count();rel[pair[1]]=t
        tiers[tier]={"real_aperture_rays":clear,"wrong_filled_hits":false_hits,"adjacent_ring_hits":actual_side_hits,"actual_pickets":picket_hits,"between_pickets_clear":gaps,"actual_post_contact_sites":fits,"triangles_span_plus_one_post":tri,"mesh_surfaces_span_plus_one_post":surfaces,"constituents":rel}
    ck(tiers.Far.triangles_span_plus_one_post<tiers.Near.triangles_span_plus_one_post*.35,"far shelf retains physical apertures and silhouette under 35 percent of near triangles")
    for i in 4:await physics_frame
    var sp=host.get_world_3d().direct_space_state;var valid_gaps:=0;var reed_hits:=0;var rail_hits:=0;var false_gap:=0;var shore:=0
    var bogus:=StaticBody3D.new();bogus.name="BroadFilledWrongControl";var shape:=BoxShape3D.new();shape.size=Vector3(2.,1.12,.05);var cp:=CollisionShape3D.new();cp.shape=shape;bogus.position=Vector3(21.,.56,0);bogus.add_child(cp);host.add_child(bogus);for j in 3:await physics_frame
    for j in 13:
        var xx:=lerpf(.146,1.854,float(j)/12.)
        if not phys(sp,Vector3(10.+xx,.51,.16),Vector3(10.+xx,.51,-.16)).is_empty():reed_hits+=1
        if not phys(sp,Vector3(10.+xx+.015,.817,.16),Vector3(10.+xx+.015,.817,-.16)).is_empty():rail_hits+=1
        if j<12:
            xx+=(1.854-.146)/24.
            if phys(sp,Vector3(10.+xx,.51,.16),Vector3(10.+xx,.51,-.16)).is_empty():valid_gaps+=1
            if not phys(sp,Vector3(20.+xx,.51,.16),Vector3(20.+xx,.51,-.16)).is_empty():false_gap+=1
    for j in 4:
        var pos=Vector3(1.56,0.,-.74-2.*j);var h=phys(sp,pos+Vector3(.11,.25,0),pos+Vector3(.11,-.18,0))
        if h.size()>0 and absf(h.position.y-.10)<.0001:shore+=1
    ck(valid_gaps==12 and false_gap==12 and reed_hits==13 and rail_hits==13,"collision retains all 12 genuine pedestrian-eye openings; wrong solid panel fails")
    ck(shore==4,"4 original R4 sidewalk receiver grade checks beside actual supports")
    var data={"godot":Engine.get_version_info().string,"checks":checks,"fails":fails,"tiers":tiers,"actual_active_static_spans":3,"posts_not_doubled":posts,"physics":{"12_real_gaps":valid_gaps,"12_false_filled":false_gap,"posts_in_span":reed_hits,"rail_cells":rail_hits,"original_R4_grade":shore},"scope":"Actual cold imported native meshes, shared resources and detached scene. Narrow collision approximates the long rails at their tiny bore clearance, so source-hole proof is native mesh separate from gameplay collision. No performance/device, live map or structurally functional fence claim."}
    var f:=FileAccess.open(outp+"/native-fence-actual.json",FileAccess.WRITE);f.store_string(JSON.stringify(data));f.close();print("FENCE ACTUAL ",checks.size()," ",fails," ",tiers);host.free();quit(int(not fails.is_empty()))
