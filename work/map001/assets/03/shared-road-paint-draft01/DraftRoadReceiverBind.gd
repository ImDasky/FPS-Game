extends Node3D
## Fixture-only explicit material override. Existing Halewick source receiver unchanged.
@export var paint_material: ShaderMaterial
func _ready() -> void:
	if paint_material == null:
		return
	for node in find_children("*","MeshInstance3D",true,false):
		var target := node as MeshInstance3D
		target.material_override = paint_material
