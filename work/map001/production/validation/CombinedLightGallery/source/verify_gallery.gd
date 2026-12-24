extends SceneTree
# Shared host readback only. Geometry of the separate cells is intentionally
# diagnostic; light data, bounds and frustum checks are actual native Godot.
var failures: Array[String] = []
var records={}
func check(k:String,ok:bool,detail=null)->void:
	if detail!=null:records[k]=detail
	if not ok:failures.append(k)
func _initialize()->void:
	call_deferred("_run")
func _run()->void:
	var scene:PackedScene=load("res://lighting_gallery.tscn")
	if scene==null:
		printerr("FAIL gallery load")
		quit(1)
		return
	var gallery:Node3D=scene.instantiate()
	root.add_child(gallery)
	var cells=["PendantCell","StairCell","TileCell","StorefrontCell"]
	var expected=[["O-ILIGHT-001",2,11,1404,[1.14,1.14]],["O-ILIGHT-002",1,7,4494,[1.32]],["O-ILIGHT-003",1,10,2668,[1.80]],["O-ELIGHT-003",1,8,5012,[1.85]]]
	var lights=[]
	var pts=[]
	var source_owner=[]
	var total_parts:int=0
	var total_tri:int=0
	var env:WorldEnvironment=gallery.get_node("FixedSharedAmbient")
	var e=env.environment
	var min_foreign_range_margin:float=INF
	for i in range(cells.size()):
		var cell:Node3D=gallery.get_node(cells[i])
		var p:Node3D=cell.get_node("Fixture")
		var cp:Marker3D=cell.get_node("ReceivingPoint")
		var natives=p.find_children("*","SpotLight3D",true,false)
		var meshes=p.find_children("*","MeshInstance3D",true,false)
		var tri:int=0
		var fbox:AABB
		var first=true
		for m in meshes:
			var box=m.global_transform*m.mesh.get_aabb()
			if first:
				fbox=box
				first=false
			else:
				fbox=fbox.merge(box)
			for s in m.mesh.get_surface_count():
				var arr=m.mesh.surface_get_arrays(s)
				var ix:PackedInt32Array=arr[Mesh.ARRAY_INDEX]
				var vx:PackedVector3Array=arr[Mesh.ARRAY_VERTEX]
				tri+=int((ix.size() if ix.size()>0 else vx.size())/3.)
				check(cells[i]+"_"+str(m.name)+"_material_resolved",m.get_active_material(s)!=null)
		total_parts+=meshes.size()
		total_tri+=tri
		check(cells[i]+"_exact_native_counts",natives.size()==expected[i][1] and meshes.size()==expected[i][2] and tri==expected[i][3] and p.get_meta("asset_id")==expected[i][0],{"id":p.get_meta("asset_id"),"lights":natives.size(),"meshes":meshes.size(),"triangles":tri})
		check(cells[i]+"_no_runtime_environment_collision_or_root_script",p.find_children("*","CollisionObject3D",true,false).is_empty() and p.find_children("*","WorldEnvironment",true,false).is_empty() and p.get_script()==null)
		var receiver:MeshInstance3D=cell.get_node("Counter" if i==0 else "Floor")
		var rb: AABB=receiver.global_transform*receiver.mesh.get_aabb()
		var contains = abs(cp.global_position.y-rb.end.y)<.0001 and cp.global_position.x>=rb.position.x and cp.global_position.x<=rb.end.x and cp.global_position.z>=rb.position.z and cp.global_position.z<=rb.end.z
		check(cells[i]+"_receiving_point_actually_contacts_mesh",contains,{"point":[cp.global_position.x,cp.global_position.y,cp.global_position.z],"receiver_height":rb.end.y})
		if i==0 or i==2:
			var ceiling:MeshInstance3D=cell.get_node("CeilingSeat")
			var cb=ceiling.global_transform*ceiling.mesh.get_aabb()
			check(cells[i]+"_geometry_ceiling_datum",abs(cb.position.y-fbox.end.y)<.0001,{"ceiling":cb.position.y,"fixture_top":fbox.end.y})
		else:
			var wall:MeshInstance3D=cell.get_node("ReceivingWall")
			var wb=wall.global_transform*wall.mesh.get_aabb()
			check(cells[i]+"_geometry_wall_datum",abs(wb.end.z-fbox.position.z)<.0001,{"wall":wb.end.z,"fixture_rear":fbox.position.z})
		pts.append(cp.global_position)
		var eye:Camera3D=cell.get_node("Eye155")
		eye.make_current()
		await process_frame
		check(cells[i]+"_eye_height_and_real_receiver_visible",abs(eye.global_position.y-1.55)<.0001 and eye.is_position_in_frustum(cp.global_position))
		for j in range(natives.size()):
			var l:SpotLight3D=natives[j]
			lights.append(l)
			source_owner.append(i)
			var vv=cp.global_position-l.global_position
			var angle=rad_to_deg((-l.global_basis.z).angle_to(vv))
			check(cells[i]+"_"+str(l.name)+"_positive_local_receiver_and_light_independent",angle<l.spot_angle and vv.length()<l.spot_range and abs(l.light_energy-expected[i][4][j])<.001 and l.shadow_enabled and l.distance_fade_enabled and eye.is_position_in_frustum(l.global_position),{"receiver_angle_deg":angle,"distance_m":vv.length(),"energy":l.light_energy,"range":l.spot_range,"cone_half_angle_deg":l.spot_angle,"source_from_local_fp_camera_visible":eye.is_position_in_frustum(l.global_position)})
	check("totals",total_parts==36 and total_tri==13578 and lights.size()==5,{"mesh_parts":total_parts,"triangles":total_tri,"lights":lights.size(),"native_fixture_instances":4,"collision_objects":gallery.find_children("*","CollisionObject3D",true,false).size()})
	for i in range(lights.size()):
		for j in range(pts.size()):
			if source_owner[i]==j:continue
			var margin=lights[i].global_position.distance_to(pts[j])-lights[i].spot_range
			min_foreign_range_margin=minf(min_foreign_range_margin,margin)
			check("other_cells_out_of_range_%s_%s"%[i,j],margin>0.)
	check("isolated_cells_have_no_foreign_range_memberships",min_foreign_range_margin>0,{"minimum_margin_m":min_foreign_range_margin})
	# Toggle visibility/energy independently, then restore. Environment & every
	# untouched light remain unchanged; do not modify a shared shader/material.
	var originals=[]
	for l in lights:originals.append({"vis":l.visible,"energy":l.light_energy})
	for i in range(lights.size()):
		lights[i].visible=false
		lights[i].light_energy=.15
		var no_cross=env.environment==e and gallery.find_children("*","WorldEnvironment",true,false).size()==1
		for j in range(lights.size()):
			if i==j:continue
			no_cross=no_cross and lights[j].visible==originals[j].vis and abs(lights[j].light_energy-originals[j].energy)<.0001
		lights[i].visible=originals[i].vis
		lights[i].light_energy=originals[i].energy
		check("source_%d_onoff_parameter_independence_and_restoration"%i,no_cross)
	var duplicate:Node3D=load("res://library/O-ILIGHT-001/O-ILIGHT-001.tscn").instantiate()
	duplicate.get_node("NearEmitter").light_energy=.033
	check("independent_second_native_pendant_instance",abs(lights[0].light_energy-originals[0].energy)<.0001)
	duplicate.free()
	var data={"suite":"Map001 four native light fixtures in one detached Godot host","engine":Engine.get_version_info()["string"],"display":DisplayServer.get_name(),"pass":failures.is_empty(),"failures":failures,"records":records,"scope":"Exact relative native PackedScenes, combined mounted actual geometry, local receiver/contact/eye/data checks, separated-range negatives and independent state/parameter toggles. No game scene, host rendered shadows, performance budget, GPU result, audio or extra baseline deliverable."}
	var out=OS.get_environment("COMBINED_LIGHT_RESULT")
	if out!="":
		var f=FileAccess.open(out,FileAccess.WRITE)
		if f:f.store_string(JSON.stringify(data,"  ")+"\n");f.close()
	print(JSON.stringify(data,"  "))
	gallery.queue_free()
	quit(0 if failures.is_empty() else 1)
