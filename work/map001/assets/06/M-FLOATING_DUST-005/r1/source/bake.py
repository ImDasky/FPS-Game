"""Source registration against the actual original limestone and cast crossing.
All quantities describe decorative fictional render density, not real aerosol."""
from pathlib import Path
import json, numpy as np, math,hashlib
r=Path(__file__).resolve().parents[1];q=r.parents[5];local=q/'quaymere-geometry';host=q/'quaymere-host'
D=json.loads((local/'native-geometry-manifest.json').read_text());pts=[]
for item in D['objects']:
 matrix=np.asarray(item['world']);base=matrix[:3].T; pos=matrix[3]
 for mid,_ in item['parts']:
  xyz=np.fromfile(local/(mid+'.xyz'),'<f4').reshape(-1,3)
  world=xyz@base.T+pos
  pts.append(world)
V=np.concatenate(pts);P=np.asarray(json.loads((r/'source/ground-contact.json').read_text()),dtype=object);Q=P[:,:3].astype(float)
fields=[];pivot=np.array([5.0,0.,-5.55])
# Centres remain distinct, low and shallow; registration covers full excursion plus shape.
for i,(x,z,rx,ry,rz,seed) in enumerate([(-.46,.16,.22,.032,.08,.18),(-.18,.06,.26,.045,.10,.78),(.10,-.03,.23,.039,.09,.35),(.35,-.13,.22,.032,.095,.90),(-.29,-.32,.25,.039,.10,.55),(.02,-.40,.30,.049,.11,.08),(.33,-.48,.22,.037,.085,.64),(.56,-.23,.17,.027,.075,.42)]):
 X,Z=x+pivot[0],z+pivot[2]
 # diagonal lean shear of the long field; margin encloses all phases.
 lo=np.array([X-rx-.09,Z-rz-.12]);hi=np.array([X+rx+.09,Z+rz+.12])
 ray=Q[(Q[:,0]>=lo[0])&(Q[:,0]<=hi[0])&(Q[:,1]>=lo[1])&(Q[:,1]<=hi[1])]
 actual=V[(V[:,0]>=lo[0])&(V[:,0]<=hi[0])&(V[:,2]>=lo[1])&(V[:,2]<=hi[1])]
 assert len(ray)>30 and len(actual)>0,(i,len(ray),len(actual))
 top=max(float(ray[:,2].max()),float(actual[:,1].max())); cy=round(top+ry+.014,6)
 fields.append(dict(center=[x,cy,z],radii=[rx,ry,rz],seed=seed,ray_count=len(ray),actual_vertex_count=len(actual),max_original_ground_y=top,clearance_m=round(cy-ry-top-.004,6),swept_ground_rect=[lo.tolist(),hi.tolist()]))
reg={'asset':'M-FLOATING_DUST-005','name':'Quaymere crossing drift','revision':'R1','scope':'Detached near-floor decorative fictional dust wisps; no real aerosol or equipment models or gameplay. Exact original Henshaw four-way limestone/concrete tactile crossing, not cobblestone; final original authentic cobble context is open.','source_original_scene':'res://henshaw/PF_Map001_Henshaw_Linked_Streets.tscn','pivot_xyz_m':pivot.tolist(),'proxy_center_local_m':[.045,.125,-.11],'proxy_size_m':[1.6,.32,1.16],'fields':fields,'period_s':8.,'density':1.4,'opacity_cap':.13,'fade_m':[5.,13.],'art_source_linear_rgb':[.30,.27,.22],'horizontal_sway_m':[.070,.040],'vertical_sway_m':.004,'lean_z_per_x':-.18}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
fmt=lambda a:','.join(f'{v:.6f}' for v in a)
centers=','.join('vec3('+fmt(f['center'])+')'for f in fields)
radii=','.join('vec3('+fmt(f['radii'])+')'for f in fields)
seeds=','.join(f"{f['seed']:.6f}"for f in fields)
s=f'''shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 art_tone_linear=vec3(.30,.27,.22);
uniform float density=1.4;
uniform float opacity_cap=.13;
uniform float period=8.;
uniform vec2 fade_m=vec2(5.,13.);
uniform float manual_phase=-1.;
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 CENTER=vec3(.045,.125,-.11);
const vec3 C[8]=vec3[8]({centers});
const vec3 R[8]=vec3[8]({radii});
const float S[8]=float[8]({seeds});
void vertex(){{world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}}
float I(float u,float k,float a){{float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}}
float patch(vec3 o,vec3 d,float endpoint,int i,float phase){{
 float seed=S[i];float wave=6.28318530718*(phase+seed);
 vec3 p=C[i]+vec3(.070*sin(wave),.004*sin(wave*2.),.040*cos(wave));
 vec3 rad=R[i];o-=p;o.z+=.18*o.x;d.z+=.18*d.x;o/=rad;d/=rad;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),hi=min(hw,endpoint-t0);
 if(hi<=lo)return 0.;
 return max(0.,I(hi,k,a)-I(lo,k,a))*(.66+.34*cos(wave+.35))*(.89+.1*seed);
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
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float mass=0.;for(int i=0;i<8;i++){{mass+=patch(o,d,end,i,t);}}
 float a=min(opacity_cap,1.-exp(-density*mass))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(a<.00001)discard;ALBEDO=art_tone_linear;ALPHA=a;
}}
'''
(r/'production/quaymere_crossing_drift.gdshader').write_text(s)
prev=r.parent.parent/'M-SMOKE-005/r1/production'
g=(prev/'Marnell.gd').read_text().replace('0.0,1.2,0.01','0.0,1.8,0.01').replace('visual_density:float=.95','visual_density:float=1.4').replace('0.,1.2','0.,1.8').replace('opacity_cap:float=.23','opacity_cap:float=.13').replace('var cycle:int=4','var cycle:int=3').replace('Vector2(16,34)','Vector2(5,13)')
(r/'production/Quaymere.gd').write_text(g)
t=(prev/'PF_URB_MarnellRecessWisp_005.tscn').read_text().replace('Marnell.gd','Quaymere.gd').replace('marnell_recess_wisp.gdshader','quaymere_crossing_drift.gdshader').replace('MarnellRecessWisp005','QuaymereCrossingDrift005').replace('1.65,0.72,1.55','1.6,0.32,1.16').replace('0.50,0.16,0.43','0.045,0.125,-0.11').replace('0.24,0.215,0.18','0.30,0.27,0.22').replace('visibility_range_end=35.0','visibility_range_end=14.0')
(r/'production/PF_URB_QuaymereCrossingDrift_005.tscn').write_text(t)
