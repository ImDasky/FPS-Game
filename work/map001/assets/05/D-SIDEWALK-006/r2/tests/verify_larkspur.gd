extends SceneTree
var passed:Array=[];var fails:Array=[]
func _initialize()->void:call_deferred("run")
func ck(x:bool,m:String)->void:
    if x:passed.append(m)
    else:fails.append(m);push_error(m)
func mesh_hit(faces:PackedVector3Array,x:float,t:float)->float:
    var ans:float=-10.;var p:=Vector3(x,.14,-t);var q:=Vector3(x,.040,-t)
    for j in range(0,faces.size(),3):
        var a:=faces[j];var b:=faces[j+1];var c:=faces[j+2]
        if x<minf(a.x,minf(b.x,c.x))-.000001 or x>maxf(a.x,maxf(b.x,c.x))+.000001 or -t<minf(a.z,minf(b.z,c.z))-.000001 or -t>maxf(a.z,maxf(b.z,c.z))+.000001:continue
        # The built-in metre-range ray rejects thin millimetre facets against an absolute epsilon.
        # Exact native-vertex projected barycentrics avoid mistaking the wide underside for the top.
        var bx:=float(b.x-a.x);var bz:=float(b.z-a.z);var cx:=float(c.x-a.x);var cz:=float(c.z-a.z)
        var det:=bx*cz-bz*cx
        if absf(det)<1e-13:continue
        var ox:=x-float(a.x);var oz:=-t-float(a.z);var u:=(ox*cz-oz*cx)/det;var v:=(bx*oz-bz*ox)/det
        if u>=-.00002 and v>=-.00002 and u+v<=1.00002:
            var y:=float(a.y)+u*float(b.y-a.y)+v*float(c.y-a.y)
            if y>=.040 and y<=.14:ans=maxf(ans,y)
    return ans
func phys(sp:PhysicsDirectSpaceState3D,x:float,t:float)->float:
    var h:=sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.32,-t),Vector3(x,-.135,-t),1))
    return -10. if h.is_empty()else float(h.position.y)
func walk(world:Node3D,x:float,z:float,dir:float)->Dictionary:
    var c:=CharacterBody3D.new();c.collision_layer=0;c.collision_mask=1;c.floor_snap_length=.055
    var cs:=CollisionShape3D.new();var s:=CapsuleShape3D.new();s.height=1.56;s.radius=.23;cs.shape=s;cs.position.y=.78;c.add_child(cs);world.add_child(c);c.position=Vector3(x,.103,z)
    for i in 5:await physics_frame;c.velocity=Vector3(0.,-1.,0.);c.move_and_slide()
    var f:=0;var walls:=0;var minh:=10.;var maxh:=-1.
    for i in 214:
        await physics_frame;c.velocity=Vector3(0.,-.55,dir*1.47);c.move_and_slide()
        if c.is_on_floor():f+=1
        if c.is_on_wall():walls+=1
        minh=minf(minh,c.position.y);maxh=maxf(maxh,c.position.y)
    var out={"x":x,"from_z":z,"to_z":c.position.z,"grounded":f,"walls":walls,"min_y":minh,"max_y":maxh};c.free();return out
func run()->void:
    var wrld:=Node3D.new();root.add_child(wrld)
    var packed=load("res://larkspur/D-SIDEWALK-006.tscn")
    var street=load("res://D-SIDEWALK-001.tscn")
    ck(packed is PackedScene and street is PackedScene,"real new asset and unchanged native R4 receiver both load")
    if not packed or not street:quit(1);return
    var normal=packed.instantiate();wrld.add_child(normal);var undo=packed.instantiate();undo.position.x=10.;wrld.add_child(undo);undo.get_node("WalkingField/LidProxy").disabled=true
    for tier in ["Near","Far"]:undo.get_node(tier+"/RemovableAggregate").visible=false
    var olda=street.instantiate();olda.position.z=4.;wrld.add_child(olda);var oldb=street.instantiate();oldb.position.z=-4.;wrld.add_child(oldb)
    var control=packed.instantiate();control.position=Vector3(20,0,-.020);wrld.add_child(control)
    var ctlOld=street.instantiate();ctlOld.position=Vector3(20,0,4.);wrld.add_child(ctlOld)
    var wrong=packed.instantiate();wrong.position.x=30.;wrld.add_child(wrong);wrong.get_node("WalkingField/LidProxy").position.y+=.004
    var tiers:Dictionary={}
    var needed={"Near":[4996,996,960,1600,22374,768],"Far":[1976,756,720,1200,3046,384]}
    var roles=["CastField","SeatedJoints","OldPatch","GalvanizedRim","RemovableAggregate","LidSockets"]
    for tier in ["Near","Far"]:
        var counts=[];var facebucket:Dictionary={};var attrs:Dictionary={}
        for ii in range(roles.size()):
            var role:String=roles[ii];var body=normal.get_node(tier+"/RemovableAggregate/LidSockets" if role=="LidSockets" else tier+"/"+role);var m:Mesh=body.mesh;var mat:StandardMaterial3D=body.material_override
            var faces:=m.get_faces();facebucket[role]=faces;counts.append(faces.size()/3);var uv2:=true;var tangent:=true;var vct:=0
            for j in m.get_surface_count():
                var v=m.surface_get_arrays(j);vct+=v[Mesh.ARRAY_VERTEX].size()
                uv2=uv2 and v[Mesh.ARRAY_TEX_UV2]!=null and v[Mesh.ARRAY_TEX_UV2].size()==v[Mesh.ARRAY_VERTEX].size()
                tangent=tangent and v[Mesh.ARRAY_TANGENT]!=null and v[Mesh.ARRAY_TANGENT].size()==4*v[Mesh.ARRAY_VERTEX].size() and v[Mesh.ARRAY_TEX_UV].size()==v[Mesh.ARRAY_VERTEX].size() and v[Mesh.ARRAY_NORMAL].size()==v[Mesh.ARRAY_VERTEX].size()
            ck(faces.size()==3*int(needed[tier][ii]) and vct>0 and tangent and uv2,tier+" exact imported editable triangles and native tangent, normal, UV: "+role)
            attrs[role]={"native_vertices":vct,"uv2":uv2,"native_tangents":tangent}
            ck(mat!=null and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null,tier+" actual PBR dependencies: "+role)
            ck(absf(body.visibility_range_begin-(0. if tier=="Near"else 13.))<.002 and absf(body.visibility_range_end-(13. if tier=="Near"else 85.))<.002,tier+" preserved authored distance tier: "+role)
        var mr:StandardMaterial3D=normal.get_node(tier+"/RemovableAggregate").material_override;var mt:StandardMaterial3D=normal.get_node(tier+"/GalvanizedRim").material_override
        ck(mr.metallic==0. and mr.roughness_texture_channel==1 and mr.ao_texture_channel==0 and mr.ao_texture==mr.roughness_texture and mr.normal_enabled,tier+" genuine packed AO/roughness; nonmetal scan has no fabricated metal channel")
        ck(mt.metallic==1. and mt.metallic_texture!=null and mt.metallic_texture.resource_path.contains("Zinc_Weathered_001"),tier+" zinc reserved for physically narrow replacement frame")
        var hts:=[];var lens:Dictionary={}
        for tex0 in [mr.albedo_texture,mr.normal_texture,mr.roughness_texture]:
            var tex:=tex0 as Texture2D;var im=tex.get_image();lens[tex.resource_path]=[tex.get_width(),tex.get_height(),im.get_mipmap_count()]
            ck(tex.get_width()==1752 and tex.get_height()==1952 and im.has_mipmaps() and im.get_mipmap_count()>=10,tier+" original finite scan crop + native distance mips: "+tex.resource_path.get_file())
        var hmin:=10.;var hmax:=0.;var nslot:=0;var ngeom:=0;var openreal:=0;var base:=0
        for ij in 7:
            for jj in 7:
                var xx=.944+ij*.0601;var tt=2.80+jj*.0503
                var h:=mesh_hit(facebucket.RemovableAggregate,xx,tt);hts.append(h)
                if h>.094 and h<.102:ngeom+=1;hmin=minf(hmin,h);hmax=maxf(hmax,h)
                if mesh_hit(facebucket.GalvanizedRim,xx,tt)<0.:openreal+=1
                if absf(mesh_hit(facebucket.SeatedJoints,xx,tt)-.052)<.00007:base+=1
        for site in [Vector2(1.13-.208,2.96-.248),Vector2(1.13+.208,2.96+.248)]:
            for i in 5:
                for k in 3:
                    if absf(mesh_hit(facebucket.RemovableAggregate,site.x-.019+i*.0092,site.y-.004+k*.0038)-.0852)<.00010:nslot+=1
        var sleeve_lip:=0;var sleeve_floor:=0
        for site in [Vector2(1.13-.208,2.96-.248),Vector2(1.13+.208,2.96+.248)]:
            for i in 5:
                if absf(mesh_hit(facebucket.LidSockets,site.x-.017+i*.008,site.y+.00620)-.09562)<.00010:sleeve_lip+=1
                if absf(mesh_hit(facebucket.LidSockets,site.x-.017+i*.008,site.y+.00025)-.08704)<.00010:sleeve_floor+=1
        ck(sleeve_lip==10 and sleeve_floor==10,tier+" real two removable socket lips and recessed metallic floors, 20 probes")
        var rimtop:=0;var realseat:=0
        for i in 8:
            for side:float in [-1.,1.]:
                var tt=2.67+i*.079
                if absf(mesh_hit(facebucket.GalvanizedRim,1.13+side*(.3275+.005),tt)-.09932)<.0001:rimtop+=1
                if absf(mesh_hit(facebucket.GalvanizedRim,1.13+side*(.3275-.0045),tt)-.0716)<.0001:realseat+=1
        ck(nslot==30,tier+" two genuine deep lifting pockets; all 30 mesh-only samples")
        ck(ngeom==49 and hmax-hmin>(.0012 if tier=="Near" else .00040),tier+" 49 real physical height rays: visible variation remains without any texture input")
        ck(openreal==49 and base==49,tier+" genuinely open rim and separate depressed bed in all 49 de-lidded rays")
        ck(rimtop==16 and realseat==16,tier+" 16 upper metal seats and 16 truly recessed inner shelf rays")
        tiers[tier]={"triangles":counts,"attributes":attrs,"native_texture_sources":lens,"sampled_physical_range_mm":[1000.*hmin,1000.*hmax],"samples":hts,"two_slot_rays":nslot,"shaft_clear":openreal,"depressed_bed":base,"upper_rim_rays":rimtop,"lower_seat_rays":realseat,"socket_lip":sleeve_lip,"socket_floor":sleeve_floor}
    for k in 5:await physics_frame
    var sp=wrld.get_world_3d().direct_space_state;var seamok:=0;var badgap:=0;var normal_lid:=0;var removed_lid:=0;var floating:=0
    for j in 15:
        var x=.236+j*.122
        for t in [-.002,.002,3.998,4.002]:
            if absf(phys(sp,x,t)-.100)<.00008:seamok+=1
        if phys(sp,x+20,.010)<0.:badgap+=1
    for j in 7:
        for k in 7:
            var x=.98+j*.05;var t=2.81+k*.05
            if absf(phys(sp,x,t)-.0983)<.00010:normal_lid+=1
            if absf(phys(sp,x+10.,t)-.052)<.00010:removed_lid+=1
            if phys(sp,x+30.,t)>.1017:floating+=1
    ck(seamok==60 and badgap==15,"two unchanged original street ends: 60 exact grades vs 15 rejected deliberate open gaps")
    ck(normal_lid==49 and removed_lid==49 and floating==49,"actual physics switches between lid/physical bed, rejects wrong +4mm raised lid")
    var paths:=[]
    for spec in [[1.13,.32,-1.],[1.13,-4.32,1.],[1.78,.32,-1.],[1.78,-4.32,1.]]:
        var h=await walk(wrld,spec[0],spec[1],spec[2]);paths.append(h)
        ck(h.grounded==214 and h.walls==0 and absf(h.to_z-h.from_z)>5.1,"214 real capsule ticks over both R4 boundaries x="+str(spec[0])+" dir="+str(spec[2]))
    var result={"scope":"Actual native load/data/physics in detached 3-module original receiver; not a GPU capture, field load, human playtest or real-world working access cover.","engine":Engine.get_version_info().string,"checks":passed,"fails":fails,"tiers":tiers,"physical":{"good_seams":seamok,"bad_gaps":badgap,"installed":normal_lid,"removed":removed_lid,"false_float_rejected":floating,"walks":paths}}
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify(result));f.close();print("LARKSPUR ",passed.size()," failures ",fails," walks ",paths);wrld.free();quit(int(not fails.is_empty()))
