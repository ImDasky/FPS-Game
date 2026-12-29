"""Native source for an original indoor lateral drift; no real process model."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
reg={"asset":"M-SMOKE-003","name":"Calver alcove drift","revision":"R1","source_mode":"Fictional residual decorative smoke in an apparently abandoned service alcove. Hidden notional source behind the already modeled blind utility recess; no modeled combustion, source device, fluid engineering, or real-world relation.","original_receiver":"PF_WicklowStreetRoom_008.tscn from actual verified Wicklow source archive; includes actual A-INT-003 front/rear utility niche, floor, furniture, entry and ceiling. No collision/gameplay or map structure changes.","pivot_xyz_m":[.60,1.23,-3.76],"proxy_center_local_m":[.69,.28,.21],"proxy_size_m":[1.72,1.00,.90],"stages":[0,.17,.333,.51,.69,.84],"styles":[.20,.79,.43,.08,.62,.31],"main_world_door_plane_z_m":0,"opacity_cap":.24,"visual_density":1.05,"period":10.0,"palette_note":"Art authored scene-linear color pending actual reference optically measured and qualified. Not calibrated physical smoke model."}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
src='''shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D scene_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform float density = 1.05;
uniform float opacity_cap = .24;
uniform vec2 fade_m = vec2(7.0, 16.0);
uniform float period=10.0;
uniform float phase_override=-1.0;
uniform vec3 cool_shadow_linear = vec3(.106,.111,.116);
uniform vec3 weak_side_light_linear = vec3(.18,.181,.177);
varying flat mat4 world_to_proxy;
varying flat vec3 proxy_world;
const vec3 CENTER=vec3(.69,.28,.21);
const float OFF[6]=float[6](0.,.17,.333,.51,.69,.84);
const float STYLE[6]=float[6](.20,.79,.43,.08,.62,.31);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);proxy_world=MODEL_MATRIX[3].xyz;}
float primitive(float u,float k,float a){float t=u*u;return u*(k*k-(2.0/3.0)*k*a*t+.20*a*a*t*t);}
float wisp(vec3 eye,vec3 d,float endpoint,float age,float st){
 float q=6.28318530718*(.74*age+st);
 // Semantically a compact, deliberately side-drifting art field. Not a real-world model.
 vec3 p=vec3(.15+.87*age, .07+.29*age+.037*sin(q)*smoothstep(.0,.22,age),.055+.31*age+.034*cos(q)*smoothstep(.0,.25,age));
 vec3 radius=vec3(.12+.17*age,.085+.062*age,.055+.10*age);
 vec3 o=eye-p;
 vec2 k=vec2(.10+.23*sin(q),.035+.18*cos(q));
 o.yz-=k*o.x;d.yz-=k*d.x;
 o/=radius;d/=radius;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 b=o+d*t0;float c=1.0-dot(b,b);
 if(c<=0.)return 0.;
 float w=sqrt(c/a),lo=max(-w,-t0),hi=min(w,endpoint-t0);
 if(hi<=lo)return 0.;
 float envelope=smoothstep(0.,.11,age)*(1.-smoothstep(.43,1.,age))*(.88+.20*st);
 return envelope*max(0.,primitive(hi,c,a)-primitive(lo,c,a));
}
void fragment(){
 vec2 xy=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(xy,1.,1.);
 vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 ray=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 local=(world_to_proxy*vec4(eye,1.)).xyz+CENTER;
 vec3 d=(world_to_proxy*vec4(ray,0.)).xyz;
 float depth=textureLod(scene_depth,SCREEN_UV,0.).r;
 float e=100000.;
 if(depth>.0000001){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=depth*2.-1.;
#else
 float z=depth;
#endif
 vec4 h=INV_PROJECTION_MATRIX*vec4(xy,z,1.);e=length(h.xyz/h.w);}
 float phase=phase_override<0.?fract(TIME/period):fract(phase_override);
 float total=0.;float age_weight=0.;
 for(int i=0;i<6;i++){
  float s=fract(phase+OFF[i]);float m=wisp(local,d,e,s,STYLE[i]);total+=m;age_weight+=s*m;
 }
 float a=min(opacity_cap,1.-exp(-density*total))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,proxy_world)));
 if(a<.00001)discard;
 ALBEDO=mix(cool_shadow_linear,weak_side_light_linear,clamp(age_weight/max(total,.00000001),0.,1.));
 ALPHA=a;
}
'''
(r/'production/calver_lateral_drift.gdshader').write_text(src)
# Source-independent instance control, retaining the native no-contact convention.
g=(r.parent.parent/'M-SMOKE-002/r1/production/Rookwell.gd').read_text()
g=g.replace('var visual_density:float=.90','var visual_density:float=1.05').replace('var opacity_cap:float=.30','var opacity_cap:float=.24').replace('var cycle:int=2','var cycle:int=4').replace('Vector2(18,34)','Vector2(7,16)').replace('"extinction"','"density"').replace('"manual_phase"','"phase_override"').replace('"fade_distances"','"fade_m"').replace('"period_s"','"period"')
(r/'production/CalverDrift.gd').write_text(g)
s='''[gd_scene load_steps=5 format=3]
[ext_resource type="Script" path="CalverDrift.gd" id="1"]
[ext_resource type="Shader" path="calver_lateral_drift.gdshader" id="2"]
[sub_resource type="BoxMesh" id="proxy"]
size=Vector3(1.72,1.00,0.90)
[sub_resource type="ShaderMaterial" id="optical"]
resource_local_to_scene=true
shader=ExtResource("2")
shader_parameter/cool_shadow_linear=Vector3(0.106,0.111,0.116)
shader_parameter/weak_side_light_linear=Vector3(0.18,0.181,0.177)
[node name="CalverAlcoveDrift003" type="Node3D"]
script=ExtResource("1")
[node name="DensityEnvelope" type="MeshInstance3D" parent="."]
mesh=SubResource("proxy")
position=Vector3(0.69,0.28,0.21)
material_override=SubResource("optical")
visible=false
cast_shadow=0
gi_mode=0
visibility_range_end=17.0
[node name="Deadline" type="Timer" parent="."]
one_shot=true
'''
(r/'production/PF_URB_CalverAlcoveDrift_003.tscn').write_text(s)
