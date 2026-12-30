extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask))
func pos(n:Node3D,r:Dictionary)->Variant:
    return null if r.is_empty() else n.to_local(r.position)
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-STREET_SIGN-005/PF_HavencrossFictionalProjectedDistrictMarker.tscn")
    var wr:PackedScene=load("res://PF_ExactWicklowCollisionReceiver.tscn")
    gate("Actual native asset and existing Wicklow collider scene load",sc!=null and wr!=null)
    if sc==null or wr==null:quit(1);return
    root.add_child(wr.instantiate())
    var n:Node3D=sc.instantiate()
    n.position=Vector3(2,2.70,.25);root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tr={"Near":0,"Far":0}
    for tier in ["Near","Far"]:
        for role in ["face","edge","bracket","pad"]:
            var m:MeshInstance3D=n.get_node(tier+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(tier+role+" actual native meshes",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(tier+role+" actual material channels",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(tier+role+" native LOD",is_equal_approx(m.visibility_range_begin,0.0 if tier=="Near" else 8.0) and is_equal_approx(m.visibility_range_end,8.0 if tier=="Near" else 70.0))
            gate(tier+role+" identity",m.transform.is_equal_approx(Transform3D.IDENTITY))
            var a=m.mesh.get_aabb()
            gate(tier+role+" world-unit projection bounds",a.position.z>=-.0001 and a.end.z<=.518 and a.size.y<.30,a)
            if role=="face":
                gate(tier+" independent original 896x560 printed artwork",mat.albedo_texture.get_width()==896 and mat.albedo_texture.get_height()==560 and mat.albedo_texture.resource_path.ends_with("Havencross_Original_Two_Sided_Glazed_Print.png"))
                gate(tier+" material not bare metallic polished steel",mat.metallic==0.0 and mat.roughness_texture.resource_path.ends_with("Havencross_Glaze_Independent_Roughness.png"))
            tr[tier]+=m.mesh.get_faces().size()/3
    gate("Native exact source triangle totals",tr.Near==3456 and tr.Far==1392,tr)
    gate("Far triangle reduction",tr.Far<float(tr.Near)*.5)
    gate("Ten actual static collider shapes",n.get_node("StaticCollision").get_child_count()==10)
    gate("Actual rolled rim separate concave collider",n.get_node("StaticCollision/Shape_Rolled_Perimeter_Enamel_Rim").shape is ConcavePolygonShape3D)
    gate("Passive only no dynamic or lights",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    for x:float in [-.030,-.015,.015,.030]:
        for y:float in [-.11,-.04,.04,.11]:
            var pad=pos(n,ray(n,Vector3(x,y,-.025),Vector3(x,y,.006),1))
            var w=pos(n,ray(n,Vector3(x,y,.035),Vector3(x,y,-.15),2))
            gate("Projected sign real wall pad seating "+str(x)+"/"+str(y),pad!=null and w!=null and abs(pad.z)<.0003 and abs(w.z)<.0003 and abs(pad.z-w.z)<.0005,{"pad":pad,"wall":w})
    for z:float in [.18,.24,.32,.40,.46]:
        for y:float in [-.069,0.,.071]:
            var a=pos(n,ray(n,Vector3(.06,y,z),Vector3(-.005,y,z)))
            var b=pos(n,ray(n,Vector3(-.06,y,z),Vector3(.005,y,z)))
            gate("Both opaque face plates actually intersect "+str(z)+"/"+str(y),a!=null and b!=null and abs(a.x-.0124)<.0006 and abs(b.x+.0124)<.0006,{"A":a,"B":b})
    for y:float in [-.095,.095]:
        for z:float in [.055,.095,.138]:
            var r=pos(n,ray(n,Vector3(.055,y,z),Vector3(-.05,y,z)))
            gate("Separate physical projection supports "+str(y)+"/"+str(z),r!=null and r.x>.007,r)
    for y:float in [-.095,.095]:
        var a=pos(n,ray(n,Vector3(.06,y,.145),Vector3(0,y,.145)))
        var b=pos(n,ray(n,Vector3(-.06,y,.145),Vector3(0,y,.145)))
        gate("Art border free of protruding support in both views "+str(y),a!=null and b!=null and abs(a.x-.0124)<.0006 and abs(b.x+.0124)<.0006,{"A":a,"B":b})
    var air=ray(n,Vector3(.060,0,.076),Vector3(-.060,0,.076))
    gate("True opening between projecting supports",air.is_empty())
    gate("Outside distal blade silhouette",ray(n,Vector3(.06,0,.55),Vector3(-.06,0,.55)).is_empty())
    n.position.z+=.04
    await physics_frame
    await physics_frame
    var a=pos(n,ray(n,Vector3(.025,.025,-.03),Vector3(.025,.025,.006),1))
    var b=pos(n,ray(n,Vector3(.025,.025,.035),Vector3(.025,.025,-.15),2))
    gate("Deliberate separated wall-pad reject control",a!=null and b!=null and abs(a.z-b.z-.04)<.0005,{"pad":a,"wall":b})
    n.position.z-=.04
    await physics_frame
    await physics_frame
    a=pos(n,ray(n,Vector3(.025,.025,-.03),Vector3(.025,.025,.006),1));b=pos(n,ray(n,Vector3(.025,.025,.035),Vector3(.025,.025,-.15),2))
    gate("Restored native contact",a!=null and b!=null and abs(a.z-b.z)<.0005,{"pad":a,"wall":b})
    var fails=0
    for q in gates:
        if not q.pass:fails+=1;print(q)
    var report={"scope":"Original static fictional neighborhood district sign; actual native Godot physics, mesh, LOD, PBR references and exact existing original Wicklow receiver contact. No actual gameside performance or GPU visual claim.","engine":Engine.get_version_info(),"gates":gates,"passed":gates.size()-fails,"failed":fails,"total":gates.size()}
    var f=FileAccess.open("res://havencross-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(report,"  "))
    print("HAVENCROSS_R2_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
