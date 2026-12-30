extends Node3D
const CONCRETE=preload("res://marshfold/Marshfold_Concrete_Local.tres")
func _ready()->void:
 for t in ["Near","Far"]:
  for m:MeshInstance3D in get_node(t).find_children("*","MeshInstance3D",true,false):
   m.set_surface_override_material(0,CONCRETE)
   m.visibility_range_begin=15. if t=="Far" else 0.
   m.visibility_range_end=15. if t=="Near" else 0.
   m.custom_aabb=AABB(Vector3(-0.0002,-0.0002,-.566),Vector3(.567,.222,.567))
   m.gi_mode=GeometryInstance3D.GI_MODE_STATIC
   if t=="Far":
    var c=CollisionShape3D.new()
    c.name="ArtMeshCollision"
    c.shape=m.mesh.create_trimesh_shape()
    $StaticGameCollision.add_child(c)
    c.transform=global_transform.affine_inverse()*m.global_transform
