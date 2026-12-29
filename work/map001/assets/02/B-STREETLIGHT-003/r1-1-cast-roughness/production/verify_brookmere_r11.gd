extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray_local(n:Node3D,a:Vector3,b:Vector3,mask:int=1)->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask))
func _initialize()->void:call_deferred("run")
func lr(n:Node3D,r:Dictionary)->Variant:
    return n.to_local(r.position) if not r.is_empty() else null
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-STREETLIGHT-003/revisions/r1_1/PF_BrookmereLaneWallFixture_R1_1.tscn")
    var wallsc:PackedScene=load("res://PF_ExactWicklowCollisionReceiver.tscn")
    gate("Actual native fixture and exact registered wall fixture loaded",sc!=null and wallsc!=null)
    if sc==null or wallsc==null:quit(1);return
    var w:Node3D=wallsc.instantiate()
    root.add_child(w)
    var n:Node3D=sc.instantiate()
    n.position=Vector3(2.,2.69,.25)
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0}
    for t in ["Near","Far"]:
        for role in ["cast","zinc","seal","opal"]:
            var m:MeshInstance3D=n.get_node(t+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(t+role+" actual imported mesh",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(t+role+" actual PBR dependencies",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(t+role+" nonemissive passive surface",not mat.emission_enabled)
            gate(t+role+" static LOD range",is_equal_approx(m.visibility_range_begin,0.0 if t=="Near" else 7.0) and is_equal_approx(m.visibility_range_end,7.0 if t=="Near" else 55.0))
            gate(t+role+" exact relative transform",m.transform.is_equal_approx(Transform3D.IDENTITY))
            if role=="cast":
                gate(t+" actual corrected cast roughness",mat.roughness_texture.resource_path.ends_with("Brookmere_CastPaint_DirectionalBiasCorrected_Roughness.png"),mat.roughness_texture.resource_path)
            elif role=="zinc":
                gate(t+" original exposed zinc roughness unchanged",mat.roughness_texture.resource_path.ends_with("Fenwick_ReturnedZinc_Roughness.png"),mat.roughness_texture.resource_path)
            tri[t]+=m.mesh.get_faces().size()/3
    gate("Actual triangle totals",tri["Near"]==7584 and tri["Far"]==3168,tri)
    gate("Far reduction over half",float(tri["Far"])/float(tri["Near"])<.5)
    gate("Eight separate actual collision components",n.get_node("StaticCollision").get_child_count()==8)
    gate("Opaque fixed insert has solid exact vertex convex collision",n.get_node("StaticCollision/Shape_Opaque_Frosted_Fixed_Insert").shape is ConvexPolygonShape3D)
    gate("True cast hood has authored concave shape",n.get_node("StaticCollision/Shape_Cast_Roof_With_Real_Recess").shape is ConcavePolygonShape3D)
    gate("No actual Light3D or rigid bodies",n.find_children("*","Light3D",true,false).is_empty() and n.find_children("*","RigidBody3D",true,false).is_empty())
    # Native exact registered backing face and actual rear plate seal test from opposite sides, no guessed receiver plane.
    for x:float in [-.05,-.021,.019,.052]:
        for y:float in [-.079,-.027,.026,.078]:
            var plate=ray_local(n,Vector3(x,y,-.035),Vector3(x,y,.003),1)
            var wall=ray_local(n,Vector3(x,y,.045),Vector3(x,y,-.12),2)
            var a=lr(n,plate)
            var b=lr(n,wall)
            gate("Actual plate wall plane seat "+str(x)+"/"+str(y),a!=null and b!=null and abs(a.z)<.0003 and abs(b.z)<.0003 and abs(a.z-b.z)<.0004,{"plate":a,"wall":b})
    for x:float in [-.11,.11]:
        var rr=ray_local(n,Vector3(x,.016,-.03),Vector3(x,.016,.027),1)
        gate("Exterior wall-plane outside plate empty "+str(x),rr.is_empty(),lr(n,rr))
    # Actual below-hood opaque insert is recessed relative to cast perimeter. Test dense native solid surface witnesses.
    for x:float in [-.106,-.067,-.033,.017,.061,.104]:
        for z:float in [.211,.248,.285,.323,.361]:
            var r=ray_local(n,Vector3(x,-.09,z),Vector3(x,.086,z))
            var p=lr(n,r)
            gate("Actual opaque fixed insert underside "+str(x)+"/"+str(z),p!=null and p.y>.047 and p.y<.065,p)
    for x:float in [-.161,.161]:
        for z:float in [.235,.287,.347]:
            var r=ray_local(n,Vector3(x,-.09,z),Vector3(x,.083,z))
            var p=lr(n,r)
            gate("Cast rim is physically below opaque insert "+str(x)+"/"+str(z),p!=null and p.y>.037 and p.y<.048,p)
    for x:float in [-.217,.217]:
        var r=ray_local(n,Vector3(x,-.08,.291),Vector3(x,.239,.291))
        gate("True outside hood empty "+str(x),r.is_empty(),lr(n,r))
    for x:float in [-.117,-.045,.013,.074,.124]:
        for z:float in [.214,.291,.368]:
            var r=ray_local(n,Vector3(x,.269,z),Vector3(x,.08,z))
            var p=lr(n,r)
            gate("Real formed cast crown "+str(x)+"/"+str(z),p!=null and p.y>.16 and p.y<.213,p)
    for s:float in [-1.,1.]:
        var r=ray_local(n,Vector3(s*.12,.050,.078),Vector3(0,.050,.078))
        var p=lr(n,r)
        gate("Actual swept bracket volume "+str(s),p!=null and abs(p.x)>.037 and abs(p.x)<.061,p)
    # Wrong shifted fixture leaves a 40mm separated wall contact while geometry itself stays unchanged.
    n.position.z+=.04
    await physics_frame
    await physics_frame
    for x:float in [-.032,.032]:
        var plate=lr(n,ray_local(n,Vector3(x,.02,-.020),Vector3(x,.02,.003),1))
        var wall=lr(n,ray_local(n,Vector3(x,.02,.045),Vector3(x,.02,-.12),2))
        gate("Deliberately separated mount control detects actual 40mm gap "+str(x),plate!=null and wall!=null and abs(plate.z-wall.z-.04)<.0005,{"plate":plate,"wall":wall})
    n.position.z-=.04
    await physics_frame
    await physics_frame
    var plate=lr(n,ray_local(n,Vector3(.026,.033,-.02),Vector3(.026,.033,.003),1))
    var wall=lr(n,ray_local(n,Vector3(.026,.033,.045),Vector3(.026,.033,-.12),2))
    gate("Restored actual wall plate fit",plate!=null and wall!=null and abs(plate.z-wall.z)<.0005,{"plate":plate,"wall":wall})
    var fails=0
    for g in gates:
        if not g["pass"]:fails+=1;print(g)
    var out={"scope":"Godot native passive wall fixture, registered original Wicklow native receiving collision shapes; no actual light, electrical, gameplay, GPU or performance claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://brookmere-r11-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("BROOKMERE_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
