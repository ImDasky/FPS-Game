"""Bramwell: fictional distant paired-sash decorative light flicker.
All temporal shapes are authored abstract color art, not physical fire or lighting simulation."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
reg={'asset':'M-FIRE-002','name':'Bramwell paired distant window flicker','revision':'R1','scope':'Non-interactive animated diffuse light artwork in a distant pair of existing panes; decorative fiction only. No actual fire, ignition, heat, illumination, combustion hardware, damage, real-world simulation, gameplay, collision or audio. Distinct from close volumetric Fensholm: two genuine distance-optimized planar cards with independent asynchronous gradients, actual receiving sash geometry, no volume raymarch.','receiver':'Exact previously preserved Woldmere diagnostic skyline of real original Ridgemere Far wall and Merrin cap assets. Not historical missing J-DISTANT_BUILDING-001 or actual playable Map001 skyline. Existing module NearAnnex_F_1_1, west lower/upper pane; original donor geometry unchanged.','actual_original_pane_centers_m':[[-2.6,4.34575,-41.8531],[-2.6,5.0365,-41.8901]],'pivot_xyz_m':[-2.6,4.691125,-42.08],'cards':[{'name':'LowerVeil','center_local_m':[0,-.345375,0],'size_m':[.482,.552],'role':0.0},{'name':'UpperVeil','center_local_m':[0,.345375,0],'size_m':[.482,.512],'role':1.0}],'period_s':7.0,'opacity_cap':.60,'strength':1.0,'fade_m':[16,24,58,74],'dark_art_linear_rgb':[.070,.098,.105],'warm_art_linear_rgb':[.285,.244,.182]}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
s='''shader_type spatial;
// Nonphysical distant decorative art. No emitted light, heat, combustion, particles or damage.
render_mode unshaded, shadows_disabled, fog_disabled, cull_disabled, depth_draw_never, blend_mix;
uniform vec3 shade_cool=vec3(.070,.098,.105);
uniform vec3 shade_neutral=vec3(.285,.244,.182);
uniform float effect_strength=1.0;
uniform float opacity_cap=.60;
uniform float role=0.;
uniform float period=7.;
uniform float manual_phase=-1.;
uniform vec4 fade_m=vec4(16.,24.,58.,74.);
varying vec3 world_position;
void vertex(){world_position=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float w=6.28318530718*t;
 float y=1.-UV.y;float x=UV.x;
 float role_phase=role*2.43;
 float axis=.49+.089*sin(w+role_phase)+.043*sin(3.*w+role_phase)+.078*sin(2.7*y+.56*sin(w)+role_phase);
 float width=.43+.029*cos(2.*w+role_phase)+.028*sin(4.2*y+role Phase);
 float feather=1.-smoothstep(.25,1.,abs(x-axis)/width);
 float base=smoothstep(.01,.16,y);
 float top=1.-smoothstep(.67+.037*sin(2.*w+role_phase),.96,y);
 float border=smoothstep(.024,.11,x)*(1.-smoothstep(.89,.976,x))*smoothstep(.018,.10,y)*(1.-smoothstep(.90,.982,y));
 float softform=feather*base*top*border;
 float pulse=.68+.15*sin(2.*w+.41+role_phase)+.10*sin(5.*w+role_phase)+.065*cos(7.*w-.33+role_phase);
 float core=clamp((1.-smoothstep(.08,.73,abs(x-axis)/width))*(1.-smoothstep(.28,.83,y)),0.,1.);
 float subtle=1.-.35*role;
 vec3 tone=mix(shade_cool,shade_neutral,core*(1.-.58*role));
 float distance_m=distance(INV_VIEW_MATRIX[3].xyz,world_position);
 float range_factor=smoothstep(fade_m.x,fade_m.y,distance_m)*(1.-smoothstep(fade_m.z,fade_m.w,distance_m));
 ALPHA=min(opacity_cap,max(0.,effect_strength*softform*pulse*subtle))*range_factor;
 if(ALPHA<.00001)discard;
 ALBEDO=tone;
}
'''.replace('role Phase','role_phase')
(r/'production/bramwell_window_veil.gdshader').write_text(s)
g='''@tool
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
'''
(r/'production/Bramwell.gd').write_text(g)
t='''[gd_scene load_steps=6 format=3]
[ext_resource type="Script" path="Bramwell.gd" id="1"]
[ext_resource type="Shader" path="bramwell_window_veil.gdshader" id="2"]
[sub_resource type="QuadMesh" id="lower"]
size=Vector2(0.482,0.552)
[sub_resource type="QuadMesh" id="upper"]
size=Vector2(0.482,0.512)
[sub_resource type="ShaderMaterial" id="art"]
resource_local_to_scene=true
shader=ExtResource("2")
shader_parameter/shade_cool=Vector3(0.070,0.098,0.105)
shader_parameter/shade_neutral=Vector3(0.285,0.244,0.182)
[node name="BramwellPairedWindowFlicker002" type="Node3D"]
script=ExtResource("1")
[node name="LowerVeil" type="MeshInstance3D" parent="."]
mesh=SubResource("lower")
position=Vector3(0,-0.345375,0)
material_override=SubResource("art")
visible=false
cast_shadow=0
gi_mode=0
visibility_range_begin=15.0
visibility_range_end=75.0
[node name="UpperVeil" type="MeshInstance3D" parent="."]
mesh=SubResource("upper")
position=Vector3(0,0.345375,0)
material_override=SubResource("art")
visible=false
cast_shadow=0
gi_mode=0
visibility_range_begin=15.0
visibility_range_end=75.0
[node name="Deadline" type="Timer" parent="."]
one_shot=true
'''
(r/'production/PF_URB_BramwellPairedWindowFlicker_002.tscn').write_text(t)
