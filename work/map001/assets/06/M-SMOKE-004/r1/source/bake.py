"""Original distance-specific purely decorative fictional drift. View-independent shallow shear wisp artist control."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
reg={"asset":"M-SMOKE-004","name":"Woldmere detached skyline wisp","revision":"R1","creative_scope":"Original fictional distant detached atmospheric wisp drifting broadly along a skyline, not a local roof chimney or close interior smoke. No combustion/device/real process design.","receiver":"New diagnostic skyline from actual original A-WALL-007 Far facade and A-CEILING-002 cap module copies. Historical J-DISTANT_BUILDING-001 real source absent; explicitly not recovered. Final skyline integration on hold.","pivot_xyz_m":[-5.35,9.04,-44.75],"proxy_center_local_xyz_m":[1.95,.54,-.21],"proxy_dimensions_m":[5.90,2.05,2.10],"period_s":12.0,"birth":[0,.141,.287,.46,.606,.77,.91],"styles":[.22,.79,.43,.08,.61,.35,.92],"source_scene_linear_rgb":[.055,.059,.064],"visual_density":.67,"opacity_cap":.24,"fade_m":[44,85]}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
s='''shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 source_linear=vec3(.055,.059,.064);
uniform float density=.67;
uniform float opacity_cap=.24;
uniform float period=12.;
uniform vec2 fade_m=vec2(44.,85.);
uniform float manual_phase=-1.;
varying flat mat4 world_to_proxy;
varying flat vec3 proxy_world;
const vec3 CENTER=vec3(1.95,.54,-.21);
const float T0[7]=float[7](0.,.141,.287,.46,.606,.77,.91);
const float ST[7]=float[7](.22,.79,.43,.08,.61,.35,.92);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);proxy_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float wisp(vec3 o,vec3 d,float endpoint,float age,float st){
 float wave=6.28318530718*(.81*age+st);
 vec3 p=vec3(.16+3.95*age,.12+.90*age-.20*age*age+.080*sin(wave)*smoothstep(0.,.32,age),-.13*age+.19*sin(wave+.8)*smoothstep(0.,.35,age));
 vec3 r=vec3(.24+.43*age,.11+.29*age,.15+.37*age);
 vec2 shear=vec2(.04+.15*sin(wave),-.05+.22*cos(wave));
 o-=p;
 o.yz-=shear*o.x;d.yz-=shear*d.x;
 o/=r;d/=r;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);
 if(k<=0.)return 0.;
 float halfw=sqrt(k/a),lo=max(-halfw,-t0),hi=min(halfw,endpoint-t0);
 if(hi<=lo)return 0.;
 float w=smoothstep(0.,.12,age)*(1.-smoothstep(.49,1.,age))*(.87+.22*st);
 return max(0.,I(hi,k,a)-I(lo,k,a))*w;
}
void fragment(){
 vec2 sc=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(sc,1.,1.);
 vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 world_ray=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 o=(world_to_proxy*vec4(eye,1.)).xyz+CENTER;
 vec3 d=(world_to_proxy*vec4(world_ray,0.)).xyz;
 float dep=textureLod(opaque_depth,SCREEN_UV,0.).r;float end=100000.;
 if(dep>.0000001){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=dep*2.-1.;
#else
 float z=dep;
#endif
 vec4 h=INV_PROJECTION_MATRIX*vec4(sc,z,1.);end=length(h.xyz/h.w);}
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float total=0.;
 for(int i=0;i<7;i++){total+=wisp(o,d,end,fract(t+T0[i]),ST[i]);}
 float a=min(opacity_cap,1.-exp(-density*total))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,proxy_world)));
 if(a<.00001)discard;
 ALBEDO=source_linear;ALPHA=a;
}
'''
(r/'production/woldmere_skyline_drift.gdshader').write_text(s)
g=(r.parent.parent/'M-STEAM-003/r1/production/Larkmere.gd').read_text().replace('var visual_density:float=.87','var visual_density:float=.67').replace('var opacity_cap:float=.18','var opacity_cap:float=.24').replace('var cycle:int=3','var cycle:int=5').replace('Vector2(7,16)','Vector2(44,85)').replace('clampf(v.x,2,65)','clampf(v.x,2,130)').replace('clampf(v.y,near_m+1,75)','clampf(v.y,near_m+1,150)')
assert 'Vector2(44,85)' in g and 'clampf(v.y,near_m+1,150)' in g
(r/'production/Woldmere.gd').write_text(g)
t='''[gd_scene load_steps=5 format=3]
[ext_resource type="Script" path="Woldmere.gd" id="1"]
[ext_resource type="Shader" path="woldmere_skyline_drift.gdshader" id="2"]
[sub_resource type="BoxMesh" id="proxy"]
size=Vector3(5.90,2.05,2.10)
[sub_resource type="ShaderMaterial" id="optical"]
resource_local_to_scene=true
shader=ExtResource("2")
shader_parameter/source_linear=Vector3(0.055,0.059,0.064)
[node name="WoldmereSkylineWisp004" type="Node3D"]
script=ExtResource("1")
[node name="DensityEnvelope" type="MeshInstance3D" parent="."]
mesh=SubResource("proxy")
position=Vector3(1.95,0.54,-0.21)
material_override=SubResource("optical")
visible=false
cast_shadow=0
gi_mode=0
visibility_range_end=86.0
[node name="Deadline" type="Timer" parent="."]
one_shot=true
'''
(r/'production/PF_URB_WoldmereSkylineWisp_004.tscn').write_text(t)
