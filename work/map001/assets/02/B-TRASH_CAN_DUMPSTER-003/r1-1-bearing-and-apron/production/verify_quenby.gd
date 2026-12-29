extends SceneTree
var out: Array = []
var failed: Array = []
var space: PhysicsDirectSpaceState3D
func check(id: String, pass_it: bool, note = null) -> void:
	out.append({"id": id, "pass": pass_it, "observed": note})
	if not pass_it: failed.append(id)
func shot(a: Vector3,b: Vector3, mask: int = 1) -> Dictionary:
	return space.intersect_ray(PhysicsRayQueryParameters3D.create(a,b,mask))
func _init():
	call_deferred("run")
func run():
	var name = "res://Map001/Props/B-TRASH_CAN_DUMPSTER-003/PF_QuenbyYardRefuseBin.tscn"
	var packed = load(name)
	if not packed is PackedScene:
		push_error("Native prefab cannot load"); quit(2); return
	var bin = packed.instantiate(); root.add_child(bin)
	check("original_identity",bin.get_meta("asset_id","")=="B-TRASH_CAN_DUMPSTER-003")
	var total := {}
	for tier in ["Near","Far"]:
		var ct := 0
		for role in ["body","lid","tire","zinc"]:
			var m: MeshInstance3D = bin.get_node(tier+"_"+role)
			check(tier+"_"+role+"_actual_mesh",m.mesh is ArrayMesh and m.mesh.get_surface_count()>0)
			var role_tri := 0; var uvok := true; var normalok := true
			for s in range(m.mesh.get_surface_count()):
				var data = m.mesh.surface_get_arrays(s); role_tri += int(data[Mesh.ARRAY_INDEX].size()/3) if data[Mesh.ARRAY_INDEX] != null else int(data[Mesh.ARRAY_VERTEX].size()/3)
				uvok = uvok and data[Mesh.ARRAY_TEX_UV]!=null and data[Mesh.ARRAY_TEX_UV].size()==data[Mesh.ARRAY_VERTEX].size()
				normalok = normalok and data[Mesh.ARRAY_NORMAL]!=null and data[Mesh.ARRAY_NORMAL].size()==data[Mesh.ARRAY_VERTEX].size()
			ct += role_tri; check(tier+"_"+role+"_UVs",uvok,role_tri);check(tier+"_"+role+"_normals",normalok)
			check(tier+"_"+role+"_authored_LOD",m.visibility_range_begin==(0.0 if tier=="Near" else 5.5) and m.visibility_range_end==(5.5 if tier=="Near" else 45.0))
			var mt: StandardMaterial3D = m.material_override;check(tier+"_"+role+"_registered_finish",mt is StandardMaterial3D and mt.normal_enabled and mt.normal_texture!=null and mt.albedo_texture!=null and mt.roughness_texture!=null and mt.albedo_texture.get_width()>=512)
		total[tier]=ct
	check("native_near_matches_source",total.Near==33004,total.Near);check("native_far_matches_source",total.Far==6876,total.Far)
	check("far_is_below_25pct",float(total.Far)/total.Near<0.25,float(total.Far)/total.Near)
	var body: StaticBody3D = bin.get_node("FurnitureCollision")
	check("static_prop_ten_shapes",body.get_child_count()==10,body.get_child_count())
	for shape in body.get_children():
		check("live_"+shape.name,shape is CollisionShape3D and not shape.disabled and shape.shape!=null)
	await physics_frame;await physics_frame;space=root.world_3d.direct_space_state
	for x in [-0.241,0.241]:
		var ray=shot(Vector3(x,-0.06,-0.213),Vector3(x,0.055,-0.213))
		check("wheel_ground_"+str(x),not ray.is_empty() and abs(ray.position.y)<0.004,ray.get("position"))
	for x in [-0.151,0.151]:
		var ray=shot(Vector3(x,-0.06,0.196),Vector3(x,0.055,0.196))
		check("front_skid_ground_"+str(x),not ray.is_empty() and abs(ray.position.y)<0.004,ray.get("position"))
	var inside=shot(Vector3(0,1.2,0),Vector3(0,0.82,0))
	check("lid_takes_vertical_contact",not inside.is_empty() and inside.position.y>0.96 and inside.position.y<0.986,inside.get("position"))
	var gap=shot(Vector3(0,1.02,-0.309),Vector3(0,0.943,-0.309))
	check("grip_true_finger_gap",gap.is_empty(),gap.get("position"))
	var grab=shot(Vector3(0,1.04,-0.331),Vector3(0,0.914,-0.331))
	check("rear_draw_handle_contact",not grab.is_empty() and abs(grab.position.y-0.985)<0.004,grab.get("position"))
	var lip=shot(Vector3(.09,.820,.41),Vector3(.09,.820,.270))
	check("molded_apron_true_front",not lip.is_empty() and lip.position.z>.316 and lip.position.z<.330,lip.get("position"))
	var underlip=shot(Vector3(.09,.792,.41),Vector3(.09,.792,.303))
	check("open_slot_below_front_apron",underlip.is_empty(),underlip.get("position"))
	var g=shot(Vector3(0,-0.050,0.155),Vector3(0,0.021,0.155));check("void_below_floor_between_supports",g.is_empty(),g.get("position"))
	for y in [0.15,0.40,0.64,0.80]:
		for z in [-0.10,0.05,0.17]:
			var a=shot(Vector3(.44,y,z),Vector3(0,y,z));var b=shot(Vector3(-.44,y,z),Vector3(0,y,z))
			check("two_side_hits_"+str(y)+"_"+str(z),not a.is_empty() and not b.is_empty() and a.position.x>0.18 and b.position.x<-.18 and abs(a.position.x+b.position.x)<0.003,[a.get("position"),b.get("position")])
	# Registered bad control: the usual single enclosing box wrongly fills the real finger space and underside.
	var wrong=StaticBody3D.new();wrong.collision_layer=2;wrong.collision_mask=2;root.add_child(wrong)
	var shape=CollisionShape3D.new();var bb=BoxShape3D.new();bb.size=Vector3(.58,.986,.662);shape.shape=bb;shape.position=Vector3(0,.493,-.016);wrong.add_child(shape)
	await physics_frame;await physics_frame
	var wronghit=shot(Vector3(0,1.02,-.309),Vector3(0,.943,-.309),2);var belowwrong=shot(Vector3(0,-.050,.155),Vector3(0,.021,.155),2)
	check("reject_envelope_box_at_grip",not wronghit.is_empty() and gap.is_empty());check("reject_envelope_box_at_underbody",not belowwrong.is_empty() and g.is_empty())
	var file=FileAccess.open("user://quenby-native.json",FileAccess.WRITE);file.store_string(JSON.stringify({"engine":Engine.get_version_info().string,"asset_id":"B-TRASH_CAN_DUMPSTER-003","scope":"isolated cold native receiver; no GPU, assembled map, networking, frame-time or visual acceptance claim","passed":out.size()-failed.size(),"checks":out.size(),"failed":failed,"rows":out},"  ")); file.close()
	print("QUENBY_NATIVE_RESULT ",out.size()-failed.size(),"/",out.size()," failed=", failed, " receipt=",ProjectSettings.globalize_path("user://quenby-native.json"))
	quit(0 if failed.is_empty() else 1)
