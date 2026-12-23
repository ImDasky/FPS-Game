extends SceneTree
var fails:Array[String]=[]
func need(b:bool,s:String):
 if not b:fails.append(s)
func _initialize():call_deferred("run")
func cone(l:SpotLight3D,p:Vector3)->bool:
 # Analytic authored setting witness, not measured actual rendered light falloff/shadow.
 if not l.is_visible_in_tree() or l.light_energy<=0:return false
 var v=p-l.global_position
 var a=acos(clampf(v.normalized().dot(-l.global_basis.z.normalized()),-1,1))
 return v.length()<=l.spot_range and a<=deg_to_rad(l.spot_angle)
func run():
 var p=load("res://O-ELIGHT-001.tscn")
 var owner=p.instantiate();root.add_child(owner)
 var l=owner.get_node("Lamp") as SpotLight3D
 need(l!=null and owner.get_child_count()==1,"one native visual light only")
 need(l.global_position.is_equal_approx(Vector3(0,5,0)) and (-l.global_basis.z).normalized().is_equal_approx(Vector3.DOWN),"5m fixed down pose")
 need(l.shadow_enabled and is_equal_approx(l.spot_range,11) and is_equal_approx(l.spot_angle,45) and is_equal_approx(l.light_energy,2.1),"explicit native cone and energy")
 need(cone(l,Vector3(0,0,0)) and cone(l,Vector3(3,0,0)),"inside analytic cone")
 need(not cone(l,Vector3(7,0,0)) and not cone(l,Vector3(0,-7,0)),"outside angle and range")
 l.visible=false
 need(not cone(l,Vector3(0,0,0)),"off control")
 l.visible=true;l.rotation.x=0
 need(not cone(l,Vector3(0,0,0)),"aimed-away control")
 l.rotation.x=-PI/2
 var box=StaticBody3D.new();var shape=CollisionShape3D.new();var s=BoxShape3D.new();s.size=Vector3(1,1,1);shape.shape=s;box.add_child(shape);box.position=Vector3(0,2.5,0);box.collision_layer=1;root.add_child(box)
 await physics_frame
 await physics_frame
 var q=PhysicsRayQueryParameters3D.create(l.global_position,Vector3(0,0,0),1)
 var hit=root.world_3d.direct_space_state.intersect_ray(q)
 need(not hit.is_empty(),"actual scene witness blocker intersects direct line, not shadow proof")
 print(JSON.stringify({"pass":fails.is_empty(),"fails":fails,"scope":"actual Godot SpotLight3D resource, pose and analytic cone controls; native physics blocker exists. No rendered illumination, device, exposure or frame budget evidence.","energy_unit":"relative Godot GL; not lumens","mount_m":5,"range_m":11,"angle_deg":45,"blocker_hit":hit.get("position")}))
 owner.queue_free();box.queue_free();await process_frame;quit(0 if fails.is_empty() else 1)
