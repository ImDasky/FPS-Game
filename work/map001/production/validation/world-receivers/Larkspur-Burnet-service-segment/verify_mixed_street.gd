extends SceneTree
var good:Array=[];var bad:Array=[]
func _initialize()->void:call_deferred("run")
func ck(x:bool,t:String)->void:
    if x:good.append(t)
    else:bad.append(t);push_error(t)
func fy(sp:PhysicsDirectSpaceState3D,x:float,t:float)->float:
    var a:=sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x,.38,-t),Vector3(x,-.25,-t),1));return -5. if a.is_empty()else float(a.position.y)
func capsule(h:Node3D,start:Vector2,delta:Vector2,n:int)->Dictionary:
    var b:=CharacterBody3D.new();b.collision_layer=0;b.collision_mask=1;b.floor_snap_length=.062
    var cs:=CollisionShape3D.new();var ss:=CapsuleShape3D.new();ss.radius=.23;ss.height=1.56;cs.shape=ss;cs.position.y=.78;b.add_child(cs);h.add_child(b);b.position=Vector3(start.x,.101,start.y)
    for i in 5:await physics_frame;b.velocity=Vector3(0.,-.95,0.);b.move_and_slide()
    var f:=0;var w:=0;var mn:=100.;var mx:=-100.
    for i in n:
        await physics_frame;b.velocity=Vector3(delta.x,-.43,delta.y);b.move_and_slide();f+=int(b.is_on_floor());w+=int(b.is_on_wall());mn=minf(mn,b.position.y);mx=maxf(mx,b.position.y)
    var info={"source":start,"requested_velocity":delta,"to":[b.position.x,b.position.y,b.position.z],"ticks":n,"floor":f,"wall":w,"grade_range":[mn,mx]};b.free();return info
func run()->void:
    var P=load("res://PF_Map001_Larkspur_Burnet_ServiceSegment.tscn");ck(P is PackedScene,"genuine three-bay combined receiving prefab loaded");if not P:quit(1);return
    var h=P.instantiate();root.add_child(h)
    for role in ["NorthOriginal","Center","SouthOriginal"]:ck(h.get_node(role).get_child_count()==5,"complete road and two curb/walk edges for "+role)
    var c=h.get_node("Center/RightCurb");var s=h.get_node("Center/RightWalk");var c0=h.get_node("NorthOriginal/RightCurb");var s0=h.get_node("SouthOriginal/RightWalk")
    for ll in ["Near","Far"]:
        ck(c.get_node(ll+"/RecessedMortarReturns").mesh!=null and s.get_node(ll+"/RemovableAggregate/LidSockets").mesh!=null,ll+" independently produced candidates co-load including physical corrective geometry")
        ck(c.get_node(ll+"/SeamsAndActualMortarSeat").material_override==ResourceLoader.load("res://MAT_URB_Curb_Joint.tres"),ll+" curb keeps its actual shared material")
        ck(s.get_node(ll+"/CastField").material_override==ResourceLoader.load("res://MAT_URB_Sidewalk_ConcreteShared.tres"),ll+" walk keeps its canonical concrete")
    var gap=s.duplicate();gap.position.x+=10.020;h.add_child(gap);var ctl=c.duplicate();ctl.position.x=10.;h.add_child(ctl)
    for i in 4:await physics_frame
    var sp=h.get_world_3d().direct_space_state;var meet=0;var end=0;var road=0;var gap_miss=0;var mxe=0.;var station=[]
    for j in 24:
        var t=.085+j*.165
        for xx in [.1978,.1994,.2006,.2022]:
            var y=fy(sp,xx,t);mxe=maxf(mxe,absf(y-.1));if absf(y-.1)<.0001:meet+=1
        if fy(sp,10.210,t)<-1.:gap_miss+=1
    for tt in [-.004,.004,3.996,4.004]:
        for x in [.082,.15,.1992,.2012,.31,.61,.9,1.13,1.51,1.81,1.95]:
            if absf(fy(sp,x,tt)-.1)<.00010:end+=1
        for x in [-7.8,-5.5,-3.6,-2.2,-.08]:if absf(fy(sp,x,tt))<.005:road+=1
    for t in [1.75993,1.90807,2.712,2.96,3.208]:
        station.append([t,fy(sp,.107,t),fy(sp,1.13,t)])
    ck(meet==96 and gap_miss==24,"96 true curb-to-walk grades; 24 false 20mm seams correctly miss")
    ck(end==44 and road==20,"two new modules retain 44 paired terminal grades and old asphalt retains 20 road contacts")
    var routes=[]
    for a in [[Vector2(1.13,.34),Vector2(0,-1.48),218],[Vector2(1.13,-4.34),Vector2(0,1.48),218],[Vector2(.11,.32),Vector2(0,-1.48),218],[Vector2(.11,-4.32),Vector2(0,1.48),218],[Vector2(1.49,-2.96),Vector2(-1.12,0),74],[Vector2(.112,-2.96),Vector2(1.12,0),74]]:
        var o=await capsule(h,a[0],a[1],a[2]);routes.append(o)
        ck(o.floor==o.ticks and o.wall==0,"actual isolated capsule grounded and clear on "+str(a[0])+" → "+str(a[1]))
    var f=FileAccess.open(OS.get_cmdline_user_args()[0],FileAccess.WRITE);f.store_string(JSON.stringify({"scope":"Combined native geometry, materials and physics compatibility. Friction/nav/live mode, target GPU, map placement, and human play are outside this proof.","engine":Engine.get_version_info().string,"success":good,"failures":bad,"junction_samples":meet,"seam_error_m_max":mxe,"two_terminal_grades":end,"road_grades":road,"wrong_separated_gap":gap_miss,"real_stations":station,"capsule_routes":routes}));f.close();print("COMBINED BAY ",good.size()," fail ",bad," direct seams ",meet);h.free();quit(int(not bad.is_empty()))
