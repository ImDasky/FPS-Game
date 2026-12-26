extends SceneTree
var checks:Array[String]=[]
var fails:Array[String]=[]
var results:={}
func _initialize()->void:call_deferred("run")
func check(cond:bool,n:String)->void:
    if cond:checks.append(n)
    else:fails.append(n);push_error(n)
func save(path:String,data:Variant)->void:
    var f:=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(data));f.close()
func capture(mesh:Mesh)->Array:
    var out:=[]
    for i in mesh.get_surface_count():
        var a:=mesh.surface_get_arrays(i);var p:=[];var n:=[];var uv:=[];var ix:=[]
        for v:Vector3 in a[Mesh.ARRAY_VERTEX]:p.append([v.x,v.y,v.z])
        for v:Vector3 in a[Mesh.ARRAY_NORMAL]:n.append([v.x,v.y,v.z])
        for v:Vector2 in a[Mesh.ARRAY_TEX_UV]:uv.append([v.x,v.y])
        for j:int in a[Mesh.ARRAY_INDEX]:ix.append(j)
        out.append({"p":p,"n":n,"uv":uv,"i":ix,"material":mesh.surface_get_material(i).resource_path})
    return out
func probe(space:PhysicsDirectSpaceState3D,x:float,t:float)->Dictionary:
    return space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.3,-t),Vector3(x,-.22,-t),1))
func run()->void:
    var target:=OS.get_cmdline_user_args()[0];var host:=Node3D.new();root.add_child(host)
    var packed:=load("res://art/I-TERRAIN_TRANSITION-002.tscn") as PackedScene;check(packed!=null,"true authored prefab loads");if not packed:quit(1);return
    var real=packed.instantiate();host.add_child(real)
    if not real.has_node("Near"):check(false,"native factory produced tiers");quit(1);return
    var no_micro=packed.instantiate();no_micro.owns_ground_collision=false;no_micro.aggregate_relief=0.;host.add_child(no_micro)
    var no_lip=packed.instantiate();no_lip.owns_ground_collision=false;no_lip.edge_relief=0.;host.add_child(no_lip)
    var no_bite=packed.instantiate();no_bite.owns_ground_collision=false;no_bite.breakout_weight=0.;host.add_child(no_bite)
    var mate=packed.instantiate();mate.position.z=-2.;host.add_child(mate)
    var moved=packed.instantiate();moved.position=Vector3(3.,0.,0.);host.add_child(moved)
    var wrong=packed.instantiate();wrong.position=Vector3(3.,0.,-2.020);host.add_child(wrong)
    check(not no_micro.has_node("Grade") and not no_lip.has_node("Grade"),"no phantom receiver in controls")
    check(real.get_node("Grade/SharedFarGrade").shape is ConcavePolygonShape3D,"authored far-surface ground collision is populated")
    var input_tex:Texture2D=real.registered_height;var raw:=input_tex.get_image();var ref:=Image.load_from_file(ProjectSettings.globalize_path("res://art/textures/gravel_edge_height16_rg.png"))
    for texname in ["gravel_edge_color","gravel_edge_normal_gl","gravel_edge_orm"]:
        var comp:Texture2D=load("res://art/textures/"+texname+".png")
        check(comp.get_image().get_mipmap_count()>=9,"actual native mip chain "+texname)
    check(not raw.is_compressed() and min(raw.get_width(),raw.get_height())>600,"native two-byte physical height decodes")
    var unpack_sha:=HashingContext.new();unpack_sha.start(HashingContext.HASH_SHA256)
    var source_sha:=HashingContext.new();source_sha.start(HashingContext.HASH_SHA256)
    var mem=raw.duplicate();var orig=ref.duplicate();mem.convert(Image.FORMAT_RGB8);orig.convert(Image.FORMAT_RGB8)
    # Compare full actual base-color bytes; imported Image may also append native mip levels.
    var byte_count:int=mem.get_width()*mem.get_height()*3
    unpack_sha.update(mem.get_data().slice(0,byte_count));source_sha.update(orig.get_data().slice(0,byte_count));var a:=unpack_sha.finish().hex_encode();var b:=source_sha.finish().hex_encode()
    check(a==b,"every decoded native RGB height byte matches original (two used)");results.height_rgb=[byte_count,a,b]
    for label in ["Near","Far"]:
        var mesh:Mesh=real.get_node(label).mesh;var nm:Mesh=no_micro.get_node(label).mesh;var nl:Mesh=no_lip.get_node(label).mesh
        check(mesh==mate.get_node(label).mesh,label+" shared native mesh across instanced mates");check(mesh.get_surface_count()==2,label+" separate asphalt / soil native PBR")
        var triangles:=0
        for s in 2:
            var arrays:=mesh.surface_get_arrays(s);var count:int=arrays[Mesh.ARRAY_VERTEX].size();triangles+=arrays[Mesh.ARRAY_INDEX].size()/3
            check(arrays[Mesh.ARRAY_TEX_UV].size()==count,label+str(s)+" native UV")
            check(arrays[Mesh.ARRAY_TANGENT].size()==4*count and arrays[Mesh.ARRAY_NORMAL].size()==count,label+str(s)+" native normal and tangent handoff")
            var mat:=mesh.surface_get_material(s) as StandardMaterial3D
            for field in ["albedo_texture","normal_texture","roughness_texture","ao_texture"]:
                var tx:Texture2D=mat.get(field)
                check(tx!=null and tx.get_image()!=null and tx.get_width()>600,label+str(s)+" "+field+" imports")
        results[label]={"triangles":triangles,"surfaces":mesh.get_surface_count()}
        save(target+"/"+label+"-native.json",capture(mesh));save(target+"/"+label+"-macro-only.json",capture(nm));save(target+"/"+label+"-no-hard-lip.json",capture(nl));save(target+"/"+label+"-no-breakout.json",capture(no_bite.get_node(label).mesh))
    check(real.get_node("Near").visibility_range_end==real.get_node("Far").visibility_range_begin and results.Far.triangles<results.Near.triangles*.22,"real lower far cost, same cut distance")
    for i in 4:await physics_frame
    var space:=host.get_world_3d().direct_space_state;var ps:=[];var miss:=0;var gradeerr:=0.;var wrongmiss:=0
    for xx in [.2,.58,.93,1.1,1.26,1.42,1.65,1.88,1.98]:
        for tt in [.08,.34,.67,.94,1.23,1.56,1.81,1.94]:
            var hit:=probe(space,xx,tt)
            if hit.is_empty():miss+=1;continue
            ps.append([xx,tt,hit.position.y,hit.normal.y])
        for tt in [1.995,2.005]:
            var s:=probe(space,xx,tt);if s.is_empty():miss+=1;continue
            gradeerr=maxf(gradeerr,absf(s.position.y))
        if probe(space,3.+xx,2.01).is_empty():wrongmiss+=1
    check(miss==0 and ps.size()==72,"72 field and 18 cross-end physics rays on assembled true candidate and mate")
    check(gradeerr<.0007,"contact at both sides of seam within 0.7mm")
    check(wrongmiss==9,"all nine real 20mm translated gaps detected")
    results.physics={"rays":ps,"field_misses":miss,"mate_grade_max_error_m":gradeerr,"wrong_gap_misses":wrongmiss}
    results.checks=checks;results.fails=fails;results.engine=Engine.get_version_info().string;results.scope="Godot CPU and actual native physical surfaces; not graphical, network, player controller or hardware acceptance"
    save(target+"/native-test.json",results);print("TERRAIN_NATIVE ",checks.size()," checks, fails=",fails," ",results.Near," ",results.Far," ",gradeerr);host.free();quit(0 if fails.is_empty() else 1)
