extends Node3D
## Rigid receiver-local paint. One shallow material instance per placement; common shader/textures remain shared.
@export var paint_material: ShaderMaterial
var bound_material: ShaderMaterial
var binding_valid := false
var _original_materials: Dictionary = {}
var _configured := false

func _ready() -> void:
	if paint_material == null:
		return
	for node in find_children("*","MeshInstance3D",true,false):
		var target:=node as MeshInstance3D
		_original_materials[target]=target.material_override
	bound_material=paint_material.duplicate(false) as ShaderMaterial
	_configured=bound_material!=null
	set_notify_transform(true)
	_sync_receiver()

func _notification(what:int) -> void:
	if what==NOTIFICATION_TRANSFORM_CHANGED and _configured and is_node_ready():
		_sync_receiver()

func _sync_receiver() -> void:
	if not _configured:
		return
	var t:=global_transform
	# Only positively oriented, rigid placements preserve the authored meter domain.
	binding_valid=t.basis.determinant()>0.0 and t.basis.is_equal_approx(t.basis.orthonormalized())
	if not binding_valid:
		for target in _original_materials:
			if is_instance_valid(target):
				target.material_override=_original_materials[target]
		return
	var inv:=t.basis.inverse()
	bound_material.set_shader_parameter("receiver_origin_world_m",t.origin)
	bound_material.set_shader_parameter("receiver_world_to_local_row_x",Vector3(inv.x.x,inv.y.x,inv.z.x))
	bound_material.set_shader_parameter("receiver_world_to_local_row_z",Vector3(inv.x.z,inv.y.z,inv.z.z))
	for target in _original_materials:
		if is_instance_valid(target):
			target.material_override=bound_material
