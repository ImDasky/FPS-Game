@tool
extends Node3D
const Data=preload("MerecrossData.gd")
@export var effect_enabled:bool=false:
 set(v):
  if v and not effect_enabled:_elapsed=0.
  effect_enabled=v
  if is_node_ready():_sync()
@export var reduce_motion:bool=false:
 set(v):
  reduce_motion=v
  if is_node_ready():_sync()
@export_range(0.,1.,.01) var strength:float=1.:
 set(v):
  strength=clampf(v,0.,1.)
  if is_node_ready():_sync()
@export_range(.10,8.,.10) var visual_duration_s:float=4.2:
 set(v):
  visual_duration_s=clampf(v,.10,8.)
  if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_review_pose:float=-1.:
 set(v):
  fixed_review_pose=clampf(v,-1.,1.)
  if is_node_ready():_sync()
var _elapsed=0.
var _mat:ShaderMaterial
func vec(a):return Vector3(a[0],a[1],a[2])
func unpack(a):return Transform3D(Basis(vec(a[0]),vec(a[1]),vec(a[2])),vec(a[3]))
func pose_at(t:float):
 var f=clampf(t,0.,1.)*64.;var i=mini(int(floor(f)),63);var v=f-float(i)
 var A=unpack(Data.PROFILE.poses[i].world);var B=unpack(Data.PROFILE.poses[i+1].world)
 var Q=A.basis.get_rotation_quaternion().slerp(B.basis.get_rotation_quaternion(),v)
 return Transform3D(Basis(Q),A.origin.lerp(B.origin,v))
func opacity_at(t:float):return strength*smoothstep(.015,.13,t)*(1.-smoothstep(.82,1.,t))
func _ready():
 _mat=$Paper.material_override.duplicate();$Paper.material_override=_mat;_sync()
func _write():
 if not _mat:return
 var t=fixed_review_pose if fixed_review_pose>=0. else clampf(_elapsed/visual_duration_s,0.,1.)
 $Paper.transform=pose_at(t);_mat.set_shader_parameter("piece_opacity",opacity_at(t))
func _sync():
 $Paper.visible=effect_enabled and not reduce_motion and strength>0.
 _write();set_process($Paper.visible and fixed_review_pose<0. and not Engine.is_editor_hint())
func _process(delta:float):
 _elapsed+=maxf(0.,delta)
 if _elapsed>=visual_duration_s:stop();return
 _write()
func play():
 _elapsed=0.;effect_enabled=true;_sync()
func stop():
 effect_enabled=false;_sync()
