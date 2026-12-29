@tool
extends Node3D

## Marshbank court cold pool, Map001 · M-HAZE-002. Pivot is at grade below field centre.
## Reversible, detached decorative medium; no WorldEnvironment, live map, timer loop or collision.
@export var effect_enabled: bool = true:
	set(v):
		effect_enabled=v
		if is_node_ready(): _sync()
@export_range(0.0,0.12,0.001) var extinction_per_m: float = 0.052:
	set(v):
		extinction_per_m=clampf(v,0.0,0.12)
		if is_node_ready(): _sync()
@export_range(0.0,0.32,0.001) var maximum_opacity: float = 0.22:
	set(v):
		maximum_opacity=clampf(v,0.0,0.32)
		if is_node_ready(): _sync()
@export var half_extent_m: Vector3 = Vector3(5.33,0.55,3.45):
	set(v):
		half_extent_m=Vector3(clampf(v.x,0.25,10.0),clampf(v.y,0.1,1.25),clampf(v.z,0.25,10.0))
		if is_node_ready(): _sync()
@export_range(-0.10,1.0,0.01) var base_offset_m: float = -0.03:
	set(v):
		base_offset_m=clampf(v,-0.10,1.0)
		if is_node_ready(): _sync()
@export var distance_fade_m: Vector2 = Vector2(20.0,32.0):
	set(v):
		var start=clampf(v.x,1.0,70.0)
		distance_fade_m=Vector2(start,clampf(v.y,start+1.0,80.0))
		if is_node_ready(): _sync()
@export_range(0.0,120.0,0.1) var lifetime_s: float = 0.0:
	set(v):
		lifetime_s=clampf(v,0.0,120.0)
		if is_node_ready(): restart_lifetime()

var _material: ShaderMaterial

func _ready() -> void:
	var p: MeshInstance3D=$Envelope
	_material=p.material_override.duplicate() as ShaderMaterial
	p.material_override=_material
	_sync()
	$Deadline.timeout.connect(_expire)
	restart_lifetime()

func _sync() -> void:
	if not _material:return
	var p: MeshInstance3D=$Envelope
	p.position=Vector3(0,base_offset_m+half_extent_m.y,0)
	p.scale=half_extent_m
	p.visibility_range_end=distance_fade_m.y+1.0
	p.visible=effect_enabled and extinction_per_m>0.0 and maximum_opacity>0.0
	_material.set_shader_parameter("extinction_per_m",extinction_per_m)
	_material.set_shader_parameter("maximum_opacity",maximum_opacity)
	_material.set_shader_parameter("cull_distances_m",distance_fade_m)

func restart_lifetime() -> void:
	var t: Timer=$Deadline
	t.stop()
	if effect_enabled and lifetime_s>0.0 and not Engine.is_editor_hint():
		t.start(lifetime_s)

func _expire() -> void: effect_enabled=false
