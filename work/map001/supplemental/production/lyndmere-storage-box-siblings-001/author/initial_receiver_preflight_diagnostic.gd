extends SceneTree
func _initialize():call_deferred("run")
func run():
    var scene=load("res://Map001/Props/C-TABLE-006/PF_LintonShopBreakroomTable.tscn")as PackedScene
    if scene==null:print("table missing");quit(3);return
    var table=scene.instantiate();root.add_child(table);var shape=table.get_node("StaticCollision");shape.collision_layer=2
    await process_frame;await physics_frame;await physics_frame
    var node=table.get_node("Near_laminate");var mesh=node.mesh as ArrayMesh;var b=mesh.generate_triangle_mesh();var h=b.intersect_segment(Vector3(0,.9,0),Vector3(0,.6,0));var p=table.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(0,.9,0),Vector3(0,.6,0),2))
    print("TABLETOP mesh AABB ",mesh.get_aabb()," visual ",h," physics ",p," native collision shape count ",shape.get_child_count());quit()
