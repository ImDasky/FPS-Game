extends Node3D
# Receiver and both control backgrounds are detached inspection aids, not gameplay.
var state_material:ShaderMaterial
var saved_gain:float
func _ready():
 state_material = $PhysicalInfill.material_override.duplicate() as ShaderMaterial
 saved_gain = state_material.get_shader_parameter("infill_gain")
 $PhysicalInfill.material_override = state_material
func show_gain(value:float):
 state_material.set_shader_parameter("infill_gain",clampf(value,0.0,3.0))
func show_alternate(value:bool):
 $BackingA.visible=not value
 $BackingB.visible=value
func _unhandled_key_input(event):
 if not event is InputEventKey or not event.pressed or event.echo:return
 match event.keycode:
  KEY_1:show_gain(0.0)
  KEY_2:show_gain(saved_gain)
  KEY_3:show_gain(2.2)
  KEY_B:show_alternate(not $BackingB.visible)
  KEY_P:$PhysicalInfill.visible = not $PhysicalInfill.visible
