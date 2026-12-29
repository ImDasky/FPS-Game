extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,1))
func pos(r:Dictionary)->Variant:
    return r.get("position")
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-TRASH_CAN_DUMPSTER-005/PF_BranwickSquare.tscn")
    gate("Actual native packed scene loaded",sc!=null)
    if sc==null:quit(1);return
    var n:Node3D=sc.instantiate()
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0}
    for t in ["Near","Far"]:
        for role in ["shell","cast","zinc","liner","label"]:
            var m:MeshInstance3D=n.get_node(t+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(t+role+" native mesh body",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(t+role+" actual PBR source dependencies",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(t+role+" exact LOD range",is_equal_approx(m.visibility_range_begin,0.0 if t=="Near" else 6.0) and is_equal_approx(m.visibility_range_end,6.0 if t=="Near" else 45.0))
            gate(t+role+" unchanged metric transforms",m.transform.is_equal_approx(Transform3D.IDENTITY))
            tri[t]+=m.mesh.get_faces().size()/3
    gate("Actual imported triangles",tri["Near"]==8208 and tri["Far"]==4200,tri)
    gate("Far triangle reduction at least 45%",float(tri["Far"])/float(tri["Near"])<=.55)
    gate("Exactly 8 static collision shape components",n.get_node("StaticCollision").get_child_count()==8)
    gate("Grade pivot",n.transform.is_equal_approx(Transform3D.IDENTITY))
    gate("No dynamic control or rigid bodies",n.find_children("*","RigidBody3D",true,false).is_empty())
    for a:float in [-.151,-.067,.097,.149]:
        for b:float in [-.121,.102]:
            var r=ray(n,Vector3(a,-.04,b),Vector3(a,.004,b))
            gate("Grade seated cast plinth "+str(a)+"/"+str(b),not r.is_empty() and abs(r.position.y)<.0002,pos(r))
    for a:float in [-.28,.28]:
        var r=ray(n,Vector3(a,-.03,.08),Vector3(a,.11,.08))
        gate("Outside plinth empty "+str(a),r.is_empty(),pos(r))
    # True front/back apertures through the gap under cast cover. Sample actual hollow air above the returned ring.
    for a:float in [-.118,-.063,.017,.093,.124]:
        for h:float in [.713,.747,.782]:
            var r=ray(n,Vector3(a,h,.31),Vector3(a,h,-.31))
            gate("Actual front/back unobstructed canopy mouth "+str(a)+"/"+str(h),r.is_empty(),pos(r))
    for a:float in [-.191,.191]:
        for h:float in [.714,.751,.784]:
            var r=ray(n,Vector3(a,h,.30),Vector3(a,h,0))
            gate("Actual solid side cheek "+str(a)+"/"+str(h),not r.is_empty() and r.position.z<.18 and r.position.z>.12,pos(r))
    # Native inner floor, start within the open chamber. The real floor is 100mm above grade.
    for a:float in [-.132,-.071,.013,.073,.131]:
        for b:float in [-.113,-.046,.032,.106]:
            var r=ray(n,Vector3(a,.745,b),Vector3(a,.025,b))
            gate("Actual recessed liner floor "+str(a)+"/"+str(b),not r.is_empty() and abs(r.position.y-.1)<.001,pos(r))
    for a:float in [-.171,-.097,.037,.112,.176]:
        for b:float in [-.142,-.061,.083,.139]:
            var r=ray(n,Vector3(a,1.03,b),Vector3(a,.791,b))
            gate("Actual cap roofs over aperture "+str(a)+"/"+str(b),not r.is_empty() and r.position.y>.817 and r.position.y<.906,pos(r))
    for a:float in [-1.,1.]:
        var r=ray(n,Vector3(a*.31,.42,.05),Vector3(0,.42,.05))
        gate("Actual outside tapered shell side "+str(a),not r.is_empty() and abs(r.position.x)>.20 and abs(r.position.x)<.22,pos(r))
    # Control: a deliberately wrong generic solid box occupying the canopy opening must block the exact prior clear ray.
    var wrong:=StaticBody3D.new()
    wrong.collision_layer=1
    var shape:=CollisionShape3D.new()
    var box:=BoxShape3D.new()
    box.size=Vector3(.18,.065,.035)
    shape.shape=box
    wrong.add_child(shape)
    n.add_child(wrong)
    wrong.position=Vector3(0,.747,0)
    await physics_frame
    await physics_frame
    var bad=ray(n,Vector3(.017,.747,.31),Vector3(.017,.747,-.31))
    gate("Wrong filled mouth negative detected",not bad.is_empty(),pos(bad))
    wrong.free()
    await physics_frame
    await physics_frame
    var clear=ray(n,Vector3(.017,.747,.31),Vector3(.017,.747,-.31))
    gate("Same real opening clear after control removed",clear.is_empty(),pos(clear))
    var fails=0
    for g in gates:
        if not g["pass"]:fails+=1;print(g)
    var out={"scope":"Actual static native decoration; real grade support, cast cheeks/cover, apertures and inner floor; no interaction, destruction, multiplayer, GPU or performance claims.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://branwick-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("BRANWICK_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
