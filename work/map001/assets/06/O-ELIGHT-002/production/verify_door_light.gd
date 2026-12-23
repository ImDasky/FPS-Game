extends SceneTree
var fail:Array[String]=[]
func need(x:bool,s:String):
 if not x:fail.append(s)
func _initialize():call_deferred("run")
func ray(a:Vector3,b:Vector3)->Dictionary:return root.world_3d.direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,16))
func supports(l:SpotLight3D,point:Vector3)->bool:
 var v=point-l.global_position;return v.length()<=l.spot_range and (-l.global_basis.z.normalized()).dot(v.normalized())>=cos(deg_to_rad(l.spot_angle))
func run():
 var n=load("res://DoorFixture.tscn").instantiate();root.add_child(n);await physics_frame;await physics_frame
 var d=n.get_node("DoorLight");var l=d.get_node("Lamp") as SpotLight3D;var target=Vector3(.20,.08,.90)
 need((-l.global_basis.z.normalized()).dot((target-l.global_position).normalized())>.99999,"actual native aim")
 need(l.light_color==Color(1,.95,.88,1) and absf(l.light_energy-1.25)<.0001 and l.shadow_enabled and is_equal_approx(l.spot_range,4.5) and is_equal_approx(l.spot_angle,40.),"exact light properties")
 need(supports(l,target) and supports(l,Vector3(.8,.10,.6)),"positive native analytic cone/range support")
 need(not supports(l,Vector3(-1.5,.08,3.8)) and not supports(l,Vector3(2.4,.08,.25)),"wrong native range and angle")
 need(ray(Vector3(0,1.1,1),Vector3(0,1.1,-.55)).is_empty(),"actual unblocked doorway")
 need(not ray(Vector3(.82,1.1,1),Vector3(.82,1.1,-.55)).is_empty() and not ray(Vector3(0,2.45,1),Vector3(0,2.45,-.55)).is_empty(),"actual jamb and header rays")
 var host=ray(Vector3(.82,2.45,1),Vector3(.82,2.45,-.55));var plate=n.get_node("Plate");need(not host.is_empty() and absf(host.position.z)<.00001,"actual mount datum")
 var back=plate.global_position.z-plate.mesh.size.z/2;need(absf(back-host.position.z)<.00001,"actual plate overlap/contact")
 plate.position.z+=.020;need(absf(plate.global_position.z-plate.mesh.size.z/2-host.position.z-.020)<.00001,"planted detached plate gap");plate.position.z-=.020
 need(ray(l.global_position,target).is_empty(),"clear source-to-witness path")
 var block=StaticBody3D.new();block.collision_layer=16;var cs=CollisionShape3D.new();var sh=BoxShape3D.new();sh.size=Vector3(.16,.30,.16);cs.shape=sh;block.add_child(cs);root.add_child(block);block.position=(l.global_position+target)*.5;await physics_frame;await physics_frame;need(not ray(l.global_position,target).is_empty(),"actual blocker ray");block.queue_free();await physics_frame;await physics_frame;need(ray(l.global_position,target).is_empty(),"actual blocker removed")
 l.look_at(l.global_position+Vector3(0,0,-1));need(not supports(l,target),"actual inverse/wrong aim");d.aim_default()
 var another=load("res://O-ELIGHT-002.tscn").instantiate();root.add_child(another);another.position.x=5.;await process_frame
 need(not d.toggle_owned(false,false) and l.visible,"wrong owner leaves light visible");need(d.toggle_owned(true,false) and not l.visible and another.get_node("Lamp").visible,"one owning light off, other unchanged");d.toggle_owned(true,true)
 need(d.find_children("*","CollisionObject3D",true,false).is_empty(),"visual light actor no gameplay collider")
 print(JSON.stringify({"pass":fail.is_empty(),"fails":fail,"scope":"detached actual native cone/range/aim/mount and diagnostic receiver ray tests; not rendered luminosity/shadow or actual map/game/device/installation"}));quit(0 if fail.is_empty() else 1)
