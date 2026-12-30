extends SceneTree
var gates:Array[Dictionary]=[]
func gate(n:String,p:bool,o:Variant=null)->void:gates.append({"name":n,"pass":p,"observed":o})
func ray(n:Node3D,a:Vector3,b:Vector3,mask:int=1,ex:Array[RID]=[])->Dictionary:
    return n.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(n.to_global(a),n.to_global(b),mask,ex))
func qpos(n:Node3D,q:Dictionary)->Variant:return n.to_local(q.position) if not q.is_empty() else null
func pol(rad:float,y:float,t:float)->Vector3:return Vector3(rad*cos(t),y,rad*sin(t))
func edge(i:int,p:float)->float:return TAU/10.*(i+p)+.012*sin(i*TAU/10.*3.+p*2.)
func _initialize()->void:call_deferred("run")
func run()->void:
    var sc:PackedScene=load("res://Map001/Props/B-PLANTER-004/PF_RookeryCourtEmptyMasonryPlanter.tscn")
    gate("Actual original native prefab opens",sc!=null)
    if sc==null:quit(1);return
    var n:Node3D=sc.instantiate();root.add_child(n)
    await process_frame
    await physics_frame
    await physics_frame
    var tr={"Near":0,"Far":0}
    for t in ["Near","Far"]:
        for k in ["stone","coping","mortar"]:
            var m:MeshInstance3D=n.get_node(t+"_"+k)
            var mat:StandardMaterial3D=m.material_override
            gate(t+k+" native mesh exists",m.mesh!=null and m.mesh.get_faces().size()>0)
            gate(t+k+" exact shared applicable PBR channels",mat!=null and mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null and mat.ao_texture!=null)
            gate(t+k+" correct native tier",is_equal_approx(m.visibility_range_begin,0.0 if t=="Near"else 10.)and is_equal_approx(m.visibility_range_end,10.0 if t=="Near"else 75.0))
            gate(t+k+" exact transforms",m.transform.is_equal_approx(Transform3D.IDENTITY))
            var a=m.mesh.get_aabb()
            gate(t+k+" true modeled scale bounds",a.position.y>=-.0001 and a.end.y<.47 and a.size.x<=1.09 and a.size.z<=1.09,a)
            tr[t]+=m.mesh.get_faces().size()/3
    gate("Exact native source triangles",tr.Near==19348 and tr.Far==3060,tr)
    gate("Far reduction > 50%",tr.Far<float(tr.Near)*.5)
    var b:StaticBody3D=n.get_node("StaticCollision")
    gate("Three shape roles physical concave cavity",b.get_child_count()==3)
    for q in b.get_children():gate("Actual concave exported Far triangle shell "+q.name,q.shape is ConcavePolygonShape3D and q.shape.get_faces().size()>0)
    gate("Static ornamental no other systems",n.find_children("*","RigidBody3D",true,false).is_empty() and n.find_children("*","Light3D",true,false).is_empty())
    for x:float in [-.19,0.,.19]:
        for z:float in [-.19,0.,.19]:
            var p=qpos(n,ray(n,Vector3(x,.60,z),Vector3(x,-.03,z)))
            gate("Visible actual empty interior floor, no hidden cap "+str(x)+"/"+str(z),p!=null and abs(p.y-.082)<.0006,p)
    for i in 10:
        var a=(edge(i,.25)+edge(i+1,.25))*.5
        var p=qpos(n,ray(n,pol(.423,.60,a),pol(.423,.30,a)))
        gate("Actual coping cap at high tier "+str(i),p!=null and p.y>.450 and p.y<.461,p)
        for course in 2:
            var phase=0. if course==0 else .5
            var y=.130 if course==0 else .290
            var mid=(edge(i,phase)+edge(i+1,phase))*.5
            var outer=qpos(n,ray(n,pol(.64,y,mid),pol(.25,y,mid)))
            gate("Actual individual outward stone face "+str(course)+"/"+str(i),outer!=null and Vector2(outer.x,outer.z).length()>.505 and Vector2(outer.x,outer.z).length()<.518,outer)
            var joint=qpos(n,ray(n,pol(.64,y,edge(i,phase)),pol(.25,y,edge(i,phase))))
            gate("Actual recessed radial vertical joint "+str(course)+"/"+str(i),joint!=null and Vector2(joint.x,joint.z).length()<.500 and Vector2(joint.x,joint.z).length()>.482,joint)
        var bed=qpos(n,ray(n,pol(.65,.212,a),pol(.25,.212,a)))
        gate("Actual horizontal bed joint recession "+str(i),bed!=null and Vector2(bed.x,bed.z).length()<.500,bed)
        var c=qpos(n,ray(n,pol(0,.27,a),pol(.45,.27,a)))
        gate("Actual interior ring thickness no interior solid "+str(i),c!=null and Vector2(c.x,c.z).length()>.340 and Vector2(c.x,c.z).length()<.370,c)
        var out=ray(n,pol(.61,.7,a),pol(.61,-.02,a))
        gate("Outside physical planter footprint "+str(i),out.is_empty())
    var path=OS.get_environment("ROOKERY_SIDEWALK_SCRIPT")
    gate("Original exact D-SIDEWALK-003 script by hash",FileAccess.file_exists(path) and FileAccess.get_sha256(path)=="11b4c314fb86facb0194fff6a2405384a61e13ece4aafbafcf2ea8e0f7c38aa8")
    if FileAccess.file_exists(path):
        var gd:=GDScript.new();gd.source_code=FileAccess.get_file_as_string(path);var e=gd.reload();gate("Original threshold compiles",e==OK,e)
        if e==OK:
            var w:=Node3D.new();w.set_script(gd);w.set("concrete",StandardMaterial3D.new());w.set("limestone",StandardMaterial3D.new());w.set("bed",StandardMaterial3D.new());root.add_child(w)
            await process_frame
            await physics_frame
            var m:MeshInstance3D=w.get_node("Near")
            gate("Original exact Near threshold 4700 triangles",m.mesh.get_faces().size()/3==4700,m.mesh.get_faces().size()/3)
            var slab:=StaticBody3D.new();slab.collision_layer=2
            var shape:=CollisionShape3D.new();shape.shape=m.mesh.create_trimesh_shape();slab.add_child(shape);w.add_child(slab)
            var grade:StaticBody3D=w.get_node("WalkGrade")
            n.position=Vector3(1.10,.1,-2.64)
            await physics_frame
            await physics_frame
            var valid_support=0
            for i in 16:
                var a=.192+i*TAU/16.
                var g=qpos(n,ray(n,pol(.31,.04,a),pol(.31,-.025,a),2))
                var foot=qpos(n,ray(n,pol(.31,-.02,a),pol(.31,.005,a),1,[grade.get_rid()]))
                gate("Actual original grade under solid detached base "+str(i),g!=null and foot!=null and abs(foot.y)<.0004 and g.y<=.0006 and g.y>-.010,g)
                if g!=null and abs(g.y)<.0006:valid_support+=1
            gate("Broad base receives at least twelve of 16 actual direct support samples",valid_support>=12,valid_support)
            n.position.y+=.025;await physics_frame;await physics_frame
            var neg=qpos(n,ray(n,pol(.31,.04,.192),pol(.31,-.05,.192),2))
            gate("Deliberately lifted 25mm original ground gap",neg!=null and abs(neg.y+.025)<.001,neg)
    var fails=0
    for v in gates:
        if not v.pass:fails+=1;print(v)
    var out={"scope":"Original static decorative unplanted masonry ring planter; actual tier meshes, exact registered material refs, true inner cavity, physical joints, original D-SIDEWALK-003 grade by source hash. No performance/GPU claim.","engine":Engine.get_version_info(),"gates":gates,"total":gates.size(),"failed":fails,"passed":gates.size()-fails}
    var f=FileAccess.open("res://rookery-validation.json",FileAccess.WRITE);f.store_string(JSON.stringify(out,"  "))
    print("ROOKERY_R2_NATIVE ",gates.size()-fails,"/",gates.size());quit(1 if fails else 0)
