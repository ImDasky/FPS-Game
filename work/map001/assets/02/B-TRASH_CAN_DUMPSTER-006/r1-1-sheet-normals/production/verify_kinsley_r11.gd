extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1,exclude:Array[RID]=[])->Dictionary:
    var q=PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask,exclude)
    return n.get_world_3d().direct_space_state.intersect_ray(q)
func lp(n:Node3D,r:Dictionary)->Variant:
    return n.to_local(r.position) if not r.is_empty() else null
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-TRASH_CAN_DUMPSTER-006/revisions/r1_1/PF_KinsleyMewsDReceptacle_R1_1.tscn")
    gate("Actual native packed fixture loaded",sc!=null)
    if sc==null:quit(1);return
    var n:Node3D=sc.instantiate()
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0}
    for t in ["Near","Far"]:
        for role in ["paint","base","zinc","liner"]:
            var m:MeshInstance3D=n.get_node(t+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(t+role+" actual imported native mesh",m.mesh!=null and m.mesh.get_faces().size()>0)
            if role=="paint":
                gate(t+" actual revised paint normal-stream mesh",m.mesh.resource_path.contains("revisions/r1_1/meshes/SM_Kinsley_paint_"),m.mesh.resource_path)
            gate(t+role+" full applicable original PBR refs",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(t+role+" correct LOD",is_equal_approx(m.visibility_range_begin,0. if t=="Near"else 6.) and is_equal_approx(m.visibility_range_end,6. if t=="Near"else 45.))
            tri[t]+=m.mesh.get_faces().size()/3
    gate("Actual native triangles",tri["Near"]==15552 and tri["Far"]==7864,tri)
    gate("Far triangle efficiency reduction at least 45 percent",float(tri["Far"])/float(tri["Near"])<.55)
    gate("Nine static actual structural shapes",n.get_node("StaticCollision").get_child_count()==9)
    gate("Actual perforated receiver is exact concave mesh",n.get_node("StaticCollision/Shape_Continuously_Punched_D_Curved_Front_Skin").shape is ConcavePolygonShape3D)
    gate("Passive visual asset no dynamic or lighting nodes",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    var centers=[]
    # 54 real Far physical through-holes. Test center gap before independent liner, adjacent solid webs, true liner behind.
    for i in range(9):
        var u=-PI/2.+PI/9.*(float(i)+.5)
        var normal=Vector3(sin(u)/.207,0,cos(u)/.193).normalized()
        for j in range(1,7):
            var y=.086+(.647-.086)/8.*(float(j)+.5)
            var p=Vector3(.207*sin(u),y,-.065+.193*cos(u))
            centers.append(p)
            var clear=ray(n,p+normal*.017,p-normal*.009)
            # The original same-u ray landed on a native triangle seam in columns 5/7.
            # Keep the physically solid adjacent web, but sample a measured sub-mm offset away from that seam.
            var uweb=u+.003
            var wn=Vector3(sin(uweb)/.207,0,cos(uweb)/.193).normalized()
            var wp=Vector3(.207*sin(uweb),y+.0307,-.065+.193*cos(uweb))
            var solid=ray(n,wp+wn*.017,wp-wn*.009)
            var liner=ray(n,p+normal*.010,p-normal*.050)
            var q=lp(n,liner)
            gate("Actual through hole clear "+str(i)+"/"+str(j),clear.is_empty(),lp(n,clear))
            gate("Adjacent actual metal web "+str(i)+"/"+str(j),not solid.is_empty(),lp(n,solid))
            var rec:float=(p-q).dot(normal) if q!=null else -1.
            gate("Independent recessed liner behind actual hole "+str(i)+"/"+str(j),rec>.010 and rec<.040,rec)
    # Genuine open top; rays remain free until deep liner floor, not a fake flat receiver.
    for x:float in [-.119,-.061,.017,.073,.121]:
        for z:float in [-.054,-.012,.037,.075]:
            var floor=lp(n,ray(n,Vector3(x,.74,z),Vector3(x,.075,z)))
            if (x*x/(.176*.176)+(z+.065)*(z+.065)/(.165*.165))>.99:
                gate("Actual curved D throat rim negative outside opening "+str(x)+"/"+str(z),floor!=null and floor.y>.64 and floor.y<.68,floor)
            else:
                gate("Actual deep empty D-liner floor "+str(x)+"/"+str(z),floor!=null and abs(floor.y-.110)<.001,floor)
    for x:float in [-.14,-.061,.075,.139]:
        var r=lp(n,ray(n,Vector3(x,-.03,-.021),Vector3(x,.024,-.021)))
        gate("Actual grade plinth "+str(x),r!=null and abs(r.y)<.0002,r)
    for x:float in [-.25,.25]:
        var r=ray(n,Vector3(x,-.03,-.021),Vector3(x,.05,-.021))
        gate("Outside plinth empty "+str(x),r.is_empty(),lp(n,r))
    # Deliberately block one actual hole center with a wrong solid visual shortcut. Test then remove control.
    var c:Vector3=centers[26]
    var wrong:=StaticBody3D.new();wrong.collision_layer=1
    var ss:=CollisionShape3D.new();var box:=BoxShape3D.new();box.size=Vector3(.018,.028,.018)
    ss.shape=box;wrong.add_child(ss);n.add_child(wrong);wrong.position=c
    await physics_frame
    await physics_frame
    var mid=ray(n,c+Vector3(0,0,.017),c-Vector3(0,0,.009))
    # centers[26] is at u=0 (column 4). Ensure wrong solid is observed, then same real hole clear.
    gate("Deliberate filled-hole negative detected",not mid.is_empty(),lp(n,mid))
    wrong.free()
    await physics_frame
    await physics_frame
    gate("Same real aperture restored",ray(n,c+Vector3(0,0,.017),c-Vector3(0,0,.009)).is_empty())
    # Existing exact original threshold geometry script read directly, not duplicated. Diagnostic neutral materials only.
    var path=OS.get_environment("KINSL_SIDEWALK_SCRIPT")
    gate("Existing exact registered sidewalk source file",not path.is_empty() and FileAccess.file_exists(path) and FileAccess.get_sha256(path)=="11b4c314fb86facb0194fff6a2405384a61e13ece4aafbafcf2ea8e0f7c38aa8")
    if not path.is_empty() and FileAccess.file_exists(path):
        var gd:=GDScript.new();gd.source_code=FileAccess.get_file_as_string(path)
        var e=gd.reload()
        gate("Original sidewalk source compiled directly",e==OK,e)
        if e==OK:
            var w:=Node3D.new();w.set_script(gd)
            w.set("concrete",StandardMaterial3D.new());w.set("limestone",StandardMaterial3D.new());w.set("bed",StandardMaterial3D.new())
            root.add_child(w)
            await process_frame
            await physics_frame
            var near:MeshInstance3D=w.get_node("Near")
            var raw:=near.mesh.get_faces().size()/3
            gate("Actual original generated Near threshold triangles",raw>1000,raw)
            var slab:=StaticBody3D.new();slab.collision_layer=2
            var shape:=CollisionShape3D.new();shape.shape=near.mesh.create_trimesh_shape();slab.add_child(shape);w.add_child(slab)
            var walk:StaticBody3D=w.get_node("WalkGrade")
            gate("Actual original 1.8m x 4m detached walk proxy",walk!=null and walk.get_child(0).shape.size.is_equal_approx(Vector3(1.8,.13,4.0)),walk.get_child(0).shape.size)
            n.position=Vector3(1.44,.1,-2.55)
            await physics_frame
            await physics_frame
            var binbody:StaticBody3D=n.get_node("StaticCollision")
            for x:float in [-.133,-.055,.063,.132]:
                for z:float in [-.058,-.012,.048]:
                    var grade=lp(n,ray(n,Vector3(x,.06,z),Vector3(x,-.03,z),2))
                    var walkgrade=lp(n,ray(n,Vector3(x,.07,z),Vector3(x,-.03,z),1,[binbody.get_rid()]))
                    var plinth=lp(n,ray(n,Vector3(x,-.018,z),Vector3(x,.007,z),1,[walk.get_rid()]))
                    gate("Actual existing slab/grade/plinth coincident "+str(x)+"/"+str(z),grade!=null and walkgrade!=null and plinth!=null and abs(grade.y)<.001 and abs(walkgrade.y)<.0005 and abs(plinth.y)<.0005,{"actual_mesh":grade,"walk_proxy":walkgrade,"plinth":plinth})
            n.position.y+=.025
            await physics_frame
            await physics_frame
            var neg=lp(n,ray(n,Vector3(.045,.07,-.03),Vector3(.045,-.05,-.03),2))
            gate("Deliberately lifted prop control 25mm actual slab gap",neg!=null and abs(neg.y+.025)<.001,neg)
    var fails=0
    for g in gates:
        if not g["pass"]:fails+=1;print(g)
    var out={"scope":"Native passive actual D-shaped plated prop, 54 physical pierced holes, true liner and exact existing threshold geometry script using diagnostic neutral materials; no actual dynamic system, GPU or map performance claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://kinsley-r11-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("KINSLEY_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
