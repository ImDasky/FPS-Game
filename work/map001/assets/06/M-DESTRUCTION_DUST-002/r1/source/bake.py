"""Fenmere: original purely cosmetic hand-shaped transient game art.
No destructive action, triggering system, causal mechanism, real-world particle/material physics, hazardous process or weapon."""
from pathlib import Path
import json,math
r=Path(__file__).resolve().parents[1]
# Named overlapping art lobes. All dimensions and phases are visual envelope design only.
F=[{'id': 'low-leading-fold', 'start': [-0.17, 0.1, -0.04], 'end': [0.12, 0.145, 0.04], 'r0': [0.15, 0.05, 0.068], 'r1': [0.29, 0.085, 0.16], 'seed': 0.28, 'weight': 1.08}, {'id': 'left-taper', 'start': [-0.26, 0.105, -0.035], 'end': [-0.34, 0.13, -0.025], 'r0': [0.125, 0.049, 0.06], 'r1': [0.23, 0.069, 0.12], 'seed': 0.77, 'weight': 0.9}, {'id': 'rising-center-fold', 'start': [-0.13, 0.14, 0.015], 'end': [0.08, 0.255, 0.045], 'r0': [0.091, 0.058, 0.069], 'r1': [0.21, 0.135, 0.129], 'seed': 0.43, 'weight': 0.85}, {'id': 'right-outer-fold', 'start': [0.008, 0.125, 0.017], 'end': [0.43, 0.18, 0.08], 'r0': [0.105, 0.064, 0.068], 'r1': [0.28, 0.101, 0.125], 'seed': 0.19, 'weight': 0.98}, {'id': 'right-slender-return', 'start': [0.07, 0.095, 0.04], 'end': [0.58, 0.13, 0.16], 'r0': [0.091, 0.047, 0.063], 'r1': [0.21, 0.065, 0.105], 'seed': 0.88, 'weight': 0.7}, {'id': 'front-veil', 'start': [-0.1, 0.102, 0.052], 'end': [0.13, 0.13, 0.25], 'r0': [0.095, 0.048, 0.065], 'r1': [0.2, 0.065, 0.17], 'seed': 0.64, 'weight': 0.57}, {'id': 'rear-veil', 'start': [-0.21, 0.126, -0.07], 'end': [-0.16, 0.2, -0.18], 'r0': [0.101, 0.06, 0.063], 'r1': [0.235, 0.09, 0.115], 'seed': 0.37, 'weight': 0.66}, {'id': 'raised-tip', 'start': [0.0, 0.155, 0.018], 'end': [0.35, 0.3, 0.145], 'r0': [0.075, 0.064, 0.068], 'r1': [0.132, 0.1, 0.086], 'seed': 0.56, 'weight': 0.44}, {'id': 'thin-left-brow', 'start': [-0.24, 0.14, -0.02], 'end': [-0.35, 0.202, 0.045], 'r0': [0.073, 0.063, 0.065], 'r1': [0.16, 0.078, 0.101], 'seed': 0.13, 'weight': 0.49}, {'id': 'lower-tail', 'start': [-0.3, 0.085, 0.025], 'end': [-0.49, 0.105, 0.115], 'r0': [0.077, 0.036, 0.059], 'r1': [0.19, 0.052, 0.12], 'seed': 0.96, 'weight': 0.46}]
reg={'asset':'M-DESTRUCTION_DUST-002','name':'Fenmere lateral low decorative sidewalk veil','revision':'R1','scope':'One-shot purely cosmetic low layered lateral dust-like veil; broad low asymmetrical footprint distinct from the earlier compact Mellor lobe, hand-shaped artist pose interpolation only; no cause or destructive mechanism, no weapon or real-world explosion/fire/aerosol/mass/transport modeling, no physical particles, no light, collision, damage, audio or gameplay. No actual destruction compatibility claim.','receiver':'Unmodified true existing PF_WicklowStreetRoom_008 / ActualPavement original source. Exact retained Elmwick source camera baselines reused, actual original native geometry readback and original PBR donor. No full city or completed playable map claim.','pivot_xyz_m':[1.05,0.,1.04],'proxy_center_local_m':[.05,.24,.07],'proxy_size_m':[1.74,.46,.96],'artist_duration_s':3.8,'fields':F,'visual_strength':3.45,'opacity_cap':.32,'fade_m':[9.,19.],'low_art_linear_rgb':[.37,.333,.287],'pale_art_linear_rgb':[.45,.42,.382]}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
fmt=lambda a:','.join(f'{v:.6f}'for v in a)
arr=lambda key:','.join('vec3('+fmt(f[key])+')'for f in F)
scalar=lambda key:','.join(f"{f[key]:.6f}"for f in F)
s=f'''shader_type spatial;
// Purely decorative fictional artist-authored shapes. No destructive trigger or physical process.
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 low_tone=vec3(.37,.333,.287);
uniform vec3 pale_tone=vec3(.45,.42,.382);
uniform float visual_strength=3.45;
uniform float opacity_cap=.32;
uniform float art_pose=0.;
uniform vec2 fade_m=vec2(9.,19.);
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 CENTER=vec3(.05,.24,.07);
const vec3 P0[10]=vec3[10]({arr('start')});
const vec3 P1[10]=vec3[10]({arr('end')});
const vec3 R0[10]=vec3[10]({arr('r0')});
const vec3 R1[10]=vec3[10]({arr('r1')});
const float S[10]=float[10]({scalar('seed')});
const float W[10]=float[10]({scalar('weight')});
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
 for(int i=0;i<10;i++){{float a=lobe(o,d,end,i,t);mass+=a;tint+=a*clamp(P1[i].y/.50,0.,1.);}}
 float a=opacity_cap*(1.-exp(-visual_strength*mass/max(opacity_cap,.00001)))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(a<.00001)discard;ALBEDO=mix(low_tone,pale_tone,clamp(tint/max(mass,.000001),0.,1.));ALPHA=a;
}}
'''
(r/'production/fenmere_decorative_cloud.gdshader').write_text(s)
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
@export_range(0.,4.,.01) var visual_strength:float=3.45:
 set(v):
  visual_strength=clampf(v,0.,4.)
  if is_node_ready():_sync()
@export_range(0.,.60,.01) var opacity_cap:float=.32:
 set(v):
  opacity_cap=clampf(v,0.,.60)
  if is_node_ready():_sync()
@export_range(.10,10.,.10) var artist_duration_s:float=3.8:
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
(r/'production/Fenmere.gd').write_text(g)
t='''[gd_scene load_steps=5 format=3]
[ext_resource type="Script" path="Fenmere.gd" id="1"]
[ext_resource type="Shader" path="fenmere_decorative_cloud.gdshader" id="2"]
[sub_resource type="BoxMesh" id="proxy"]
size=Vector3(1.74,0.46,0.96)
[sub_resource type="ShaderMaterial" id="art"]
resource_local_to_scene=true
shader=ExtResource("2")
shader_parameter/low_tone=Vector3(0.37,0.333,0.287)
shader_parameter/pale_tone=Vector3(0.45,0.42,0.382)
[node name="FenmereDecorativeSidewalkVeil002" type="Node3D"]
script=ExtResource("1")
[node name="DensityEnvelope" type="MeshInstance3D" parent="."]
mesh=SubResource("proxy")
position=Vector3(0.05,0.24,0.07)
material_override=SubResource("art")
visible=false
cast_shadow=0
gi_mode=0
visibility_range_end=20.0
'''
(r/'production/PF_URB_FenmereDecorativeSidewalkVeil_002.tscn').write_text(t)
