@tool
extends MeshInstance3D
## One local fog-like optical effect; no viewport, Environment, physics, networking, animation or global setters.
@export var field_radii=Vector3(8.,3.1,10.0):
 set(v):
  if not v.is_finite():return
  field_radii=v.clamp(Vector3(1.,.75,1.),Vector3(15.,5.,16.))
  _apply_now()
@export_range(0.,.02,.0005) var extinction_per_m=.0105:
 set(v):
  if is_finite(v):extinction_per_m=clampf(v,0.,.02);_apply_now()
@export_range(0.,.24,.001) var peak_alpha=.19:
 set(v):
  if is_finite(v):peak_alpha=clampf(v,0.,.24);_apply_now()
@export var effect_enabled=true:
 set(v):effect_enabled=v;_apply_now()
# Persistent authored local air volume. Optional finite lifetime is opt-in, not particle respawn.
@export_range(0.,120.,.1) var lifetime_seconds=0.:
 set(v):
  if is_finite(v):lifetime_seconds=clampf(v,0.,120.);_elapsed=0.;_apply_now()
var _elapsed=0.
func _ready():_elapsed=0.;_apply_now()
func _apply_now():
 if not is_inside_tree():return
 scale=field_radii
 visible=effect_enabled and extinction_per_m>0. and peak_alpha>0.
 if material_override is ShaderMaterial:
  material_override.set_shader_parameter("extinction_per_m",extinction_per_m)
  material_override.set_shader_parameter("max_alpha",peak_alpha)
  material_override.set_shader_parameter("enabled_density",1. if visible else 0.)
 set_process(not Engine.is_editor_hint() and visible and lifetime_seconds>0.)
func _process(delta):
 _elapsed+=delta
 if _elapsed>=lifetime_seconds:effect_enabled=false
func restart_lifetime():
 _elapsed=0.;effect_enabled=true
