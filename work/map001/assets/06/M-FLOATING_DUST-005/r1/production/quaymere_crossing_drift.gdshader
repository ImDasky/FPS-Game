shader_type spatial;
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
const vec3 C[8]=vec3[8](vec3(-0.460000,0.105149,0.160000),vec3(-0.180000,0.134999,0.060000),vec3(0.100000,0.105210,-0.030000),vec3(0.350000,0.112963,-0.130000),vec3(-0.290000,0.153172,-0.320000),vec3(0.020000,0.163268,-0.400000),vec3(0.330000,0.150966,-0.480000),vec3(0.560000,0.126551,-0.230000));
const vec3 R[8]=vec3[8](vec3(0.220000,0.032000,0.080000),vec3(0.260000,0.045000,0.100000),vec3(0.230000,0.039000,0.090000),vec3(0.220000,0.032000,0.095000),vec3(0.250000,0.039000,0.100000),vec3(0.300000,0.049000,0.110000),vec3(0.220000,0.037000,0.085000),vec3(0.170000,0.027000,0.075000));
const float S[8]=float[8](0.180000,0.780000,0.350000,0.900000,0.550000,0.080000,0.640000,0.420000);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float patch(vec3 o,vec3 d,float endpoint,int i,float phase){
 float seed=S[i];float wave=6.28318530718*(phase+seed);
 vec3 p=C[i]+vec3(.070*sin(wave),.004*sin(wave*2.),.040*cos(wave));
 vec3 rad=R[i];o-=p;o.z+=.18*o.x;d.z+=.18*d.x;o/=rad;d/=rad;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),hi=min(hw,endpoint-t0);
 if(hi<=lo)return 0.;
 return max(0.,I(hi,k,a)-I(lo,k,a))*(.66+.34*cos(wave+.35))*(.89+.1*seed);
}
void fragment(){
 vec2 xy=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(xy,1.,1.);
 vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 world_ray=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 o=(world_to_proxy*vec4(eye,1.)).xyz+CENTER;vec3 d=(world_to_proxy*vec4(world_ray,0.)).xyz;
 float dep=textureLod(opaque_depth,SCREEN_UV,0.).r;float end=100000.;
 if(dep>.0000001){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=dep*2.-1.;
#else
 float z=dep;
#endif
 vec4 h=INV_PROJECTION_MATRIX*vec4(xy,z,1.);end=length(h.xyz/h.w);}
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float mass=0.;for(int i=0;i<8;i++){mass+=patch(o,d,end,i,t);}
 float a=min(opacity_cap,1.-exp(-density*mass))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(a<.00001)discard;ALBEDO=art_tone_linear;ALPHA=a;
}
