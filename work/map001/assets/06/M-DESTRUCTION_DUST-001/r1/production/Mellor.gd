@tool
extends Node3D
## One-shot visual art only; no destruction, damage, real-world process, game event, collision, light or audio.
@export var effect_enabled:bool=false:
 set(v):
  if v and not effect_enabled:_elapsed=0.
  effect_enabled=v
  if is_node_ready():_sync()
@export var reduce_motion:bool=false:
 set(v):
  reduce_motion=v
  if is_node_ready():_sync()
@export_range(0.,4.,.01) var visual_strength:float=2.75:
 set(v):
  visual_strength=clampf(v,0.,4.)
  if is_node_ready():_sync()
@export_range(0.,.60,.01) var opacity_cap:float=.45:
 set(v):
  opacity_cap=clampf(v,0.,.60)
  if is_node_ready():_sync()
@export_range(.10,10.,.10) var artist_duration_s:float=4.5:
 set(v):
  artist_duration_s=clampf(v,.1,10.)
  if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_review_pose:float=-1.:
 set(v):
  fixed_review_pose=clampf(v,-1.,1.)
  if is_node_ready():_sync()
var _mat:ShaderMaterial
var _elapsed:float=0.
func _ready()->void:
 var mesh:MeshInstance3D=$DensityEnvelope
 _mat=mesh.material_override.duplicate() as ShaderMaterial;mesh.material_override=_mat
 _sync()
func _sync()->void:
 if not _mat:return
 var mesh:MeshInstance3D=$DensityEnvelope
 mesh.visible=effect_enabled and not reduce_motion and visual_strength>0. and opacity_cap>0.
 _mat.set_shader_parameter("visual_strength",visual_strength)
 _mat.set_shader_parameter("opacity_cap",opacity_cap)
 var pose=fixed_review_pose if fixed_review_pose>=0. else clampf(_elapsed/artist_duration_s,0.,1.)
 _mat.set_shader_parameter("art_pose",pose)
 set_process(effect_enabled and not reduce_motion and fixed_review_pose<0. and not Engine.is_editor_hint())
func _process(delta:float)->void:
 _elapsed+=maxf(0.,delta)
 if _elapsed>=artist_duration_s:stop();return
 _sync()
func play()->void:
 _elapsed=0.;effect_enabled=true;_sync()
func stop()->void:
 effect_enabled=false;_sync()
