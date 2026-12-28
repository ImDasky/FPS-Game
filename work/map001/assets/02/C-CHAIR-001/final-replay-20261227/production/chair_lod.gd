extends Node3D
# Explicit common receiving range; no simulation/network behavior.
func meshes(n: Node) -> Array[MeshInstance3D]:
 var found: Array[MeshInstance3D]=[]
 if n is MeshInstance3D: found.append(n)
 for c in n.get_children(): found.append_array(meshes(c))
 return found
func _ready():
 var bound=AABB(Vector3(-.219309,0,-.247001),Vector3(.438618,.853001,.478292))
 for m in meshes($Near):
  m.custom_aabb=bound
  m.visibility_range_end=12.0
  m.visibility_range_end_margin=0.0
 for m in meshes($Far):
  m.custom_aabb=bound
  m.visibility_range_begin=12.0
  m.visibility_range_begin_margin=0.0
