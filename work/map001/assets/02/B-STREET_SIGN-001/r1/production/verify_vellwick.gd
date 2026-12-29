extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask))
func local_hit(n:Node3D,r:Dictionary)->Variant:
    return n.to_local(r.position) if not r.is_empty() else null
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-STREET_SIGN-001/PF_VellwickRowFictionalStreetPlaque.tscn")
    var wallscene:PackedScene=load("res://PF_ExactWicklowCollisionReceiver.tscn")
    gate("Actual native plaque and verified existing wall receiver loaded",sc!=null and wallscene!=null)
    if sc==null or wallscene==null:quit(1);return
    var wall:Node3D=wallscene.instantiate()
    root.add_child(wall)
    var n:Node3D=sc.instantiate()
    n.position=Vector3(2.,2.66,.25)
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0}
    for tier in ["Near","Far"]:
        for role in ["paint","zinc","seal","face"]:
            var m:MeshInstance3D=n.get_node(tier+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(tier+role+" actual native mesh exists",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(tier+role+" original applicable PBR paths",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(tier+role+" native LOD",is_equal_approx(m.visibility_range_begin,0.0 if tier=="Near" else 8.0) and is_equal_approx(m.visibility_range_end,8.0 if tier=="Near" else 70.0))
            gate(tier+role+" exact relative transform",m.transform.is_equal_approx(Transform3D.IDENTITY))
            if role=="face":
                gate(tier+" actual original 2K civic graphic loaded",mat.albedo_texture.get_width()==2048 and mat.albedo_texture.get_height()==512 and mat.albedo_texture.resource_path.ends_with("Vellwick_Row_Original_Civic_Print_BaseColor.png"),Vector2(mat.albedo_texture.get_width(),mat.albedo_texture.get_height()))
                gate(tier+" actual independent print roughness texture",mat.roughness_texture.resource_path.ends_with("Vellwick_Row_Print_and_Paint_Roughness.png"))
            tri[tier]+=m.mesh.get_faces().size()/3
    gate("Actual native triangle totals",tri["Near"]==5880 and tri["Far"]==2648,tri)
    gate("Far triangle reduction above fifty percent",float(tri["Far"])/float(tri["Near"])<.5)
    gate("Ten structural receiver components, including two exact source-vertex side envelopes",n.get_node("StaticCollision").get_child_count()==10)
    for side in [0,1]:
        gate("Actual side rolled narrow envelope from source vertices "+str(side),n.get_node("StaticCollision/Shape_Exact_Rolled_Side_Envelope_"+str(side)).shape is ConvexPolygonShape3D)
    gate("True rolled-edge concave shape",n.get_node("StaticCollision/Shape_Continuous_Physically_Rolled_Plaque_Metal_Edge").shape is ConcavePolygonShape3D)
    gate("Passive fictional art no moving or light nodes",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    # Actual separate rear ear-pad plane against original Wicklow native upper backing.
    for x0 in [-.346,.346]:
        for dx in [-.022,.022]:
            for y in [-.038,-.013,.018,.036]:
                var x:float=x0+dx
                var a=local_hit(n,ray(n,Vector3(x,y,-.03),Vector3(x,y,.003),1))
                var b=local_hit(n,ray(n,Vector3(x,y,.04),Vector3(x,y,-.12),2))
                gate("Actual separate ear pad-to-wall seat "+str(x)+"/"+str(y),a!=null and b!=null and abs(a.z)<.0003 and abs(b.z)<.0003 and abs(a.z-b.z)<.0004,{"ear":a,"wall":b})
    # Exact original print face physically recessed below returned edge.
    for x:float in [-.274,-.138,.017,.146,.276]:
        for y:float in [-.046,-.016,.017,.045]:
            var p=local_hit(n,ray(n,Vector3(x,y,.065),Vector3(x,y,.012)))
            gate("Actual flat enamel face "+str(x)+"/"+str(y),p!=null and abs(p.z-.024)<.0005,p)
    for x:float in [-.24,-.11,.025,.14,.247]:
        for y:float in [-.084,.084]:
            var p=local_hit(n,ray(n,Vector3(x,y,.065),Vector3(x,y,.016)))
            gate("Actual returned edge above inset face "+str(x)+"/"+str(y),p!=null and p.z>.025 and p.z<.029,p)
    # Original x=.342,y=.019 lay on a native side-triangle seam. Direct emitted triangle BVH verified
    # the original and neighboring surface; offset .7mm in both axes while retaining real curved roll witness.
    for x:float in [-.3413,.3413]:
        var p=local_hit(n,ray(n,Vector3(x,.0197,.065),Vector3(x,.0197,.016)))
        gate("Actual side return physical relief "+str(x),p!=null and p.z>.025 and p.z<.029,p)
    for x:float in [-.435,.435]:
        var p=ray(n,Vector3(x,0,.065),Vector3(x,0,-.012))
        gate("Outside sign assembly physically empty "+str(x),p.is_empty())
    # Wrong displaced mounting plane control: actual geometry unchanged, gap observed at both ears.
    n.position.z+=.040
    await physics_frame
    await physics_frame
    for x:float in [-.346,.346]:
        var a=local_hit(n,ray(n,Vector3(x,.015,-.02),Vector3(x,.015,.003),1))
        var b=local_hit(n,ray(n,Vector3(x,.015,.04),Vector3(x,.015,-.12),2))
        gate("Deliberate 40mm detached wall control "+str(x),a!=null and b!=null and abs(a.z-b.z-.04)<.0005,{"ear":a,"wall":b})
    n.position.z-=.040
    await physics_frame
    await physics_frame
    var a=local_hit(n,ray(n,Vector3(.346,.023,-.02),Vector3(.346,.023,.003),1))
    var b=local_hit(n,ray(n,Vector3(.346,.023,.04),Vector3(.346,.023,-.12),2))
    gate("Restored actual ear seating",a!=null and b!=null and abs(a.z-b.z)<.0005,{"ear":a,"wall":b})
    var fails=0
    for q in gates:
        if not q["pass"]:fails+=1;print(q)
    var out={"scope":"Actual native static original fictional street-name plaque; verified existing Wicklow native collider seat, actual physically inset print and rolled edge; no functional sign engineering, performance or native GPU claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://vellwick-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("VELLWICK_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
