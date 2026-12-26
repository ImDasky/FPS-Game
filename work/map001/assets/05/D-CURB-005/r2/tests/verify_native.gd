extends SceneTree
var checks:Array=[];var fails:Array=[]
func check(b:bool,m:String)->void:
    if b:checks.append(m)
    else:fails.append(m);push_error(m)
func _initialize()->void:call_deferred("run")
func snap(m:Mesh)->Array:
    var out:=[]
    for j in m.get_surface_count():
        var a:=m.surface_get_arrays(j);var vs:=[];var ns:=[];var u:=[];var ix:=[]
        for p:Vector3 in a[Mesh.ARRAY_VERTEX]:vs.append([p.x,p.y,p.z])
        for n:Vector3 in a[Mesh.ARRAY_NORMAL]:ns.append([n.x,n.y,n.z])
        for xy:Vector2 in a[Mesh.ARRAY_TEX_UV]:u.append([xy.x,xy.y])
        for k:int in a[Mesh.ARRAY_INDEX]:ix.append(k)
        out.append({"p":vs,"n":ns,"uv":u,"i":ix,"material":m.surface_get_material(j).resource_path})
    return out
func writej(path:String,v:Variant)->void:
    var f:=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify(v));f.close()
func ray(s:PhysicsDirectSpaceState3D,x:float,t:float)->Dictionary:
    return s.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.28,-t),Vector3(x,-.25,-t),1))
func run():
    var path:=OS.get_cmdline_user_args()[0];var h:=Node3D.new();root.add_child(h)
    var art:=load("res://art/D-CURB-005.tscn") as PackedScene;check(art!=null,"actual native asset PackedScene");if not art:quit(1);return
    var original=art.instantiate();h.add_child(original);if not original.has_node("Near"):check(false,"native geometry");quit(1);return
    var flat=art.instantiate();flat.lower_weight=0.;flat.owns_walk_proxy=false;h.add_child(flat)
    var again=art.instantiate();again.position=Vector3(0.,0.,-4.);h.add_child(again)
    var curb=art.instantiate();curb.include_matching_apron=false;curb.owns_walk_proxy=false;h.add_child(curb)
    var straight:PackedScene=load("res://D-CURB-001.tscn");var sidewalk:PackedScene=load("res://D-SIDEWALK-001.tscn");var road:PackedScene=load("res://D-ROAD-001.tscn")
    var oldcurb=straight.instantiate();oldcurb.position.z=4.;h.add_child(oldcurb);var path1=sidewalk.instantiate();path1.position.z=4.;h.add_child(path1);var rd=road.instantiate();rd.position.x=-8.;h.add_child(rd)
    var out={};for label in ["Near","Far"]:
        var m:Mesh=original.get_node(label).mesh;var plain:Mesh=flat.get_node(label).mesh;var c:Mesh=curb.get_node(label).mesh
        check(m==again.get_node(label).mesh,str(label)+" repeat shares mesh")
        check(m.get_surface_count()==4 and c.get_surface_count()==2,str(label)+" four original finish roles on full; two on separate curb")
        var indexed:=0
        for i in m.get_surface_count():
            var a:=m.surface_get_arrays(i);var nv:int=a[Mesh.ARRAY_VERTEX].size();indexed+=a[Mesh.ARRAY_INDEX].size()/3
            var mat=m.surface_get_material(i) as StandardMaterial3D
            check(nv>0 and a[Mesh.ARRAY_TEX_UV].size()==nv and a[Mesh.ARRAY_NORMAL].size()==nv and a[Mesh.ARRAY_TANGENT].size()==4*nv,str(label)+str(i)+" UV, normal, tangent")
            check(mat!=null and mat.normal_texture and mat.albedo_texture and mat.roughness_texture and mat.ao_texture,str(label)+str(i)+" all original PBR imports")
        out[label]={"tris":indexed,"surfaces":m.get_surface_count()};writej(path+"/"+label+"-native.json",snap(m));writej(path+"/"+label+"-undropped-control.json",snap(plain))
    check(out.Near.tris>out.Far.tris,"far genuinely reduces swept physical mesh")
    for j in 4:await physics_frame
    var space:=h.get_world_3d().direct_space_state;var grades:=[];var expected:=0
    for t in [.04,.16,.38,.66,.94,1.10,1.48,1.93,2.37,2.90,3.06,3.28,3.53,3.83,3.96]:
        for x in [.0005,.008,.028,.146,.199,.201,.53,1.01,1.48,1.68,1.96]:
            var hit:=ray(space,x,t)
            if not hit.is_empty():grades.append([x,t,hit.position.y,hit.normal.y]);expected+=1
    check(expected==165,"165 continuous receiving/proxy rays")
    var high=ray(space,.145,.078);var low=ray(space,.145,1.86);var back=ray(space,1.9,1.86);var roadgrade=ray(space,-.01,1.86)
    check(absf(high.position.y-.1)<.0003 and absf(low.position.y-.006)<.0003 and absf(back.position.y-.1)<.0003 and absf(roadgrade.position.y)<.0003,"separate high clamps and 6mm bank against exact road grade")
    var h1=ray(space,.201,1.94);var h2=ray(space,.199,1.94);check(absf(h1.position.y-h2.position.y)<.0003,"curb/apron receiving grade is continuous")
    var seam=ray(space,.73,-.003);var join=ray(space,.73,.003);check(absf(seam.position.y-join.position.y)<.0002,"0m terminal aligns with original sidewalk contact")
    out.grades=grades;out.checks=checks;out.fails=fails;out.engine=Engine.get_version_info().string;out.scope="Actual Godot source/native detached; not live game or real accessibility/civil design."
    writej(path+"/native.json",out);print("CROSSING005 ",checks.size()," ",fails," ",out.Near," ",out.Far);h.free();quit(int(not fails.is_empty()))
