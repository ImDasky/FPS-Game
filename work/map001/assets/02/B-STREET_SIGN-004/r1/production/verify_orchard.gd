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
    var sc:PackedScene=load("res://Map001/Props/B-STREET_SIGN-004/PF_OrchardMewsFictionalNoticeBoard.tscn")
    var wallscene:PackedScene=load("res://PF_ExactWicklowCollisionReceiver.tscn")
    gate("Actual native notice board and exact existing wall receiver loaded",sc!=null and wallscene!=null)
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
        for role in ["paint","zinc","seal","face","notice"]:
            var m:MeshInstance3D=n.get_node(tier+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(tier+role+" actual native mesh exists",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(tier+role+" actual applicable PBR paths",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(tier+role+" native LOD",is_equal_approx(m.visibility_range_begin,0.0 if tier=="Near" else 8.0) and is_equal_approx(m.visibility_range_end,8.0 if tier=="Near" else 70.0))
            gate(tier+role+" exact relative transform",m.transform.is_equal_approx(Transform3D.IDENTITY))
            if role=="face":
                gate(tier+" actual original board header",mat.albedo_texture.get_width()==1536 and mat.albedo_texture.get_height()==1024 and mat.albedo_texture.resource_path.ends_with("Orchard_Original_Noticeboard_Header_BaseColor.png"))
                gate(tier+" independent board roughness",mat.roughness_texture.resource_path.ends_with("Orchard_Original_Board_Print_Roughness.png"))
            if role=="notice":
                gate(tier+" original two notice card atlas",mat.albedo_texture.get_width()==1024 and mat.albedo_texture.get_height()==512 and mat.albedo_texture.resource_path.ends_with("Orchard_Two_Original_Laminated_Notices_BaseColor.png"))
                gate(tier+" independent paper card roughness",mat.roughness_texture.resource_path.ends_with("Orchard_Laminated_Card_Roughness.png"))
            tri[tier]+=m.mesh.get_faces().size()/3
    gate("Actual native triangle totals",tri["Near"]==5448 and tri["Far"]==2368,tri)
    gate("Far triangle reduction above fifty percent",float(tri["Far"])/float(tri["Near"])<.5)
    gate("Ten structural collision components",n.get_node("StaticCollision").get_child_count()==10)
    gate("True physical frame concave collision",n.get_node("StaticCollision/Shape_Physical_Closed_Extruded_Weather_Frame").shape is ConcavePolygonShape3D)
    gate("Separate hood physical collision",n.get_node("StaticCollision/Shape_Sloped_Separate_Rain_Hood_Sheet").shape is ConvexPolygonShape3D)
    gate("Passive art no moving or light nodes",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    for x0:float in [-.178,.178]:
        for dx:float in [-.024,.024]:
            for y:float in [-.09,-.037,.041,.096]:
                var x=x0+dx
                var a=lh(n,ray(n,Vector3(x,y,-.03),Vector3(x,y,.003),1))
                var b=lh(n,ray(n,Vector3(x,y,.04),Vector3(x,y,-.12),2))
                gate("Actual dual pad-to-wall seat "+str(x)+"/"+str(y),a!=null and b!=null and abs(a.z)<.0003 and abs(b.z)<.0003 and abs(a.z-b.z)<.0005,{"pad":a,"wall":b})
    for x:float in [-.19,-.071,.013,.092,.194]:
        for y:float in [-.109,-.017,.065,.108]:
            var p=lh(n,ray(n,Vector3(x,y,.095),Vector3(x,y,.015)))
            gate("Actual recessed board insert "+str(x)+"/"+str(y),p!=null and abs(p.z-.038)<.0006,p)
    for x:float in [-.21,-.082,.016,.091,.212]:
        var b=lh(n,ray(n,Vector3(x,-.174,.095),Vector3(x,-.174,.015)))
        gate("Actual raised lower weather frame "+str(x),b!=null and b.z>.046 and b.z<.052,b)
        var t=lh(n,ray(n,Vector3(x,.28,.067),Vector3(x,.12,.067)))
        gate("Actual separate projecting sloped hood "+str(x),t!=null and t.y>.173 and t.y<.186,t)
        var h=lh(n,ray(n,Vector3(x,.174,.11),Vector3(x,.174,.06)))
        gate("Actual rounded forward weather hem "+str(x),h!=null and h.z>.079 and h.z<.083,h)
    for x:float in [-.298,.298]:
        gate("Outside actual rectangular silhouette "+str(x),ray(n,Vector3(x,0,.11),Vector3(x,0,-.012)).is_empty())
    n.position.z+=.04
    await physics_frame
    await physics_frame
    for x:float in [-.178,.178]:
        var a=lh(n,ray(n,Vector3(x,.04,-.02),Vector3(x,.04,.003),1))
        var b=lh(n,ray(n,Vector3(x,.04,.04),Vector3(x,.04,-.12),2))
        gate("Deliberate 40mm detached backing control "+str(x),a!=null and b!=null and abs(a.z-b.z-.04)<.0005,{"pad":a,"wall":b})
    n.position.z-=.04
    await physics_frame
    await physics_frame
    var a=lh(n,ray(n,Vector3(.178,.09,-.02),Vector3(.178,.09,.003),1))
    var b=lh(n,ray(n,Vector3(.178,.09,.04),Vector3(.178,.09,-.12),2))
    gate("Restored actual pad seating",a!=null and b!=null and abs(a.z-b.z)<.0005,{"pad":a,"wall":b})
    var fails=0
    for q in gates:
        if not q["pass"]:fails+=1;print(q)
    var out={"scope":"Actual static fictional neighborhood notice board; native original Wicklow receiver seats, physical inset board, independent outward weather hood and real hem; small card/clip art verified by actual exported triangle tests, no functioning sign mechanism, measured performance or GPU claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://orchard-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("ORCHARD_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
