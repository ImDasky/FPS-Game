"""Mellor: original purely cosmetic hand-shaped transient game art.
No destructive action, triggering system, causal mechanism, real-world particle/material physics, hazardous process or weapon."""
from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1]
# Named overlapping art lobes. All dimensions and phases are visual envelope design only.
F=[
 {'id':'connected-low-body','start':[.015,.10,.015],'end':[.055,.175,.045],'r0':[.105,.064,.092],'r1':[.275,.135,.205],'seed':.32,'weight':1.08},
 {'id':'left-feather','start':[-.075,.16,-.012],'end':[-.27,.245,-.045],'r0':[.078,.061,.067],'r1':[.207,.139,.158],'seed':.78,'weight':.86},
 {'id':'right-feather','start':[.105,.161,.012],'end':[.30,.278,.052],'r0':[.08,.062,.066],'r1':[.208,.151,.156],'seed':.18,'weight':.83},
 {'id':'upper-fold','start':[-.008,.19,-.018],'end':[-.065,.447,.018],'r0':[.08,.068,.074],'r1':[.176,.181,.15],'seed':.53,'weight':.91},
 {'id':'upper-right-fold','start':[.072,.184,.022],'end':[.194,.39,.141],'r0':[.072,.067,.069],'r1':[.155,.164,.142],'seed':.93,'weight':.72},
 {'id':'foreground-feather','start':[.017,.105,.07],'end':[.055,.145,.224],'r0':[.084,.059,.065],'r1':[.195,.109,.17],'seed':.12,'weight':.83},
 {'id':'rear-soft-fold','start':[-.036,.178,-.052],'end':[-.105,.30,-.192],'r0':[.078,.064,.068],'r1':[.189,.144,.162],'seed':.67,'weight':.70},
 {'id':'left-upper-wisp','start':[-.08,.19,.014],'end':[-.226,.393,.094],'r0':[.065,.066,.059],'r1':[.139,.153,.123],'seed':.41,'weight':.62},
 {'id':'right-low-return','start':[.08,.098,-.026],'end':[.22,.139,-.13],'r0':[.07,.052,.061],'r1':[.182,.106,.139],'seed':.86,'weight':.61}
]
reg={'asset':'M-DESTRUCTION_DUST-001','name':'Mellor transient decorative sidewalk cloud','revision':'R1','scope':'One-shot purely cosmetic transient layered dust-like cloud, hand-shaped artist pose interpolation only; no cause or destructive mechanism, no weapon or real-world explosion/fire/aerosol/mass/transport modeling, no physical particles, no light, collision, damage, audio or gameplay. No actual destruction compatibility claim.','receiver':'Unmodified true existing PF_WicklowStreetRoom_008 / ActualPavement original source. Exact retained Elmwick source camera baselines reused, actual original native geometry readback and original PBR donor. No full city or completed playable map claim.','pivot_xyz_m':[.65,0.,.98],'proxy_center_local_m':[.04,.42,.02],'proxy_size_m':[1.24,.82,1.0],'artist_duration_s':4.5,'fields':F,'visual_strength':2.75,'opacity_cap':.45,'fade_m':[9.,19.],'low_art_linear_rgb':[.36,.305,.244],'pale_art_linear_rgb':[.435,.393,.334]}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
fmt=lambda a:','.join(f'{v:.6f}'for v in a)
arr=lambda key:','.join('vec3('+fmt(f[key])+')'for f in F)
scalar=lambda key:','.join(f"{f[key]:.6f}"for f in F)
s=f'''shader_type spatial;
// Purely decorative fictional artist-authored shapes. No destructive trigger or physical process.
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 low_tone=vec3(.36,.305,.244);
uniform vec3 pale_tone=vec3(.435,.393,.334);
uniform float visual_strength=2.75;
uniform float opacity_cap=.45;
uniform float art_pose=0.;
uniform vec2 fade_m=vec2(9.,19.);
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 CENTER=vec3(.04,.42,.02);
const vec3 P0[9]=vec3[9]({arr('start')});
const vec3 P1[9]=vec3[9]({arr('end')});
const vec3 R0[9]=vec3[9]({arr('r0')});
const vec3 R1[9]=vec3[9]({arr('r1')});
const float S[9]=float[9]({scalar('seed')});
const float W[9]=float[9]({scalar('weight')});
void vertex(){{world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}}
float I(float u,float k,float a){{float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}}
float lobe(vec3 o,vec3 d,float opaque_end,int i,float t){{
 float s=S[i];float e=smoothstep(0.,.77,t);
 float wave=6.28318530718*(.76*t+s);
 vec3 p=mix(P0[i],P1[i],e)+vec3(.017*sin(wave),.016*cos(wave+.4),.019*sin(wave+.8))*sin(3.14159265359*t);
 vec3 rad=mix(R0[i],R1[i],e);
 vec2 lean=vec2(.095*sin(wave),.075*cos(wave));o-=p;o.xz-=lean*o.y;d.xz-=lean*d.y;o/=rad;d/=rad;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),hi=min(hw,opaque_end-t0);
 if(hi<=lo)return 0.;
 float life=smoothstep(.018+.025*s,.190+.030*s,t)*(1.-smoothstep(.52+.055*s,1.,t))*W[i];
 return max(0.,I(hi,k,a)-I(lo,k,a))*life;
}}
void fragment(){{
 vec2 xy=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(xy,1.,1.);
 vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 world_ray=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 o=(world_to_proxy*vec4(eye,1.)).xyz+CENTER;vec3 d=(world_to_proxy*vec4(world_ray,0.)).xyz;
 float dep=textureLod(opaque_depth,SCREEN_UV,0.).r;float end=100000.;
 if(dep>.0000001){{
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=dep*2.-1.;
#else
 float z=dep;
#endif
 vec4 h=INV_PROJECTION_MATRIX*vec4(xy,z,1.);end=length(h.xyz/h.w);}}
 float t=clamp(art_pose,0.,1.);float mass=0.;float tint=0.;
 for(int i=0;i<9;i++){{float a=lobe(o,d,end,i,t);mass+=a;tint+=a*clamp(P1[i].y/.50,0.,1.);}}
 float a=min(opacity_cap,1.-exp(-visual_strength*mass))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(a<.00001)discard;ALBEDO=mix(low_tone,pale_tone,clamp(tint/max(mass,.000001),0.,1.));ALPHA=a;
}}
'''
(r/'production/mellor_decorative_cloud.gdshader').write_text(s)
g='''@tool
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
'''
(r/'production/Mellor.gd').write_text(g)
t='''[gd_scene load_steps=5 format=3]
[ext_resource type="Script" path="Mellor.gd" id="1"]
[ext_resource type="Shader" path="mellor_decorative_cloud.gdshader" id="2"]
[sub_resource type="BoxMesh" id="proxy"]
size=Vector3(1.24,0.82,1.0)
[sub_resource type="ShaderMaterial" id="art"]
resource_local_to_scene=true
shader=ExtResource("2")
shader_parameter/low_tone=Vector3(0.36,0.305,0.244)
shader_parameter/pale_tone=Vector3(0.435,0.393,0.334)
[node name="MellorDecorativeSidewalkCloud001" type="Node3D"]
script=ExtResource("1")
[node name="DensityEnvelope" type="MeshInstance3D" parent="."]
mesh=SubResource("proxy")
position=Vector3(0.04,0.42,0.02)
material_override=SubResource("art")
visible=false
cast_shadow=0
gi_mode=0
visibility_range_end=20.0
'''
(r/'production/PF_URB_MellorDecorativeSidewalkCloud_001.tscn').write_text(t)
