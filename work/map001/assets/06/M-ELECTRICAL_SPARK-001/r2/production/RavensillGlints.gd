@tool
extends Node3D
const Data=preload("RavensillData.gd")
@export var glint_mesh:Mesh
@export var accent_mesh:Mesh
@export var material_template:ShaderMaterial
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
@export_range(.1,4.,.05) var visual_duration_s:float=1.2:
 set(v):
  visual_duration_s=clampf(v,.10,4.)
  if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_review_pose:float=-1.:
 set(v):
  fixed_review_pose=clampf(v,-1.,1.)
  if is_node_ready():_sync()
var _elapsed=0.
var _nodes:Array[MeshInstance3D]=[]
func vec(a):return Vector3(a[0],a[1],a[2])
func _ready():
 if glint_mesh and accent_mesh and material_template:
  for i in range(Data.PROFILE.pieces.size()):
   var n=MeshInstance3D.new();n.name="OrnamentalGlint%02d"%i;n.mesh=glint_mesh if Data.PROFILE.pieces[i].shape_role==0 else accent_mesh;n.material_override=material_template.duplicate()
   n.cast_shadow=0;n.gi_mode=0;n.visibility_range_end=14.
   $Glints.add_child(n);_nodes.append(n)
 _sync()
func age(k,t):
 var p=Data.PROFILE.pieces[k];return clampf((t-float(p.delay))/float(p.life),0.,1.)
func position_at(k,t):
 var a=Data.PROFILE.pieces[k];var u=age(k,t)
 return vec(a.a).lerp(vec(a.b),smoothstep(0.,1.,u))
func opacity_at(k,t):
 var a=Data.PROFILE.pieces[k];var u=age(k,t)
 return strength*float(a.opacity)*smoothstep(.015,.09,u)*(1.-smoothstep(.68,1.,u))
func _write():
 var t=fixed_review_pose if fixed_review_pose>=0. else clampf(_elapsed/visual_duration_s,0.,1.)
 for k in range(_nodes.size()):
  var a=Data.PROFILE.pieces[k];var u=age(k,t);var ro=vec(a.ro)+vec(a.turn)*u
  var w=float(a.width)*(1.-.27*u);var l=float(a.length)*(.68+.32*sin(PI*u))
  var n=_nodes[k];n.transform=Transform3D(Basis.from_euler(ro)*Basis.from_scale(Vector3(w,l,w)),position_at(k,t))
  n.material_override.set_shader_parameter("art_rgb",vec(a.color));n.material_override.set_shader_parameter("art_alpha",opacity_at(k,t))
func _sync():
 $Glints.visible=effect_enabled and not reduce_motion and strength>0.
 _write()
 set_process($Glints.visible and fixed_review_pose<0. and not Engine.is_editor_hint())
func _process(delta:float):
 _elapsed+=maxf(0.,delta)
 if _elapsed>=visual_duration_s:stop();return
 _write()
func play():
 _elapsed=0.;effect_enabled=true;_sync()
func stop():
 effect_enabled=false;_sync()
