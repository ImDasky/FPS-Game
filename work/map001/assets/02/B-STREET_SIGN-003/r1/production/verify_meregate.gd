extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask))
func lh(n:Node3D,r:Dictionary)->Variant:
    return n.to_local(r.position) if not r.is_empty() else null
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-STREET_SIGN-003/PF_MeregateFictionalCivicSeal.tscn")
    var wallscene:PackedScene=load("res://PF_ExactWicklowCollisionReceiver.tscn")
    gate("Actual native emblem and verified existing wall receiver loaded",sc!=null and wallscene!=null)
    if sc==null or wallscene==null:quit(1);return
    root.add_child(wallscene.instantiate())
    var n:Node3D=sc.instantiate()
    n.position=Vector3(2.,2.70,.25)
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0}
    for tier in ["Near","Far"]:
        for role in ["paint","zinc","seal","face","emblem"]:
            var m:MeshInstance3D=n.get_node(tier+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(tier+role+" actual native mesh exists",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(tier+role+" actual applicable PBR paths",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(tier+role+" native LOD",is_equal_approx(m.visibility_range_begin,0.0 if tier=="Near" else 8.0) and is_equal_approx(m.visibility_range_end,8.0 if tier=="Near" else 70.0))
            gate(tier+role+" exact relative transform",m.transform.is_equal_approx(Transform3D.IDENTITY))
            if role=="face":
                gate(tier+" actual original 1K civic graphic",mat.albedo_texture.get_width()==1024 and mat.albedo_texture.get_height()==1024 and mat.albedo_texture.resource_path.ends_with("Meregate_Original_DistrictEmblem_BaseColor.png"))
                gate(tier+" independent face roughness",mat.roughness_texture.resource_path.ends_with("Meregate_Original_Print_and_Enamel_Roughness.png"))
            tri[tier]+=m.mesh.get_faces().size()/3
    gate("Actual native triangle totals",tri["Near"]==8072 and tri["Far"]==3952,tri)
    gate("Far triangle reduction above fifty percent",float(tri["Far"])/float(tri["Near"])<.5)
    gate("Eight structural collision components",n.get_node("StaticCollision").get_child_count()==8)
    gate("True cast edge concave shape",n.get_node("StaticCollision/Shape_Continuous_Cast_Bevelled_Perimeter").shape is ConcavePolygonShape3D)
    gate("Actual closed disk native shape",n.get_node("StaticCollision/Shape_Separate_Circular_Enamel_Disk").shape is ConvexPolygonShape3D)
    gate("Passive art no moving or light nodes",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    for x:float in [-.044,-.016,.016,.044]:
        for y:float in [-.105,-.042,.043,.105]:
            var a=lh(n,ray(n,Vector3(x,y,-.03),Vector3(x,y,.003),1))
            var b=lh(n,ray(n,Vector3(x,y,.04),Vector3(x,y,-.12),2))
            gate("Actual central pad-to-wall seat "+str(x)+"/"+str(y),a!=null and b!=null and abs(a.z)<.0003 and abs(b.z)<.0003 and abs(a.z-b.z)<.0005,{"pad":a,"wall":b})
    for x:float in [-.12,-.057,.013,.064,.129]:
        for y:float in [-.089,-.017,.065,.108]:
            var p=lh(n,ray(n,Vector3(x,y,.095),Vector3(x,y,.015)))
            gate("Actual physical disk face "+str(x)+"/"+str(y),p!=null and abs(p.z-.048)<.0006,p)
    for angle in [7,43,83,123,163,202,242,282,322]:
        var t=deg_to_rad(angle)
        var x=.222*cos(t)
        var y=.222*sin(t)
        var p=lh(n,ray(n,Vector3(x,y,.10),Vector3(x,y,.015)))
        gate("Actual raised cast perimeter at "+str(angle),p!=null and p.z>.057 and p.z<.064,p)
    for angle in [16,106,196,286]:
        var t=deg_to_rad(angle)
        var x=.249*cos(t)
        var y=.249*sin(t)
        gate("Outside circular silhouette "+str(angle),ray(n,Vector3(x,y,.10),Vector3(x,y,-.012)).is_empty())
    n.position.z+=.04
    await physics_frame
    await physics_frame
    for y:float in [-.09,.09]:
        var a=lh(n,ray(n,Vector3(.015,y,-.02),Vector3(.015,y,.003),1))
        var b=lh(n,ray(n,Vector3(.015,y,.04),Vector3(.015,y,-.12),2))
        gate("Deliberate 40mm detached backing control "+str(y),a!=null and b!=null and abs(a.z-b.z-.04)<.0005,{"pad":a,"wall":b})
    n.position.z-=.04
    await physics_frame
    await physics_frame
    var a=lh(n,ray(n,Vector3(.02,.09,-.02),Vector3(.02,.09,.003),1))
    var b=lh(n,ray(n,Vector3(.02,.09,.04),Vector3(.02,.09,-.12),2))
    gate("Restored actual pad seating",a!=null and b!=null and abs(a.z-b.z)<.0005,{"pad":a,"wall":b})
    var fails=0
    for q in gates:
        if not q["pass"]:fails+=1;print(q)
    var out={"scope":"Actual static fictional civic emblem; native original Wicklow receiver seat, actual recessed face and cast round edge; separate decorative relief validated by exported meshes, no functional sign engineering, measured performance or GPU claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://meregate-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("MEREGATE_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
