@tool
extends Node3D
## Distant decorative source art only; no actual light, fire, damage, sound or gameplay.
@export var effect_enabled:bool=false:
 set(v):
  effect_enabled=v
  if is_node_ready():_sync()
@export var reduce_motion:bool=false:
 set(v):
  reduce_motion=v
  if is_node_ready():_sync()
@export_range(0.,1.5,.01) var visual_strength:float=1.:
 set(v):
  visual_strength=clampf(v,0.,1.5)
  if is_node_ready():_sync()
@export_range(0.,.75,.01) var opacity_cap:float=.60:
 set(v):
  opacity_cap=clampf(v,0.,.75)
  if is_node_ready():_sync()
@export_range(4.,12.,.25) var period_s:float=7.:
 set(v):
  period_s=clampf(v,4.,12.)
  if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_cycle_phase:float=-1.:
 set(v):
  fixed_cycle_phase=clampf(v,-1.,1.)
  if is_node_ready():_sync()
@export_range(0.,120.,.1) var lifetime_s:float=0.
var _materials:Array[ShaderMaterial]=[]
func _ready()->void:
 for i in range(2):
  var card:MeshInstance3D=get_node(["LowerVeil","UpperVeil"][i])
  var mat=card.material_override.duplicate() as ShaderMaterial
  card.material_override=mat;mat.set_shader_parameter("role",float(i))
  _materials.append(mat)
 $Deadline.timeout.connect(stop);_sync()
 if effect_enabled:restart_deadline()
func _sync()->void:
 if _materials.size()!=2:return
 for i in range(2):
  var card:MeshInstance3D=get_node(["LowerVeil","UpperVeil"][i])
  card.visible=effect_enabled and not reduce_motion and visual_strength>0. and opacity_cap>0.
  _materials[i].set_shader_parameter("effect_strength",visual_strength)
  _materials[i].set_shader_parameter("opacity_cap",opacity_cap)
  _materials[i].set_shader_parameter("period",period_s)
  _materials[i].set_shader_parameter("manual_phase",fixed_cycle_phase)
func restart_deadline()->void:
 $Deadline.stop()
 if effect_enabled and lifetime_s>0. and not Engine.is_editor_hint():$Deadline.start(clampf(lifetime_s,.025,120.))
func play()->void:
 effect_enabled=true;restart_deadline()
func stop()->void:
 effect_enabled=false;$Deadline.stop()
