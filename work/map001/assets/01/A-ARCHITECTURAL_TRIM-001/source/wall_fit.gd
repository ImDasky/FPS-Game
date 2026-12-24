extends SceneTree
# Direct render-surface + physics witnesses on the exact recovered V7 native wall.
const WALL: PackedScene=preload("res://map001/architecture/A-WALL-002/A-WALL-002.tscn")
const SHOE: PackedScene=preload("res://map001/architecture/A-ARCHITECTURAL_TRIM-001/PF_URB_Shopfront_Pilaster_Base_050_001.tscn")
func _initialize()->void:
	call_deferred("run")
func run()->void:
	var wall:Node3D=WALL.instantiate();root.add_child(wall)
	var fixtures: Array[Node3D]=[]
	for x in [.75,2.25]:
		var shoe:Node3D=SHOE.instantiate();shoe.position=Vector3(x,0,-0.018);root.add_child(shoe);fixtures.append(shoe)
	await process_frame;await physics_frame;await physics_frame
	var probe: Array=[]
	for shoe in fixtures:
		for y in [.035,.100,.160,.295]:
			for dx in [-.14,0.,.14]:probe.append(Vector2(shoe.position.x+dx,y))
	var best:=PackedFloat32Array();var low:=PackedFloat32Array();var matches:=PackedInt32Array()
	for p in probe:best.append(-10.);low.append(10.);matches.append(0)
	var display:Node3D=wall.get_node("Near")
	for obj in display.find_children("*","MeshInstance3D",true,false):
		var faces:PackedVector3Array=obj.mesh.get_faces()
		for i in range(0,faces.size(),3):
			var a:Vector3=obj.global_transform*faces[i];var b:Vector3=obj.global_transform*faces[i+1];var c:Vector3=obj.global_transform*faces[i+2]
			var av:=Vector2(a.x,a.y);var bv:=Vector2(b.x,b.y);var cv:=Vector2(c.x,c.y)
			var x0:=minf(av.x,minf(bv.x,cv.x));var x1:=maxf(av.x,maxf(bv.x,cv.x))
			var y0:=minf(av.y,minf(bv.y,cv.y));var y1:=maxf(av.y,maxf(bv.y,cv.y))
			var ba:=bv-av;var ca:=cv-av;var det:=ba.cross(ca)
			if absf(det)<0.000000002:continue
			for j in range(probe.size()):
				var p:Vector2=probe[j]
				if p.x<x0 or p.x>x1 or p.y<y0 or p.y>y1:continue
				var w1:float=(p-av).cross(ca)/det;var w2:float=ba.cross(p-av)/det
				if w1>=-0.000001 and w2>=-0.000001 and w1+w2<=1.000001:
					var z:float=(1.-w1-w2)*a.z+w1*b.z+w2*c.z
					best[j]=maxf(best[j],z);low[j]=minf(low[j],z);matches[j]+=1
	var all_ok:=true;var pts:=[];var max_gap:=0.
	for j in range(probe.size()):
		var ok:bool=matches[j]>=2 and (best[j]+.018)>=.001 and (best[j]+.018)<=.008 and absf(low[j]+.25)<=.001
		pts.append({"x":probe[j].x,"y":probe[j].y,"actual_front_z":best[j],"actual_back_z":low[j],"crossings":matches[j],"seat_intersection_m":best[j]+.018,"within_1_to_8mm_hidden_seat":ok})
		all_ok=all_ok and ok;max_gap=maxf(max_gap,absf(best[j]))
	var physics:PhysicsDirectSpaceState3D=wall.get_world_3d().direct_space_state
	var walk_clear:bool=physics.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(0,.65,.3),Vector3(4,.65,.3))).is_empty()
	var r={"wall":"Exact A-WALL-002 V7, held art used only as a fit receiver","instances":[.75,2.25],"grid_note":"Centres offset 0.25 m on a 0.5 m pilaster bay; bottom on grade y=0; actual V7 skin requires z=-0.018 m for a sealed rear seat","shoe_rear_z":-.018,"nominal_flat_transform_rejected":true,"probes":pts,"max_surface_departure_m":max_gap,"clear_outboard_horizontal_ray":walk_clear,"pass":all_ok and walk_clear}
	var f=FileAccess.open(OS.get_environment("SHOE_QA_DIR")+"/wall-fit.json",FileAccess.WRITE);f.store_string(JSON.stringify(r,"  ")+"\n")
	print("WALL-FIT ",r.pass," witnesses=",pts.size()," max_surface_departure=",max_gap," clear=",walk_clear)
	wall.queue_free()
	for s in fixtures:s.queue_free()
	quit(0 if r.pass else 1)
