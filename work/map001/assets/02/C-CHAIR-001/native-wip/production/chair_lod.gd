extends Node3D
# Explicit common receiving range; no simulation/network behavior.
func meshes(n: Node) -> Array[MeshInstance3D]:
 var found: Array[MeshInstance3D]=[]
 if n is MeshInstance3D: found.append(n)
 for c in n.get_children(): found.append_array(meshes(c))
 return found
func _ready():
 for m in meshes($Near):
  m.visibility_range_end=12.0
  m.visibility_range_end_margin=0.0
 for m in meshes($Far):
  m.visibility_range_begin=12.0
  m.visibility_range_begin_margin=0.0
