extends Node3D
## Detached, decorative surface-hosted seep. Same transform as A-WALL-006 R1. No per-frame GDScript work.
@export var effect_enabled=true:
	set(v):
		effect_enabled=v
		if is_node_ready():_sync()
@export_range(4.0,24.0,.1) var cycle_seconds=8.4:
	set(v):
		cycle_seconds=clampf(v,4,24)
		if is_node_ready():_sync()
@export_range(0.,1.,.01) var intensity=1.0:
	set(v):
		intensity=clampf(v,0,1)
		if is_node_ready():_sync()
@export_range(0.,1.,.001) var phase_offset=0.0:
	set(v):
		phase_offset=fposmod(v,1.)
		if is_node_ready():_sync()
@export_range(0.,120.,.1) var lifetime_seconds=0.0
var optical:ShaderMaterial
var frozen=-1.0
func _ready():
	var surface=$SillContact as MeshInstance3D
	optical=surface.material_override.duplicate() as ShaderMaterial
	surface.material_override=optical
	$Lifetime.timeout.connect(_end)
	_sync();_timer()
func freeze_at(normalized_phase:float):
	frozen=clampf(normalized_phase,0,1);_sync()
func play():
	frozen=-1.;effect_enabled=true;_sync();_timer()
func stop():
	effect_enabled=false
	if is_node_ready():$Lifetime.stop()
func _timer():
	if not is_node_ready():return
	$Lifetime.stop()
	if lifetime_seconds>0 and effect_enabled:$Lifetime.start(clampf(lifetime_seconds,.1,120))
func _end():effect_enabled=false
func _sync():
	if optical==null:return
	$SillContact.visible=effect_enabled and intensity>0.
	optical.set_shader_parameter("intensity",intensity)
	optical.set_shader_parameter("cycle_s",cycle_seconds)
	optical.set_shader_parameter("phase_bias",phase_offset)
	optical.set_shader_parameter("hold_phase",frozen)
