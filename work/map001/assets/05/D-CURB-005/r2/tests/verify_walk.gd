extends SceneTree
var fails:Array=[]
func _initialize():call_deferred("run")
func expect(b:bool,m:String):if not b:fails.append(m);push_error(m)
func mouse(space:PhysicsDirectSpaceState3D,x:float,z:float)->Dictionary:
    return space.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.35,z),Vector3(x,-.21,z),1))
func walk(host:Node3D,xx:float,z:float,dir:float)->Dictionary:
    var b:=CharacterBody3D.new();b.floor_snap_length=.095;b.safe_margin=.0015;b.floor_max_angle=.85;b.collision_layer=2;b.collision_mask=1;host.add_child(b);var cs:=CollisionShape3D.new();var cap:=CapsuleShape3D.new();cap.radius=.23;cap.height=1.56;cs.position.y=.78;cs.shape=cap;b.add_child(cs);b.position=Vector3(xx,.008,z)
    for i in 5:await physics_frame;b.velocity=Vector3(0,-.85,0);b.move_and_slide()
    var grounded:=0;var walls:=0;var worst:float=1.;var path:Array=[]
    for i in 78:
        await physics_frame;b.velocity=Vector3(dir*1.61,-.4,0);b.move_and_slide()
        if b.is_on_floor():grounded+=1;worst=minf(worst,b.get_floor_normal().y)
        if b.is_on_wall():walls+=1
        if i%13==0:path.append([b.position.x,b.position.y,b.position.z])
    var ret:={"x_start":xx,"z":z,"x_end":b.position.x,"grounded":grounded,"wall_contacts":walls,"min_floor_normal_y":worst,"path":path};b.free();return ret
func run()->void:
    var d:=OS.get_cmdline_user_args()[0];var root3:=Node3D.new();root.add_child(root3)
    var road:=load("res://D-ROAD-001.tscn") as PackedScene
    var crossing:=load("res://art/D-CURB-005.tscn") as PackedScene
    var sidewalk:=load("res://D-SIDEWALK-001.tscn") as PackedScene
    var curb:=load("res://D-CURB-001.tscn") as PackedScene
    var rd=road.instantiate();rd.position=Vector3(-8.,0.,0.);root3.add_child(rd)
    var full=crossing.instantiate();root3.add_child(full)
    var neighbor=sidewalk.instantiate();neighbor.position.x=1.8;root3.add_child(neighbor)
    for endz in [-4.,4.]:
        var side=sidewalk.instantiate();side.position.z=endz;root3.add_child(side)
        var kerb=curb.instantiate();kerb.position.z=endz;root3.add_child(kerb)
    var wrong_road=road.instantiate();wrong_road.position=Vector3(-8.,0.,20.);root3.add_child(wrong_road)
    var wrong_crossing=crossing.instantiate();wrong_crossing.position=Vector3(.02,0.,20.);root3.add_child(wrong_crossing)
    for i in 4:await physics_frame
    var space:=root3.get_world_3d().direct_space_state;var actual:=0;var rear_error:=0.;var neg:=0;var traces:=[]
    for i in 20:
        var t:=.08+i*.194
        for x in [1.998,2.002]:
            var hit:=mouse(space,x,-t)
            if not hit.is_empty():actual+=1;rear_error=maxf(rear_error,absf(hit.position.y-.1))
        if mouse(space,.010,20.-t).is_empty():neg+=1
    expect(actual==40 and rear_error<.0001,"fixed rear seam across exact archived sidewalk")
    expect(neg==20,"20 planted 20mm gap rays genuinely missed")
    for x in [.31,.74,1.13,1.74]:
        for z in [-.002,.002,-3.998,-4.002]:
            var hit:=mouse(space,x,z);expect(not hit.is_empty() and absf(hit.position.y-.1)<.0001,"original / lowered terminal contact")
    for z:float in [-1.23,-1.59,-2.28,-2.71]:
        var startx:float=-.255 if traces.size()%2==0 else 1.79
        var xx=await walk(root3,startx,z,1. if startx<0 else -1.);traces.append(xx)
        expect(xx.grounded==78 and xx.wall_contacts==0 and absf(xx.x_end-startx)>1.86,"detached prescribed street-to-graded-apron traversal "+str(z))
    var data={"scope":"Original recovered R4 roadway and original R4 sidewalk on rear and terminals. 0.23m×1.56m generic Godot capsule in isolated game fixture, not actual player controller, navigation or construction/real accessibility assessment.","rear_good":actual,"rear_max_abs_error_m":rear_error,"terminal_checks":16,"gap_rejects":neg,"walks":traces,"fails":fails,"godot":Engine.get_version_info().string}
    var f:=FileAccess.open(d+"/actual-capsule-and-original-joins.json",FileAccess.WRITE);f.store_string(JSON.stringify(data));f.close();print("CROSSING WALK ",fails," ",actual," ",rear_error," ",neg);root3.free();quit(int(not fails.is_empty()))
