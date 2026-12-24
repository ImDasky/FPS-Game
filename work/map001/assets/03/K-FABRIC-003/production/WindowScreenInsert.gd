@tool
extends MeshInstance3D
## Reusable visual insert only. Resize through pane_size_m, not node scale, to preserve strand pitch.
const BASE := preload("MAT_URB_InsectScreen_PlainWeave_003.tres")
@export var pane_size_m:=Vector2(0.14,0.16):
	set(value):
		pane_size_m=Vector2(maxf(0.01,value.x),maxf(0.01,value.y))
		if is_node_ready(): _size_insert()
var own_quad: QuadMesh
var own_finish: ShaderMaterial
func _ready() -> void: _size_insert()
func _size_insert() -> void:
	if own_quad==null: own_quad=QuadMesh.new()
	if own_finish==null: own_finish=BASE.duplicate(false) as ShaderMaterial
	own_quad.size=pane_size_m
	own_finish.set_shader_parameter("metres_per_uv",pane_size_m)
	own_quad.material=own_finish;mesh=own_quad
