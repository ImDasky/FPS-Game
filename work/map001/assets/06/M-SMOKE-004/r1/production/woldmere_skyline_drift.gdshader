shader_type spatial;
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
