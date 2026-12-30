extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,v:bool,o:Variant=null)->void:
    gates.append({"name":n,"pass":v,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1,exclude:Array[RID]=[])->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask,exclude))
func hit(n:Node3D,r:Dictionary)->Variant:
    return n.to_local(r.position) if not r.is_empty() else null
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-STREET_SIGN-002/PF_CanalWalkDistrictMarker.tscn")
    gate("Actual native original district marker opened",sc!=null)
    if sc==null:quit(1);return
    var n:Node3D=sc.instantiate()
    root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tri={"Near":0,"Far":0}
    for t in ["Near","Far"]:
        for role in ["cast","zinc","seal","face"]:
            var m:MeshInstance3D=n.get_node(t+"_"+role)
            var mat:StandardMaterial3D=m.material_override
            gate(t+role+" actual native imported mesh",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(t+role+" actual original PBR refs",mat!=null and mat.albedo_texture!=null and mat.roughness_texture!=null and mat.normal_texture!=null)
            gate(t+role+" correct native LOD",is_equal_approx(m.visibility_range_begin,0. if t=="Near"else 9.)and is_equal_approx(m.visibility_range_end,9. if t=="Near"else 75.))
            if role=="face":
                gate(t+" exact rough-enamel fictional graphic native texture",mat.albedo_texture.get_width()==1024 and mat.albedo_texture.get_height()==1600 and mat.albedo_texture.resource_path.ends_with("CanalWalk_Original_District_Wayfinding_Enamel_BaseColor.png"),Vector2(mat.albedo_texture.get_width(),mat.albedo_texture.get_height()))
                gate(t+" actual separate original rough paint/print map",mat.roughness_texture.resource_path.ends_with("CanalWalk_Rough_Enamel_and_Print_Roughness.png"))
            tri[t]+=m.mesh.get_faces().size()/3
    gate("Actual native triangle totals",tri["Near"]==8280 and tri["Far"]==4032,tri)
    gate("Far reduction above half",float(tri["Far"])/float(tri["Near"])<.5)
    gate("Twelve actual structural collision components",n.get_node("StaticCollision").get_child_count()==12)
    gate("No traffic controls, moving bodies or lights",n.find_children("*","RigidBody3D",true,false).is_empty()and n.find_children("*","Light3D",true,false).is_empty())
    # Exact visual-scale base and single post.
    for x:float in [-.076,-.029,.031,.074]:
        for z:float in [-.062,.059]:
            var p=hit(n,ray(n,Vector3(x,-.03,z),Vector3(x,.009,z)))
            gate("Actual grade-seated base "+str(x)+"/"+str(z),p!=null and abs(p.y)<.0002,p)
    for s:float in [-1.,1.]:
        for y:float in [.41,.79,1.04]:
            var p=hit(n,ray(n,Vector3(s*.13,y,.005),Vector3(0,y,.005)))
            gate("Actual single rounded square post dimensions "+str(s)+"/"+str(y),p!=null and abs(abs(p.x)-.035)<.001,p)
        var p=hit(n,ray(n,Vector3(s*.14,.075,.006),Vector3(0,.075,.006)))
        gate("Actual independent base sleeve "+str(s),p!=null and abs(p.x)>.052 and abs(p.x)<.06,p)
    var top=hit(n,ray(n,Vector3(.004,1.96,.003),Vector3(.004,1.87,.003)))
    gate("Actual separate top cap height",top!=null and abs(top.y-1.927)<.001,top)
    # Real two separate band collars and true forward seat, not printed attachments.
    for y:float in [1.32,1.66]:
        for s:float in [-1.,1.]:
            var p=hit(n,ray(n,Vector3(s*.12,y+.004,.004),Vector3(0,y+.004,.004)))
            gate("Actual surrounding collar envelope "+str(y)+"/"+str(s),p!=null and abs(p.x)>.043 and abs(p.x)<.05,p)
        var p=hit(n,ray(n,Vector3(.095,y+.004,.048),Vector3(0,y+.004,.048)))
        gate("Actual forward plaque seat outside post width "+str(y),p!=null and p.x>.06 and p.x<.08,p)
    for x:float in [-.151,-.069,.018,.093,.151]:
        for y:float in [1.265,1.400,1.555,1.709]:
            var p=hit(n,ray(n,Vector3(x,y,.105),Vector3(x,y,.049)))
            gate("Actual original enamel face recessed "+str(x)+"/"+str(y),p!=null and abs(p.z-.068)<.0006,p)
    for y:float in [1.49-.313,1.49+.313]:
        for x:float in [-.115,-.032,.051,.117]:
            var p=hit(n,ray(n,Vector3(x,y,.105),Vector3(x,y,.049)))
            gate("Actual raised returned rim physical depth "+str(x)+"/"+str(y),p!=null and p.z>.069 and p.z<.074,p)
    for x:float in [-.253,.253]:
        var p=ray(n,Vector3(x,1.51,.115),Vector3(x,1.51,-.05))
        gate("Outside sign width physically empty "+str(x),p.is_empty())
    # Exact original existing sidewalk geometry script read in memory by SHA; native neutral diagnostic material only.
    var path=OS.get_environment("CANAL_SIDEWALK_SCRIPT")
    gate("Original registered sidewalk script exact",not path.is_empty()and FileAccess.file_exists(path)and FileAccess.get_sha256(path)=="11b4c314fb86facb0194fff6a2405384a61e13ece4aafbafcf2ea8e0f7c38aa8")
    if not path.is_empty()and FileAccess.file_exists(path):
        var gd:=GDScript.new()
        gd.source_code=FileAccess.get_file_as_string(path)
        var e=gd.reload()
        gate("Original sidewalk source compiled",e==OK,e)
        if e==OK:
            var w:=Node3D.new()
            w.set_script(gd)
            w.set("concrete",StandardMaterial3D.new());w.set("limestone",StandardMaterial3D.new());w.set("bed",StandardMaterial3D.new())
            root.add_child(w)
            await process_frame
            await physics_frame
            var m:MeshInstance3D=w.get_node("Near")
            gate("Actual existing threshold Near geometry",m.mesh.get_faces().size()/3==4700,m.mesh.get_faces().size()/3)
            var slab:=StaticBody3D.new()
            slab.collision_layer=2
            var shape:=CollisionShape3D.new();shape.shape=m.mesh.create_trimesh_shape();slab.add_child(shape);w.add_child(slab)
            var walk:StaticBody3D=w.get_node("WalkGrade")
            gate("Actual original 1.8x4m walk grade body",walk!=null and walk.get_child(0).shape.size.is_equal_approx(Vector3(1.8,.13,4.)),walk.get_child(0).shape.size)
            n.position=Vector3(1.44,.1,-2.55)
            await physics_frame
            await physics_frame
            var b:StaticBody3D=n.get_node("StaticCollision")
            for x:float in [-.075,-.028,.032,.075]:
                for z:float in [-.058,.006,.058]:
                    var orig=hit(n,ray(n,Vector3(x,.07,z),Vector3(x,-.05,z),2))
                    var proxy=hit(n,ray(n,Vector3(x,.07,z),Vector3(x,-.05,z),1,[b.get_rid()]))
                    var base=hit(n,ray(n,Vector3(x,-.02,z),Vector3(x,.008,z),1,[walk.get_rid()]))
                    gate("Actual ground/plate/walk proxy contact "+str(x)+"/"+str(z),orig!=null and proxy!=null and base!=null and abs(orig.y)<.001 and abs(proxy.y)<.0005 and abs(base.y)<.0005,{"original_mesh":orig,"original_proxy":proxy,"base":base})
            n.position.y+=.025
            await physics_frame
            await physics_frame
            var neg=hit(n,ray(n,Vector3(.053,.06,.046),Vector3(.053,-.05,.046),2))
            gate("Deliberate 25mm grade lift negative",neg!=null and abs(neg.y+.025)<.001,neg)
    var fails=0
    for q in gates:
        if not q["pass"]:fails+=1;print(q)
    var out={"scope":"Native actual inert original fictional freestanding marker; true grade, post, collars, layered graphic plate, exact original threshold geometry direct reference and diagnostic neutral material. No gameplay traffic control GPU or target performance claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"passed":gates.size()-fails,"failed":fails}
    var f=FileAccess.open("res://canalwalk-validation.json",FileAccess.WRITE)
    f.store_string(JSON.stringify(out,"  "))
    print("CANALWALK_NATIVE ",gates.size()-fails,"/",gates.size())
    quit(1 if fails else 0)
