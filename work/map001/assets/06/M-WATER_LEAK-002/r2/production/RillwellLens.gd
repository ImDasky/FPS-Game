extends "../../r1/production/Rillwell.gd"
## Keeps both materials' phase, fade and finite life together. Nothing global, no script _process.
var bubble:ShaderMaterial
func _ready():
	var a=$PinLens as MeshInstance3D
	bubble=a.material_override.duplicate() as ShaderMaterial
	a.material_override=bubble
	super._ready()
func _sync():
	super._sync()
	if bubble==null:return
	$PinLens.visible=effect_enabled and intensity>0.
	bubble.set_shader_parameter("intensity",intensity)
	bubble.set_shader_parameter("cycle_s",cycle_seconds)
	bubble.set_shader_parameter("phase_bias",phase_offset)
	bubble.set_shader_parameter("hold_phase",frozen)
