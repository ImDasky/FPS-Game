extends SceneTree
## Bounded native Godot proof for the standalone art fixture. No game input or networking.
const REVIEW = preload("res://review.tscn")
var proof := {"checks":{},"metrics":{}}
var passed := true
var active_wall: Node3D

func _initialize() -> void:
    call_deferred("_run")

func check(name: String, outcome: bool, value: Variant = null) -> void:
    proof.checks[name] = {"pass": outcome,"value": value}
    if not outcome:
        passed = false
        print("FAIL: ",name," ",value)

func state_visibility(wall: Node, index: int, level: int) -> bool:
    var vis: Array[Node] = wall.get_node("Visuals").get_children()
    for i in vis.size():
        for node in vis[i].find_children("*","MeshInstance3D",true,false):
            # Only the selected state and one single level contribute.
            var should := i == index and String(node.name).ends_with("_LOD1") == (level==1)
            if node.is_visible_in_tree() != should:
                return false
    return true

func geometry_stats(visual: Node, reduced: bool) -> Dictionary:
    var merged := AABB()
    var triangles := 0
    var parts := 0
    var mapped := true
    var broken_mat := false
    for item in visual.find_children("*", "MeshInstance3D", true, false):
        var inst := item as MeshInstance3D
        if String(inst.name).ends_with("_LOD1") != reduced:
            continue
        var a: AABB = inst.global_transform * inst.get_aabb()
        merged = a if parts==0 else merged.merge(a)
        parts+=1
        for i in inst.mesh.get_surface_count():
            var buffers := inst.mesh.surface_get_arrays(i)
            triangles += (buffers[Mesh.ARRAY_INDEX] as PackedInt32Array).size() / 3
            var m := inst.mesh.surface_get_material(i) as BaseMaterial3D
            if m == null:
                mapped = false
                continue
            mapped = mapped and m.albedo_texture != null and m.roughness_texture != null and m.normal_enabled and m.normal_texture != null
            if m.resource_name == "Exposed_Fired_Clay":
                broken_mat = true
    return {"parts":parts,"triangles":triangles,"maps":mapped,"cut_material":broken_mat,
            "min":vector_values(merged.position),"max":vector_values(merged.end),"aabb":merged}

func vector_values(v: Vector3) -> Array:
    return [v.x,v.y,v.z]

func probe(x: float,y: float, wanted: bool, name: String) -> void:
    var space := active_wall.get_world_3d().direct_space_state
    var left := Vector3(x,y,-.62)
    var right := Vector3(x,y,.62)
    var hits: Array[bool] = []
    for pair in [[left,right],[right,left]]:
        var q := PhysicsRayQueryParameters3D.create(pair[0],pair[1],1)
        hits.append(not space.intersect_ray(q).is_empty())
    check(name, hits == [wanted,wanted], hits)

func physics_ready() -> void:
    await physics_frame
    await process_frame
    await physics_frame
    await process_frame

func key_event(code: Key,  is_echo: bool = false) -> void:
    var e:=InputEventKey.new()
    e.keycode=code
    e.physical_keycode=code
    e.pressed=true
    e.echo=is_echo
    Input.parse_input_event(e)
    Input.flush_buffered_events()
    await process_frame
    if not is_echo:
        var up:=e.duplicate() as InputEventKey
        up.pressed=false
        Input.parse_input_event(up)
        Input.flush_buffered_events()
        await process_frame

func _run() -> void:
    var real := REVIEW.instantiate()
    root.add_child(real)
    var wall = real.get_node("E-PWALL-001")
    active_wall = wall
    await physics_ready()
    var transforms := true
    for n in wall.get_node("Visuals").get_children():
        transforms=transforms and n.transform.is_equal_approx(Transform3D.IDENTITY)
    check("exact_scene_identity_lower_left",transforms and wall.transform.is_equal_approx(Transform3D.IDENTITY))
    check("intact_only_detail_visible",state_visibility(wall,0,0))
    var names: Array[String] = ["intact","damaged","destroyed"]
    var levels: Dictionary = {}
    for idx in range(3):
        var node: Node = wall.get_node("Visuals").get_child(idx)
        var hi := geometry_stats(node,false)
        var lo := geometry_stats(node,true)
        var a: AABB = hi.aabb
        var b: AABB = lo.aabb
        var inside := a.position.x>=-.0001 and a.position.y>=-.0001 and a.position.z>=-.2501 and a.end.x<=2.0001 and a.end.y<=2.0001 and a.end.z<=.0001
        var delta_max: float = max(a.position.distance_to(b.position),a.end.distance_to(b.end))
        check(names[idx]+"_within_snap_envelope", inside, [hi.min,hi.max])
        check(names[idx]+"_low_lod_under_half_same_bounds", hi.triangles>0 and lo.triangles>0 and lo.triangles<hi.triangles*.5 and delta_max<.022, [hi.triangles,lo.triangles,delta_max])
        check(names[idx]+"_three_independent_pbr_map_roles",hi.maps and lo.maps)
        check(names[idx]+"_correct_cut_material",hi.cut_material==(idx!=0) and lo.cut_material==(idx!=0))
        hi.erase("aabb")
        lo.erase("aabb")
        levels[names[idx]] = {"detail":hi,"reduced":lo}
    proof.metrics.engine=Engine.get_version_info().string
    proof.metrics.lods=levels
    probe(1.82,1.61,true,"intact_shoulder_native_hit_both_faces")
    probe(.22,1.62,true,"intact_left_native_hit_both_faces")
    probe(2.08,1.15,false,"outside_module_native_clear")
    check("optional_review_lod_selects_reduced",wall.set_review_mesh_lod(1) and state_visibility(wall,0,1))
    probe(1.82,1.61,true,"lod_toggle_does_not_change_collision")
    check("wrong_lod_rejected",not wall.set_review_mesh_lod(9) and state_visibility(wall,0,1))
    check("return_to_detail",wall.set_review_mesh_lod(0) and state_visibility(wall,0,0))
    check("damaged_transition_accepted",wall.set_art_state(1,true))
    await physics_ready()
    check("damaged_only_detail_visible",state_visibility(wall,1,0))
    probe(1.82,1.61,false,"damaged_no_hidden_upper_right_collision")
    probe(.40,1.69,true,"damaged_left_retains_proxy")
    probe(1.26,.91,true,"damaged_middle_retains_proxy")
    probe(1.78,.52,true,"damaged_base_retains_proxy")
    var effect: Node3D = wall.get_node("InertPreviewFragments")
    check("effect_starts_four_and_only_private_layer",wall.fragment_count()==4 and effect.get_child_count()==4 and effect.get_children().all(func(n): return n.collision_layer==16 and n.collision_mask==32 and n.continuous_cd))
    var heights: Array = effect.get_children().map(func(n): return n.position.y)
    check("repeat_and_invalid_state_dont_accumulate",not wall.set_art_state(1,true) and not wall.set_art_state(99,true) and wall.fragment_count()==4)
    for tick in range(45):
        await physics_frame
    await process_frame
    var dropped := true
    var final_heights: Array = effect.get_children().map(func(n): return n.position.y)
    for index in final_heights.size():
        dropped = dropped and final_heights[index] < heights[index]-.48 and final_heights[index] > -.11
    check("gravity_preview_only_reaches_private_display_tray",dropped and final_heights.size()==4,final_heights)
    for tick in range(75):
        await physics_frame
    await process_frame
    check("life_expiration_untracks_and_removes_native_bodies",wall.fragment_count()==0 and effect.get_child_count()==0)
    check("destroyed_transition_accepted",wall.set_art_state(2,true))
    await physics_ready()
    check("destroyed_only_detail_visible",state_visibility(wall,2,0))
    check("destroyed_has_one_bounded_preview",wall.fragment_count()==4)
    probe(1.63,.93,false,"destroyed_open_waist_has_no_proxy")
    probe(.19,.55,true,"destroyed_stub_retains_proxy")
    probe(1.75,.12,true,"destroyed_bottom_retains_proxy")
    check("reset_prevents_old_preview_lifecycle",wall.set_art_state(0) and wall.fragment_count()==0 and effect.get_child_count()==0)
    await physics_ready()
    probe(1.82,1.61,true,"reset_restores_intact_proxy")
    var label: Label=real.get_node("ReviewControls/Hint")
    var camera: Camera3D=real.get_node("ReviewCamera")
    var eye:=camera.global_position
    await key_event(KEY_SPACE)
    check("actual_abstract_space_input_updates_art_and_hint",wall.art_state==1 and "damaged" in label.text)
    await key_event(KEY_SPACE,true)
    check("held_key_echo_does_not_cycle_or_accumulate",wall.art_state==1 and wall.fragment_count()==4)
    await key_event(KEY_TAB)
    check("opposite_side_camera_input_stays_at_authored_eye_height",
        eye.z>.0 and camera.global_position.z<.0 and is_equal_approx(camera.global_position.y,1.55))
    await key_event(KEY_L)
    check("actual_review_lod_input_changes_only_visible_level",state_visibility(wall,1,1) and "LOD1" in label.text)
    probe(.40,1.69,true,"review_lod_control_retains_damaged_proxy")
    await key_event(KEY_R)
    check("actual_abstract_reset_key_restores_intact",wall.art_state==0 and wall.fragment_count()==0 and "intact" in label.text)
    proof.scope="Detached Godot headless scene/native GLB and physics queries only. Not visual or production destruction proof."
    proof.pass=passed
    var out := OS.get_cmdline_user_args()
    if not out.is_empty():
        var file := FileAccess.open(out[0],FileAccess.WRITE)
        if file == null:
            print("FAIL: cannot open report output")
            quit(5)
            return
        file.store_string(JSON.stringify(proof,"  ")+"\n")
    print("E-PWALL-001 GDO NATIVE ", "PASS" if passed else "FAIL", " ", proof.checks.size(), " checks")
    real.queue_free()
    await process_frame
    quit(0 if passed else 4)
