extends SceneTree
const C=preload("res://source/D-SIDEWALK-003.tscn")
const WALK=preload("res://D-SIDEWALK-001.tscn")
const CURB=preload("res://D-CURB-001.tscn")
const ROAD=preload("res://D-ROAD-001.tscn")
var fails:Array[String]=[]
func ck(x:bool,msg:String)->void:if not x:fails.append(msg)
func _initialize()->void:call_deferred("run")
func v3(v:Vector3)->Array:return [v.x,v.y,v.z]
func add(p:PackedScene,pos:Vector3)->Node3D:
    var n:Node3D=p.instantiate();n.position=pos;root.add_child(n);return n
func mes(n:Node)->MeshInstance3D:
    if n is MeshInstance3D:return n
    for c in n.get_children():
        var found:=mes(c)
        if found!=null:return found
    return null
func ray(x:float,z:float)->Dictionary:return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.30,z),Vector3(x,-.30,z),1))
func stat(m:ArrayMesh)->Array:
    var out=[]
    for role in m.get_surface_count():
        var a:=m.surface_get_arrays(role);var p:PackedVector3Array=a[Mesh.ARRAY_VERTEX];var n:PackedVector3Array=a[Mesh.ARRAY_NORMAL];var uv:PackedVector2Array=a[Mesh.ARRAY_TEX_UV];var tan:PackedFloat32Array=a[Mesh.ARRAY_TANGENT];var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX]
        var ng=0;var un=0;var bad=0
        for i in range(0,ix.size(),3):
            var q:=(p[ix[i+1]]-p[ix[i]]).cross(p[ix[i+2]]-p[ix[i]]);var t:=(uv[ix[i+1]]-uv[ix[i]]).cross(uv[ix[i+2]]-uv[ix[i]])
            if q.length_squared()<1e-20:ng+=1
            elif q.normalized().dot(n[ix[i]])>-.95:bad+=1
            if absf(t)<1e-10:un+=1
        var ok:bool=ng==0 and bad==0 and un==0 and tan.size()==p.size()*4;ck(ok,"actual native geometric/UV/native tangent validity role "+str([role,ng,bad,un,tan.size(),p.size()]))
        out.append({"role":role,"triangles":ix.size()/3,"verts":p.size(),"normal_errors":bad,"geometry_degenerate":ng,"uv_degenerate":un,"tangent_count":tan.size()/4,"material":m.surface_get_material(role).resource_path})
    return out
func dump(o:MeshInstance3D)->Array:
    var out=[]
    for i in o.mesh.get_surface_count():
        var a:=o.mesh.surface_get_arrays(i);var d={"p":[],"n":[],"u":[],"ix":Array(a[Mesh.ARRAY_INDEX])}
        for q:Vector3 in a[Mesh.ARRAY_VERTEX]:d.p.append(v3(o.to_global(q)))
        for q:Vector3 in a[Mesh.ARRAY_NORMAL]:d.n.append(v3(o.global_transform.basis*q))
        for q:Vector2 in a[Mesh.ARRAY_TEX_UV]:d.u.append([q.x,q.y])
        out.append(d)
    return out
func physical_top(m:Mesh,x:float,z:float)->float:
    var best:float=-1.
    for i in m.get_surface_count():
        var a:=m.surface_get_arrays(i);var ix:PackedInt32Array=a[Mesh.ARRAY_INDEX];var vv:PackedVector3Array=a[Mesh.ARRAY_VERTEX]
        for j in range(0,ix.size(),3):
            var v0:=vv[ix[j]];var v1:=vv[ix[j+1]];var v2:=vv[ix[j+2]]
            var u0:float=v1.x-v0.x;var u1:float=v1.z-v0.z;var w0:float=v2.x-v0.x;var w1:float=v2.z-v0.z;var den:float=u0*w1-u1*w0
            if absf(den)<1e-14:continue
            var q0:float=x-v0.x;var q1:float=z-v0.z;var aa:float=(q0*w1-q1*w0)/den;var bb:float=(u0*q1-u1*q0)/den
            if aa>=-.000002 and bb>=-.000002 and aa+bb<=1.000002:best=maxf(best,v0.y+aa*(v1.y-v0.y)+bb*(v2.y-v0.y))
    return best
func walk(x:float,z:float,dir:float)->Dictionary:
    var b:=CharacterBody3D.new();b.collision_layer=0;b.collision_mask=1;b.floor_snap_length=.13
    var c:=CollisionShape3D.new();var sh:=CapsuleShape3D.new();sh.radius=.30;sh.height=1.7;c.shape=sh;b.add_child(c);root.add_child(b)
    b.position=Vector3(x,.951,z);await physics_frame
    var grounded=0;var wall=0;var start=b.position
    for k in 76:
        await physics_frame;b.velocity=Vector3(0.,-.65,dir*1.6);b.move_and_slide()
        if b.is_on_floor():grounded+=1
        if b.is_on_wall():wall+=1
    var d:Dictionary={"x":x,"start":v3(start),"end":v3(b.position),"grounded":grounded,"steps":76,"wall":wall,"net_m":b.position.distance_to(start)};b.queue_free();return d
func run()->void:
    var obj=add(C,Vector3.ZERO);var before=add(WALK,Vector3(0,0,4));var after=add(WALK,Vector3(0,0,-4));var road=add(ROAD,Vector3(-8,0,0));var curb=add(CURB,Vector3.ZERO)
    for z in [4.,-4.]:add(ROAD,Vector3(-8,0,z));add(CURB,Vector3(0,0,z))
    var wrong=add(C,Vector3(20.02,0,0));add(WALK,Vector3(20,0,4));add(CURB,Vector3(20,0,0))
    await physics_frame;await physics_frame
    var n:ArrayMesh=obj.get_node("Near").mesh;var f:ArrayMesh=obj.get_node("Far").mesh
    ck(n==wrong.get_node("Near").mesh and f==wrong.get_node("Far").mesh,"resource reuse")
    var nr:=stat(n);var fr:=stat(f)
    var grade=0
    for z in [3.99,.01,-.001,-.01,-.61,-1.02,-1.92,-2.42,-3.23,-3.99,-4.01,-7.99]:
        for x:float in [.203,.40,.8,1.01,1.12,1.81,1.825,1.92,1.997]:
            var v:=ray(x,z);ck(not v.is_empty() and absf(v.position.y-.10)<.0004,"actual combined .100 grade "+str([x,z]));if not v.is_empty():grade+=1
    var gaptests=[]
    for p:Vector2 in [Vector2(.6,-1.02),Vector2(1.22,-.62),Vector2(1.01,-1.1),Vector2(1.825,-2.1),Vector2(1.91,-2.),Vector2(.45,-.001),Vector2(1.91,-3.999)]:
        var h=physical_top(n,p.x,p.y);var k=physical_top(f,p.x,p.y)
        ck(absf(h-.092)<.00035 and absf(k-.092)<.00035,"real seated gap height "+str([p,h,k]));gaptests.append({"xz":[p.x,p.y],"near":h,"far":k})
    for p:Vector2 in [Vector2(.5,-.41),Vector2(1.49,-1.2),Vector2(1.91,-.5),Vector2(.203,-2.53),Vector2(1.997,-1.6)]:
        var h=physical_top(n,p.x,p.y);var k=physical_top(f,p.x,p.y)
        ck(absf(h-.1)<.001 and absf(k-.1)<.001,"physical slab tops "+str([p,h,k]))
    var outside:=physical_top(n,.199,-2.);ck(outside<0,"visual bound does not spill into curb")
    var neg:bool=ray(20.21,-2.).is_empty();ck(neg,"translated sample must open actual 20 mm gap")
    var moves=[]
    moves.append(await walk(.64,.91,-1.))
    moves.append(await walk(1.93,.91,-1.))
    moves.append(await walk(.64,-3.1,-1.))
    moves.append(await walk(1.93,-3.1,-1.))
    for d in moves:ck(d.net_m>1.85 and d.grounded>=75 and d.wall==0,"actual continuous capsule across source module joints")
    var ps:=PackedScene.new();ps.pack(obj);ResourceSaver.save(ps,"res://runtime/native-reopen.tscn")
    var code:=FileAccess.get_file_as_string("res://runtime/native-reopen.tscn");ck(code.length()<2000 and not code.contains("ArrayMesh"),"no serialization of cache")
    var receipt={"asset":"D-SIDEWALK-003","engine":Engine.get_version_info().string,"near":nr,"far":fr,"native_grade_samples":grade,"physical_bed_samples":gaptests,"wrong20mm_gap_empty":neg,"walk_runs":moves,"native_scene_repack_bytes":code.length(),"fails":fails}
    var report:=FileAccess.open("res://evidence/native.json",FileAccess.WRITE);report.store_string(JSON.stringify(receipt,"  ")+"\n");report.close()
    var df:=FileAccess.open("res://runtime/actual-receiver-mesh.json",FileAccess.WRITE);df.store_string(JSON.stringify({"candidate":dump(mes(obj.get_node("Near"))),"candidate_far":dump(mes(obj.get_node("Far"))),"before":dump(mes(before.get_node("Near"))),"after":dump(mes(after.get_node("Near"))),"road":dump(mes(road.get_node("Near"))),"curb":dump(mes(curb.get_node("Near")))})+"\n");df.close()
    print(JSON.stringify(receipt));quit(0 if fails.is_empty() else 1)
