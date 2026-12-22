extends SceneTree
# An engine-space fixture check, not a CharacterBody traversal or runtime game sign-off.
var scene: Node3D
var failures: Array[String] = []
func _initialize() -> void:
    call_deferred("run_tests")
func check(case: String, passed: bool) -> void:
    if not passed: failures.append(case)
func scan(body_radius: float, x: float, forward: bool, space: PhysicsDirectSpaceState3D) -> Dictionary:
    var capsule := CapsuleShape3D.new()
    capsule.radius = body_radius
    capsule.height = 1.70
    var q := PhysicsShapeQueryParameters3D.new()
    q.shape = capsule
    q.collision_mask = 1
    q.margin = 0.0
    var z0: float = 9.0 if forward else -3.1
    var z1: float = -3.1 if forward else 9.0
    q.transform = Transform3D(Basis.IDENTITY,Vector3(x,0.035+0.85,z0))
    q.motion = Vector3(0,0,z1-z0)
    var safe := space.cast_motion(q)
    var ok := safe.size()==2 and safe[0] == 1.0
    return {"x":x,"radius":body_radius,"forward":forward,"clear":ok,"safe_fraction":float(safe[0]) if safe.size()==2 else -1.0}
func run_tests() -> void:
    scene = (load("res://scenes/relay_slice.tscn") as PackedScene).instantiate()
    root.add_child(scene)
    await physics_frame; await physics_frame
    var space := scene.get_world_3d().direct_space_state
    var records: Array[Dictionary] = []
    var screen: Node3D = scene.get_node("LowScreen")
    for condition in ["stock","centered"]:
        screen.position.x = 1.47 if condition == "stock" else 0.0
        await physics_frame; await physics_frame
        for x in [-0.6,0.0,0.6]:
            for r in [0.18,0.30]:
                for forward in [true,false]:
                    var v := scan(r,x,forward,space)
                    var want: bool = (condition == "stock" and not (x > .5 and r > .2))
                    check("%s x%s r%s %s"%[condition,x,r,forward],v.clear == want)
                    v["condition"] = condition
                    records.append(v)
    for marker in scene.get_node("Markers").get_children():
        var at: Vector3 = marker.global_position
        var ray := PhysicsRayQueryParameters3D.create(at+Vector3.UP*.04,at-Vector3.UP*.04)
        var hit := space.intersect_ray(ray)
        check(marker.name + "_ground",not hit.is_empty() and absf(hit.position.y) <= .0001)
    print(JSON.stringify({"engine":Engine.get_version_info().string,"test":"G03 shape-casts at fixed 35 mm bottom, flat ground at endpoints", "cases":records,"marker_floor_checks":6,"failed":failures}))
    quit(0 if failures.is_empty() else 1)
