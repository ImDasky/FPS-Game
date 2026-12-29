"""Fictional stylized amber window flicker: hand-shaped render-only light silhouettes.
Not an ignition, combustion, heat, fuel, real fire or damage model."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
F=[[-.032,-.122,.007,.084,.075,.068,.15], [.038,-.075,-.012,.073,.084,.060,.68],[-.046,-.023,.015,.062,.091,.048,.35],[.012,.032,.009,.063,.098,.054,.87],[.044,.086,-.009,.042,.080,.043,.23],[-.012,.144,.018,.039,.077,.033,.59],[-.041,.202,.002,.025,.053,.028,.05]]
reg={'asset':'M-FIRE-001','name':'Fensholm amber window flicker','revision':'R1','scope':'Purely decorative hand-shaped stylized warm flicker suspended behind actual existing residential casement. No ignition, heat, actual real combustion processes, lighting emission, damage, fuel, equipment or gameplay.','receiver':'Exact optional Holbeck original enclosed-context fixture including actual casement, two real original glass surfaces and real original desk/chair/floor/partitions. No original room changes; optional visual context lacks complete ceiling and is not a playable building.','pivot_xyz_m':[.90,.31,-.52],'proxy_center_local_m':[0,0,0],'proxy_size_m':[.37,.60,.34],'period_s':5.0,'fields':F,'density':8.,'opacity_cap':.68,'fade_m':[8.,22.],'outer_art_linear_rgb':[.73,.235,.045],'core_art_linear_rgb':[1.15,.61,.19]}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
fmt=lambda a:','.join(f'{v:.6f}'for v in a)
centers=','.join('vec3('+fmt(f[:3])+')'for f in F);radii=','.join('vec3('+fmt(f[3:6])+')'for f in F);seeds=','.join(f'{f[6]:.6f}'for f in F)
s=f'''shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 outer_tone=vec3(.73,.235,.045);
uniform vec3 core_tone=vec3(1.15,.61,.19);
uniform float density=8.;
uniform float opacity_cap=.68;
uniform float period=5.;
uniform vec2 fade_m=vec2(8.,22.);
uniform float manual_phase=-1.;
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 C[7]=vec3[7]({centers});
const vec3 R[7]=vec3[7]({radii});
const float S[7]=float[7]({seeds});
void vertex(){{world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}}
float I(float u,float k,float a){{float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}}
float silhouette(vec3 o,vec3 d,float endpoint,int i,float phase){{
 float wave=6.28318530718*(phase+S[i]);
 float hi=float(i)/6.;
 vec3 p=C[i]+vec3((.006+.022*hi)*sin(wave*3.),.013*cos(wave*2.),.010*sin(wave*2.));
 vec3 rad=R[i]*vec3(.9+.1*cos(wave*2.),.89+.11*sin(wave*3.),.86+.14*cos(wave));
 vec2 lean=vec2(.14*sin(wave),.10*cos(wave));o-=p;o.xz-=lean*o.y;d.xz-=lean*d.y;o/=rad;d/=rad;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),end=min(hw,endpoint-t0);
 if(end<=lo)return 0.;
 return max(0.,I(end,k,a)-I(lo,k,a))*(.67+.33*cos(wave*2.));
}}
void fragment(){{
 vec2 xy=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(xy,1.,1.);
 vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 world_ray=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 o=(world_to_proxy*vec4(eye,1.)).xyz;vec3 d=(world_to_proxy*vec4(world_ray,0.)).xyz;
 float dep=textureLod(opaque_depth,SCREEN_UV,0.).r;float end=100000.;
 if(dep>.0000001){{
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=dep*2.-1.;
#else
 float z=dep;
#endif
 vec4 h=INV_PROJECTION_MATRIX*vec4(xy,z,1.);end=length(h.xyz/h.w);}}
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float mass=0.;float core=0.;for(int i=0;i<7;i++){{float a=silhouette(o,d,end,i,t);mass+=a;core+=a*(1.-float(i)/6.);}}
 float alpha=min(opacity_cap,1.-exp(-density*mass))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(alpha<.00001)discard;ALBEDO=mix(outer_tone,core_tone,clamp(core/max(mass,.000001),0.,1.));ALPHA=alpha;
}}
'''
(r/'production/fensholm_amber_flicker.gdshader').write_text(s)
prior=r.parent.parent/'M-SMOKE-006/r1/production'
g=(prior/'Haverleigh.gd').read_text().replace('0.0,1.2,0.01','0.0,12.0,0.01').replace('visual_density:float=1.02','visual_density:float=8.').replace('0.,1.2','0.,12.').replace('0,.40,.01','0,.85,.01').replace('opacity_cap:float=.23','opacity_cap:float=.68').replace('0.,.40','0.,.85').replace('var cycle:int=4','var cycle:int=0').replace('Vector2(7,15)','Vector2(8,22)')
(r/'production/Fensholm.gd').write_text(g)
t=(prior/'PF_URB_HaverleighLateralWisp_006.tscn').read_text().replace('Haverleigh.gd','Fensholm.gd').replace('haverleigh_lateral_wisp.gdshader','fensholm_amber_flicker.gdshader').replace('HaverleighLateralWisp006','FensholmAmberFlicker001').replace('1.90,0.54,0.48','0.37,0.60,0.34').replace('shader_parameter/art_tone_linear=Vector3(0.29,0.265,0.23)','shader_parameter/outer_tone=Vector3(0.73,0.235,0.045)\nshader_parameter/core_tone=Vector3(1.15,0.61,0.19)').replace('visibility_range_end=16.0','visibility_range_end=23.0')
(r/'production/PF_URB_FensholmAmberFlicker_001.tscn').write_text(t)
