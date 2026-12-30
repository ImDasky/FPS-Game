@tool
extends Node3D
## Local fictional decorative morph animation. No actual wind cloth/physics/gameplay.
const Data=preload("BellmarshData.gd")
static var shared_mesh:ArrayMesh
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
@export_range(.10,12.,.1) var visual_duration_s:float=6.4:
 set(v):
  visual_duration_s=clampf(v,.10,12.)
  if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_review_pose:float=-1.:
 set(v):
  fixed_review_pose=clampf(v,-1.,1.)
  if is_node_ready():_sync()
var _elapsed:float=0.
var _mat:ShaderMaterial
func vec(a):return Vector3(a[0],a[1],a[2])
func arrays(d,base):
 var V=PackedVector3Array();var N=PackedVector3Array();var U=PackedVector2Array()
 for i in range(d.vertices.size()):
  V.append(vec(d.vertices[i]));N.append(vec(d.normals[i]))
  if base:U.append(Vector2(d.uv[i][0],d.uv[i][1]))
 var A=[];A.resize(Mesh.ARRAY_MAX);A[Mesh.ARRAY_VERTEX]=V;A[Mesh.ARRAY_NORMAL]=N
 if base:A[Mesh.ARRAY_TEX_UV]=U
 return A
func build():
 if shared_mesh:return
 shared_mesh=ArrayMesh.new()
 shared_mesh.add_blend_shape("ArtLift")
 shared_mesh.add_blend_shape("ArtTwist")
 shared_mesh.blend_shape_mode=Mesh.BLEND_SHAPE_MODE_NORMALIZED
 var b:Array[Array]=[arrays(Data.SHAPES[1],false),arrays(Data.SHAPES[2],false)]
 shared_mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays(Data.SHAPES[0],true),b)
func _ready():
 build();$Cloth.mesh=shared_mesh;$Cloth.position=vec(Data.PROFILE.registered_art_anchor_world_m)
 _mat=$Cloth.material_override.duplicate();$Cloth.material_override=_mat;_sync()
func weights_at(t:float):
 return Vector2(.43*(.5+.5*sin(TAU*(1.60*t+.11))),.37*(.5+.5*sin(TAU*(2.12*t+.40))))
func opacity_at(t:float):return strength*smoothstep(.015,.10,t)*(1.-smoothstep(.88,1.,t))
func _write():
 if not _mat:return
 var t=fixed_review_pose if fixed_review_pose>=0. else clampf(_elapsed/visual_duration_s,0.,1.);var w=weights_at(t)
 $Cloth.set_blend_shape_value(0,w.x);$Cloth.set_blend_shape_value(1,w.y);_mat.set_shader_parameter("piece_opacity",opacity_at(t))
func _sync():
 $Cloth.visible=effect_enabled and not reduce_motion and strength>0.
 _write();set_process($Cloth.visible and fixed_review_pose<0. and not Engine.is_editor_hint())
func _process(delta:float):
 _elapsed+=maxf(0.,delta)
 if _elapsed>=visual_duration_s:stop();return
 _write()
func play():
 _elapsed=0.;effect_enabled=true;_sync()
func stop():
 effect_enabled=false;_sync()
