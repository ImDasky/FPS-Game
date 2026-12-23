extends SceneTree
## Clean Godot verifies local import, geometric placement and the inset optional probe only.

const FIXTURE=preload("res://review.tscn")
var receipt={"checks":{}}
var good:=true
var intent: Node3D

func _initialize() -> void:
    call_deferred("_run")

func check(name: String,ok: bool,data: Variant=null) -> void:
    receipt.checks[name]={"pass":ok,"detail":data}
    if not ok:
        good=false
        print("FAIL ",name,": ",data)

func xyz(v: Vector3) -> Array:
    return [v.x,v.y,v.z]

func measure(level: Node3D) -> Dictionary:
    var box:=AABB()
    var parts:=0
    var faces:=0
    var maps:=true
    var mats:Dictionary={}
    for ob in level.find_children("*","MeshInstance3D",true,false):
        var m: MeshInstance3D=ob
        var b:=m.global_transform*m.get_aabb()
        box=b if parts==0 else box.merge(b)
        parts+=1
        for k in m.mesh.get_surface_count():
            faces+=(m.mesh.surface_get_arrays(k)[Mesh.ARRAY_INDEX] as PackedInt32Array).size()/3
            var a:=m.mesh.surface_get_material(k) as BaseMaterial3D
            if a==null:
                maps=false
                continue
            mats[a.resource_name]=true
            maps=maps and a.albedo_texture!=null and a.normal_enabled and a.normal_texture!=null and a.roughness_texture!=null
    return {"aabb":box,"low":xyz(box.position),"high":xyz(box.end),"size":xyz(box.size),
        "parts":parts,"triangles":faces,"registered_pbr":maps,"material_names":mats.keys()}

func physics_ready() -> void:
    await physics_frame
    await process_frame
    await physics_frame
    await process_frame

func vertical(x: float,z: float,mask: int) -> Dictionary:
    var q:=PhysicsRayQueryParameters3D.create(Vector3(x,.28,z),Vector3(x,-.10,z),mask)
    return intent.get_world_3d().direct_space_state.intersect_ray(q)

func key(code: Key,echo: bool=false) -> void:
    var k:=InputEventKey.new();k.keycode=code;k.physical_keycode=code;k.pressed=true;k.echo=echo
    Input.parse_input_event(k)
    Input.flush_buffered_events()
    await process_frame
    if not echo:
        var up:=k.duplicate() as InputEventKey
        up.pressed=false
        Input.parse_input_event(up)
        Input.flush_buffered_events()
        await process_frame

func _run() -> void:
    var v:=FIXTURE.instantiate()
    root.add_child(v)
    var chunk = v.get_node("F-BRICK-001")
    intent=chunk
    await physics_ready()
    var high:=measure(chunk.detail)
    var low:=measure(chunk.reduced)
    var name_set:=["Bricks085_Fired_Exterior","Original_Exposed_Ceramic","Original_Clinging_Mortar","Original_Press_Bed_R3"]
    check("editable_full_and_reduced_geometry_import",high.parts==2 and low.parts==2,[high.parts,low.parts])
    check("actual_dielectric_pbr_texture_roles_for_all_families",high.registered_pbr and low.registered_pbr and name_set.all(func(x): return x in high.material_names and x in low.material_names),[high.material_names,low.material_names])
    check("base_center_pivot_identity",chunk.transform.is_equal_approx(Transform3D.IDENTITY) and chunk.detail.transform.is_equal_approx(Transform3D.IDENTITY))
    var h: AABB=high.aabb
    var l: AABB=low.aabb
    check("placed_at_seated_first_datum",abs(h.position.y)<.0001 and abs(l.position.y)<.0001,[h.position.y,l.position.y])
    check("one_small_authored_fragment",h.size.x>.118 and h.size.x<.184 and h.size.y>.056 and h.size.y<.076 and h.size.z>.089 and h.size.z<.112,high.size)
    check("native_detail_default",chunk.detail.is_visible_in_tree() and not chunk.reduced.is_visible_in_tree())
    check("retains_shape_at_lower_budget",low.triangles>200 and low.triangles<high.triangles*.43 and l.position.distance_to(h.position)<.014 and l.end.distance_to(h.end)<.014,[high.triangles,low.triangles,l.position.distance_to(h.position),l.end.distance_to(h.end)])
    check("default_is_decorative_no_proxy",chunk.proxy.collision_layer==0 and vertical(0,0,0xFFFFFFFF).is_empty())
    await key(KEY_P)
    await physics_ready()
    var hit:=vertical(-.026,.005,16)
    check("detached_inset_proxy_switch_only_on_reserved_layer",chunk.private_probe and chunk.proxy.collision_layer==16 and not hit.is_empty() and vertical(-.026,.005,1).is_empty())
    check("native_inset_positive_top_matches_safe_volume",not hit.is_empty() and abs(hit.position.y-.033)<.001,hit.position if not hit.is_empty() else null)
    check("outside_private_volume_stays_clear",vertical(.058,.005,16).is_empty() and vertical(-.026,.042,16).is_empty())
    await key(KEY_P,true)
    check("echo_cannot_change_probe_state",chunk.private_probe)
    await key(KEY_L)
    await physics_ready()
    check("actual_local_LOD_switch_does_not_move_proxy",chunk.lod==1 and chunk.reduced.is_visible_in_tree() and not chunk.detail.is_visible_in_tree() and not vertical(-.026,.005,16).is_empty())
    check("wrong_LOD_ignored",not chunk.set_review_mesh_lod(2) and chunk.lod==1)
    await key(KEY_P)
    await physics_ready()
    check("proxy_can_be_removed_no_orphan_contact",not chunk.private_probe and vertical(-.026,.005,0xFFFFFFFF).is_empty())
    var cam: Camera3D=v.get_node("ReviewCamera")
    var a:=cam.position.z
    await key(KEY_TAB)
    check("alternate_review_camera_changes_side",a>0 and cam.position.z<0)
    for d in [high,low]: d.erase("aabb")
    receipt.metrics={"engine":Engine.get_version_info().string,"detail":high,"reduced":low,"original_glb_sha256":FileAccess.get_sha256("res://art/f_brick_001.glb")}
    receipt.pass=good
    receipt.scope="Clean native detached art only; no production placement, graphics, multiplayer, performance or dynamic damage simulation."
    var path:=OS.get_cmdline_user_args()
    if not path.is_empty():
        var file:=FileAccess.open(path[0],FileAccess.WRITE)
        if file==null:
            quit(5)
            return
        file.store_string(JSON.stringify(receipt,"  ")+"\n")
    print("F-BRICK-001 native ", "PASS" if good else "FAIL"," ",receipt.checks.size()," checks")
    v.queue_free()
    await process_frame
    quit(0 if good else 4)
