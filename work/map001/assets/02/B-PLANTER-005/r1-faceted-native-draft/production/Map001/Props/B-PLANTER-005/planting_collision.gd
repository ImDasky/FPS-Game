extends Node3D
## Passive static decorative planter proxy from its actual Far mesh geometry.
## Hollow shell remains an actual collision cavity; no gameplay or growing system.
func _ready():
 var body=StaticBody3D.new();body.name="StaticPlanterShellProxy";body.collision_layer=1;body.collision_mask=0;add_child(body)
 var c=CollisionShape3D.new();c.shape=get_node("Far").mesh.create_trimesh_shape();c.shape.backface_collision=true;body.add_child(c)
