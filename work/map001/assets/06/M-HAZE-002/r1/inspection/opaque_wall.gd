extends SceneTree
var tests=0
var failures:Array=[]
func check(a:bool,n:String):tests+=1;if not a:failures.append(n)
func _initialize():call_deferred("run")
func run():
	var p:=Node3D.new();root.add_child(p)
	var reg=JSON.parse_string(FileAccess.get_file_as_string("res://registry.json"))
	var receiver_count=0
	var original=load("res://original/SM_URB_ThroughRibbonWall_006.obj")
	var boundary_shape=original.create_trimesh_shape();boundary_shape.backface_collision=true
	for e in reg.rows:
		if e.key!="frontage":continue
		var body:=StaticBody3D.new();p.add_child(body);body.position=Vector3(e.x,e.y,e.z);body.rotation_degrees.y=e.yaw
		var cs:=CollisionShape3D.new();cs.shape=boundary_shape;body.add_child(cs);receiver_count+=1
	check(receiver_count==9,"nine exact original frontage registrations")
	var packaged=load("res://package/production/PF_URB_MarshbankCourtInversion_002.tscn").instantiate();p.add_child(packaged);packaged.position=Vector3(.45,0,-7.65)
	var optics=load("res://package/MarshOptics.gd")
	await physics_frame;await physics_frame
	var field=packaged.get_node("Envelope").global_transform;var near_min=99.;var near_max=0.;var wrong_min=1.;var wrong_max=0.;var actual_max=0.;var n=0
	for z in [-7.7,-7.45,-7.0,-6.65,-6.3]:
		for h in [.26,.34,.44,.54,.64]:
			var eye:=Vector3(6.72,h,z);var d:Vector3=(Vector3(-4.5,.26,z-.35)-eye).normalized()
			var query:=PhysicsRayQueryParameters3D.create(eye,eye+20.*d);query.hit_back_faces=true
			var hit=p.get_world_3d().direct_space_state.intersect_ray(query)
			check(not hit.is_empty(),"actual original opaque wall found "+str(eye));if hit.is_empty():continue
			var dist:float=eye.distance_to(hit.position)
			near_min=minf(near_min,dist);near_max=maxf(near_max,dist)
			var a:float=optics.optical(eye,d,dist,field,.052,.22,Vector2(20,32))
			var leak:float=optics.optical(eye,d,20.,field,.052,.22,Vector2(20,32))
			actual_max=maxf(actual_max,a);wrong_min=minf(wrong_min,leak);wrong_max=maxf(wrong_max,leak)
			check(dist<1. and dist>.6,"blocking wall physically precedes effect")
			check(a==0.,"real registered occluder entirely blocks mist");check(leak>.11,"invalid unbounded rendering visibly leaks");n+=1
	var f:=FileAccess.open(OS.get_environment("OPAQUE_OUT"),FileAccess.WRITE);f.store_string(JSON.stringify({"asset":"M-HAZE-002 R1","checks":tests,"failures":failures,"registered_original_low_wall_rays":n,"real_wall_first_hit_m":[near_min,near_max],"max_correct_visible_opacity":actual_max,"wrong_no_depth_opacity_range":[wrong_min,wrong_max],"scope":"Godot direct-space rays in exact nine original wall registrations; analytical native optical contract on those actual depths, not a GPU render."},"  ")+"\n");print(tests," ",failures);quit(0 if failures.is_empty() else 1)
