@tool
extends Node3D
## Decorative, visual only. No global state, damage, light, sound or gameplay events.
@export_range(.30,.68,.01) var scatter_fraction:float=.44:
	set(v):
		scatter_fraction=clampf(v,.30,.68)
		if is_node_ready():_sync()
@export var effect_enabled:bool=false:
	set(v):
		effect_enabled=v
		if is_node_ready():_sync()
@export var reduce_motion:bool=false:
	set(v):
		reduce_motion=v
		if is_node_ready():_sync()
@export_range(0.0,1.2,0.01) var visual_density:float=.90:
	set(v):
		visual_density=clampf(v,0.,1.2)
		if is_node_ready():_sync()
@export_range(0,.40,.01) var opacity_cap:float=.30:
	set(v):
		opacity_cap=clampf(v,0.,.40)
		if is_node_ready():_sync()
@export_enum("5.0 s","6.0 s","7.5 s","8.0 s","10.0 s","12.0 s") var cycle:int=2:
	set(v):
		cycle=clampi(v,0,5)
		if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_cycle_phase:float=-1.:
	set(v):
		fixed_cycle_phase=clampf(v,-1,1)
		if is_node_ready():_sync()
@export var fade_distances_m:Vector2=Vector2(18,34):
	set(v):
		var near_m=clampf(v.x,2,65);fade_distances_m=Vector2(near_m,clampf(v.y,near_m+1,75))
		if is_node_ready():_sync()
@export_range(0.0,120.0,0.1) var lifetime_s:float=0.0
var _mat:ShaderMaterial
func _ready()->void:
	var mesh:MeshInstance3D=$DensityEnvelope
	_mat=mesh.material_override.duplicate() as ShaderMaterial;mesh.material_override=_mat
	$Deadline.timeout.connect(stop);_sync()
	if effect_enabled:restart_deadline()
func _sync()->void:
	if not _mat:return
	var mesh:MeshInstance3D=$DensityEnvelope
	mesh.visible=effect_enabled and not reduce_motion and visual_density>0 and opacity_cap>0
	mesh.visibility_range_end=fade_distances_m.y+1.
	_mat.set_shader_parameter("scatter_fraction",scatter_fraction)
	_mat.set_shader_parameter("extinction",visual_density)
	_mat.set_shader_parameter("opacity_cap",opacity_cap)
	_mat.set_shader_parameter("manual_phase",fixed_cycle_phase)
	_mat.set_shader_parameter("fade_distances",fade_distances_m)
	_mat.set_shader_parameter("period_s",[5.,6.,7.5,8.,10.,12.][cycle])
func restart_deadline()->void:
	$Deadline.stop()
	if effect_enabled and lifetime_s>0.0 and not Engine.is_editor_hint():$Deadline.start(clampf(lifetime_s,.025,120.))
func play()->void:
	effect_enabled=true;restart_deadline()
func stop()->void:
	effect_enabled=false;$Deadline.stop()
