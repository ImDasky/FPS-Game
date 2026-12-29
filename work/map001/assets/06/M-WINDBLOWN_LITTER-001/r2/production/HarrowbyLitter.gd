@tool
extends Node3D
## One-shot artist animation of original decorative folded paper and dry leaves, nonphysical.
const Data=preload("HarrowbyData.gd")
const ArtShader=preload("harrowby_litter.gdshader")
const PAPER_ALBEDO=preload("paper_albedo.png")
const PAPER_ROUGH=preload("paper_roughness.png")
const LEAF_ALBEDO=preload("leaf_albedo.png")
const LEAF_ROUGH=preload("leaf_roughness.png")
static var shared_shapes:Array[ArrayMesh]=[]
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
@export_range(.10,8.,.10) var artist_duration_s:float=3.6:
 set(v):
  artist_duration_s=clampf(v,.10,8.)
  if is_node_ready():_sync()
@export_range(-1.,1.,.005) var fixed_review_pose:float=-1.:
 set(v):
  fixed_review_pose=clampf(v,-1.,1.)
  if is_node_ready():_sync()
var _elapsed:float=0.
var _nodes:Array[MeshInstance3D]=[]
func vec(a):return Vector3(a[0],a[1],a[2])
func build_shared():
 if not shared_shapes.is_empty():return
 for s in Data.SHAPES:
  var V=PackedVector3Array();var N=PackedVector3Array();var C=PackedColorArray();var UV=PackedVector2Array()
  for i in range(s.vertices.size()):
   V.append(vec(s.vertices[i]));N.append(vec(s.normals[i]))
   C.append(Color(s.colors[i][0],s.colors[i][1],s.colors[i][2],1.))
   UV.append(Vector2(s.uv[i][0],s.uv[i][1]))
  var arr=[];arr.resize(Mesh.ARRAY_MAX);arr[Mesh.ARRAY_VERTEX]=V;arr[Mesh.ARRAY_NORMAL]=N;arr[Mesh.ARRAY_COLOR]=C;arr[Mesh.ARRAY_TEX_UV]=UV
  var m=ArrayMesh.new();m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arr);shared_shapes.append(m)
func _ready():
 build_shared()
 for k in range(Data.PROFILE.pieces.size()):
  var a=Data.PROFILE.pieces[k];var n=MeshInstance3D.new();n.name="VisualPiece%02d"%k;n.mesh=shared_shapes[a.shape]
  n.cast_shadow=0;n.gi_mode=0;n.visibility_range_end=19.
  var mat=ShaderMaterial.new();mat.shader=ArtShader;mat.set_shader_parameter("instance_tint",vec(a.tint));mat.set_shader_parameter("albedo_map",PAPER_ALBEDO if a.shape==0 else LEAF_ALBEDO);mat.set_shader_parameter("roughness_map",PAPER_ROUGH if a.shape==0 else LEAF_ROUGH);n.material_override=mat
  $VisualPieces.add_child(n);_nodes.append(n)
 _sync()
func age(k,t):
 var a=Data.PROFILE.pieces[k]
 return clampf((t-float(a.delay))/float(a.life),0.,1.)
func position_at(k,t):
 var a=Data.PROFILE.pieces[k];var u=age(k,t);var e=smoothstep(0.,1.,u)
 return vec(a.start).lerp(vec(a.end),e)+Vector3(.05*sin(TAU*u+float(k)*.67)*sin(PI*u),float(a.rise)*sin(PI*u),.044*sin(TAU*u+.6*float(k))*sin(PI*u))
func opacity_at(k,t):
 var u=age(k,t)
 return strength*.92*smoothstep(.015,.13,u)*(1.-smoothstep(.78,1.,u))
func _write():
 if _nodes.is_empty():return
 var t=fixed_review_pose if fixed_review_pose>=0. else clampf(_elapsed/artist_duration_s,0.,1.)
 for k in range(_nodes.size()):
  var a=Data.PROFILE.pieces[k];var u=age(k,t);var n=_nodes[k]
  var ro=vec(a.spin)+vec(a.turn)*TAU*u
  n.transform=Transform3D(Basis.from_euler(ro).scaled(Vector3.ONE*float(a.size)),position_at(k,t))
  n.material_override.set_shader_parameter("piece_opacity",opacity_at(k,t))
func _sync():
 $VisualPieces.visible=effect_enabled and not reduce_motion and strength>0.
 _write()
 set_process($VisualPieces.visible and fixed_review_pose<0. and not Engine.is_editor_hint())
func _process(delta:float):
 _elapsed+=maxf(0.,delta)
 if _elapsed>=artist_duration_s:stop();return
 _write()
func play():
 _elapsed=0.;effect_enabled=true;_sync()
func stop():
 effect_enabled=false;_sync()
