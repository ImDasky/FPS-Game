extends Node3D
## Detached proof only, actual original wall meshes retained.
@export var graphic_material: ShaderMaterial
func _ready() -> void:
	if graphic_material == null:return
	for node in find_children("*","MeshInstance3D",true,false):
		var target:=node as MeshInstance3D
		target.material_override=graphic_material
