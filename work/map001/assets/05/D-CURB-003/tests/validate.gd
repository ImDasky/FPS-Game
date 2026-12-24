extends SceneTree
const C=preload("res://source/D-CURB-003.tscn")
const OC=preload("res://D-CURB-001.tscn")
const ROAD=preload("res://D-ROAD-001.tscn")
const WALK=preload("res://D-SIDEWALK-001.tscn")
var issues:Array[String]=[]
func need(b:bool,msg:String)->void:if not b:issues.append(msg)
func _initialize()->void:call_deferred("run")
func add(p:PackedScene,v:Vector3)->Node3D:
    var o:Node3D=p.instantiate();o.position=v;root.add_child(o);return o
func v3(p:Vector3)->Array:return [p.x,p.y,p.z]
func ray(x:float,z:float)->Dictionary:
    return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.30,z),Vector3(x,-.30,z),1))
func findmesh(n:Node)->MeshInstance3D:
    if n is MeshInstance3D:return n
    for c in n.get_children():
        var f:=findmesh(c)
        if f!=null:return f
    return null
func cap(n:MeshInstance3D,z:float)->Dictionary:
    var vs:PackedVector3Array=n.mesh.surface_get_arrays(1)[Mesh.ARRAY_VERTEX];var result:Dictionary={}
    for local in vs:
        var p:=n.to_global(local)
        if absf(p.z-z)<.000002:result[Vector2i(roundi(p.x*100000.),roundi(p.y*100000.))]=true
    return result
func stat(m:ArrayMesh)->Array:
    var data=[]
    for i in m.get_surface_count():
        var ar:=m.surface_get_arrays(i);var ix:PackedInt32Array=ar[Mesh.ARRAY_INDEX];var p:PackedVector3Array=ar[Mesh.ARRAY_VERTEX]
        var n:PackedVector3Array=ar[Mesh.ARRAY_NORMAL];var u:PackedVector2Array=ar[Mesh.ARRAY_TEX_UV];var tang:PackedFloat32Array=ar[Mesh.ARRAY_TANGENT]
        var deg=0;var uvdeg=0;var badn=0
        for j in range(0,ix.size(),3):
            var aa:=ix[j];var bb:=ix[j+1];var cc:=ix[j+2]
            var gv:=(p[bb]-p[aa]).cross(p[cc]-p[aa]);var uv:float=(u[bb]-u[aa]).cross(u[cc]-u[aa])
            if gv.length_squared()<1e-20:deg+=1
            if absf(uv)<1e-10:uvdeg+=1
            if not n[aa].is_finite() or gv.normalized().dot(n[aa])>-.95:badn+=1
        data.append({"triangles":ix.size()/3,"verts":p.size(),"tangents":tang.size()/4,"degenerate":deg,"uvdegenerate":uvdeg,"normalbad":badn,"material":m.surface_get_material(i).resource_path})
        need(deg==0 and uvdeg==0 and badn==0 and tang.size()==4*p.size(),"mesh errors surface "+str(i)+": "+str(data[-1]))
    return data
func dump(n:MeshInstance3D)->Array:
    var out=[]
    for role in n.mesh.get_surface_count():
        var ar=n.mesh.surface_get_arrays(role);var one={"p":[],"n":[],"u":[],"ix":Array(ar[Mesh.ARRAY_INDEX])}
        for x:Vector3 in ar[Mesh.ARRAY_VERTEX]: one.p.append(v3(n.to_global(x)))
        for x:Vector3 in ar[Mesh.ARRAY_NORMAL]:one.n.append(v3(n.global_transform.basis*x))
        for x:Vector2 in ar[Mesh.ARRAY_TEX_UV]:one.u.append([x.x,x.y])
        out.append(one)
    return out
func walking(x:float,y:float,s:float,dx:float)->Dictionary:
    var body:=CharacterBody3D.new();body.collision_layer=0;body.collision_mask=1;body.floor_snap_length=.13;body.floor_max_angle=deg_to_rad(45.)
    var cs:=CollisionShape3D.new();var sh:=CapsuleShape3D.new();sh.radius=.30;sh.height=1.7;cs.shape=sh;body.add_child(cs);root.add_child(body)
    body.position=Vector3(x,y,s)
    for k in 12:
        await physics_frame;body.velocity=Vector3(0,-.65,0);body.move_and_slide()
    var start:=body.position;var grounded=0;var walls=0
    for k in 76:
        await physics_frame;body.velocity=Vector3(1.35*dx,-.6,0);body.move_and_slide();if body.is_on_floor():grounded+=1
        if body.is_on_wall():walls+=1
    var end:=body.position;body.queue_free();return {"start":v3(start),"end":v3(end),"net_m":absf(end.x-start.x),"grounded":grounded,"steps":76,"wall":walls}
func run()->void:
    var lo=add(C,Vector3.ZERO);var left=add(OC,Vector3(0,0,4));var right=add(OC,Vector3(0,0,-4))
    var rr=add(ROAD,Vector3(-8,0,0));var ww=add(WALK,Vector3.ZERO)
    add(ROAD,Vector3(12,0,0));var twin=add(C,Vector3(20.02,0,0));add(WALK,Vector3(20,0,0));add(OC,Vector3(40,0,0))
    await physics_frame;await physics_frame
    var near:MeshInstance3D=findmesh(lo.get_node("Near"));var far:MeshInstance3D=findmesh(lo.get_node("Far"))
    var verify=[]
    for lod in ["Near","Far"]:
        var lowmesh=findmesh(lo.get_node(lod))
        for source_lod in ["Near","Far"]:
            var sa=cap(lowmesh,0.);var sb=cap(findmesh(left.get_node(source_lod)),0.)
            var ea=cap(lowmesh,-4.);var eb=cap(findmesh(right.get_node(source_lod)),-4.)
            var ok=sa.size()==7 and ea.size()==7 and sa==sb and ea==eb;need(ok,"actual end joint "+lod+" "+source_lod+" sizes "+str([sa.size(),sb.size(),ea.size(),eb.size()]))
            verify.append({"new":lod,"old":source_lod,"start7":sa==sb,"end7":ea==eb})
    var stnear=stat(near.mesh);var stfar=stat(far.mesh)
    need(near.mesh.surface_get_material(0)==findmesh(left.get_node("Near")).get_surface_override_material(0),"exact authentic established limestone resource")
    need(near.mesh.surface_get_material(1)==findmesh(left.get_node("Near")).get_surface_override_material(1),"exact authentic established joint resource")
    var grades=[];var jointchecks=0
    for s:float in [.01,.32,.6,1.,1.5,1.8,2.,2.2,2.5,3.,3.4,3.68,3.99]:
        var front_x:float=lo.place(s,.030,0.).x
        var hit=ray(front_x,-s);var back=ray(.197,-s);var roadedge=ray(-.001,-s);var swalk=ray(.201,-s)
        var expected:float=lo.top(s);need(not hit.is_empty() and absf(hit.position.y-expected)<.0015,"taper low at "+str(s))
        need(not back.is_empty() and absf(back.position.y-.10)<.0005 and not roadedge.is_empty() and absf(roadedge.position.y)<.0005 and not swalk.is_empty() and absf(swalk.position.y-.10)<.0005,"real street grade edges at "+str(s))
        grades.append([s,expected,null if hit.is_empty() else hit.position.y,null if back.is_empty() else back.position.y])
        if not back.is_empty() and not roadedge.is_empty() and not swalk.is_empty():jointchecks+=1
    var neg_high=ray(40.04,-2.);var true_low=ray(.04,-2.);var high_wrong_delta:float=neg_high.position.y-true_low.position.y
    need(high_wrong_delta>.071 and high_wrong_delta<.077,"wrong original full-height object should fail the low-shoulder datum")
    need(twin.get_node("Near").mesh==near.mesh and twin.get_node("Far").mesh==far.mesh,"duplicated nodes must share same native geometry")
    var neg:bool=ray(20.01,-2.).is_empty();need(neg,"translated curb must expose known 20mm missing strip")
    var w1=await walking(-.83,.851,-2.,1.);var w2=await walking(.86,.951,-2.,-1.)
    for w in [w1,w2]:need(w.grounded>=70 and w.net_m>1.45 and w.wall==0,"capsule crossing "+str(w))
    var packed:=PackedScene.new();packed.pack(lo);ResourceSaver.save(packed,"res://runtime/Curb003-resaved.tscn")
    var saved:=FileAccess.get_file_as_string("res://runtime/Curb003-resaved.tscn");need(saved.length()<1800 and not saved.contains("ArrayMesh"),"no serialized caches")
    var proof={"asset":"D-CURB-003","engine":Engine.get_version_info().string,"actual_end_profile_checks":verify,"near":stnear,"far":stfar,"grade_samples":grades,"grade_interfaces_reached":jointchecks,"wrong_shift_empty":neg,"wrong_full_height_delta_m":high_wrong_delta,"duplicate_mesh_resources_shared":true,"capsule":[w1,w2],"saved_scene_bytes":saved.length(),"fails":issues}
    var dout=FileAccess.open("res://evidence/native.json",FileAccess.WRITE);dout.store_string(JSON.stringify(proof,"  ")+"\n");dout.close()
    var gs=FileAccess.open("res://runtime/curb-receiving-meshes.json",FileAccess.WRITE);gs.store_string(JSON.stringify({"candidate":dump(near),"straightA":dump(findmesh(left.get_node("Near"))),"straightB":dump(findmesh(right.get_node("Near"))),"road":dump(findmesh(rr.get_node("Near"))),"sidewalk":dump(findmesh(ww.get_node("Near")))})+"\n");gs.close()
    print(JSON.stringify(proof));quit(0 if issues.is_empty() else 1)
