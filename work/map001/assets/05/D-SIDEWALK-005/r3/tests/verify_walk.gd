extends SceneTree
var fails:Array=[]
func _initialize()->void:call_deferred("run")
func ck(val:bool,s:String)->void:if not val:fails.append(s);push_error(s)
func ray(sp:PhysicsDirectSpaceState3D,x:float,z:float)->Dictionary:return sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.4,z),Vector3(x,-.15,z),1))
func walk(host:Node3D,x:float,start:float,dir:float)->Dictionary:
    var b:=CharacterBody3D.new();b.collision_layer=0;b.collision_mask=1;b.floor_snap_length=.064
    var cs:=CollisionShape3D.new();var sh:=CapsuleShape3D.new();sh.height=1.56;sh.radius=.23;cs.shape=sh;cs.position.y=.78;b.add_child(cs);host.add_child(b);b.position=Vector3(x,.102,start)
    for i in 5:await physics_frame;b.velocity=Vector3(0.,-.95,0.);b.move_and_slide()
    var floors:=0;var walls:=0;var path:=[]
    for i in 88:
        await physics_frame;b.velocity=Vector3(0.,-.45,dir*1.70);b.move_and_slide()
        if b.is_on_floor():floors+=1
        if b.is_on_wall():walls+=1
        if i%8==0:path.append([b.position.x,b.position.y,b.position.z])
    var data={"local_x":x,"from_z":start,"to_z":b.position.z,"grounded":floors,"wall_contacts":walls,"samples":path};b.free();return data
func run()->void:
    var dst=OS.get_cmdline_user_args()[0];var host:=Node3D.new();root.add_child(host)
    var receiver:=load("res://PF_Map001_PlantingBay_NativeJoin.tscn") as PackedScene
    var main=receiver.instantiate();host.add_child(main)
    var sw=load("res://D-SIDEWALK-001.tscn") as PackedScene;var wb=load("res://art/D-SIDEWALK-005.tscn") as PackedScene
    var old=sw.instantiate();old.position=Vector3(10.,0.,4.);host.add_child(old)
    var bad=wb.instantiate();bad.position=Vector3(10.,0.,-.020);host.add_child(bad)
    for i in 5:await physics_frame
    var state:=host.get_world_3d().direct_space_state;var gaps:=0;var good:=0;var maxerr:=0.
    for i in 16:
        var x:float=.244+float(i)*.110
        if ray(state,x+10.,-.010).is_empty():gaps+=1
        for z in [.002,-.002,-1.998,-2.002]:
            var h:=ray(state,x,z)
            if not h.is_empty():good+=1;maxerr=maxf(maxerr,absf(h.position.y-.1))
    ck(gaps==16,"genuine 20mm open-gap negative control")
    ck(good==64 and maxerr<.00007,"both boundaries against unchanged original 4m walk")
    var paths:=[]
    for pair in [[1.39,.195,-1.],[1.39,-2.195,1.],[1.70,.195,-1.],[1.70,-2.195,1.]]:
        var q=await walk(host,pair[0],pair[1],pair[2]);paths.append(q);ck(q.grounded==88 and q.wall_contacts==0 and absf(q.to_z-q.from_z)>2.44,"grounded actual planting sidewalk approach direction")
    var d={"scope":"Two distinct 2m bay crossings along whole preserved pedestrian strip, both directions over both original R4 sidewalks, generic .23x1.56 m game capsule, not map, navmesh, actual game controller or real-world access.","original_seam_samples":good,"maximum_error_m":maxerr,"20_mm_gap_misses":gaps,"walks":paths,"failures":fails,"godot":Engine.get_version_info().string}
    var f:=FileAccess.open(dst+"/actual-capsule-and-original-joins.json",FileAccess.WRITE);f.store_string(JSON.stringify(d));f.close();print("PLANTING_STRIP ",fails," ",gaps," ",good," ",paths.map(func(q):return [q.grounded,q.wall_contacts,q.to_z]));host.free();quit(int(not fails.is_empty()))
