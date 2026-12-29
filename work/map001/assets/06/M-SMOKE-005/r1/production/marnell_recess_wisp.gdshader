shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 art_tone_linear=vec3(.24,.215,.18);
uniform float density=.95;
uniform float opacity_cap=.23;
uniform float period=10.;
uniform vec2 fade_m=vec2(16.,34.);
uniform float manual_phase=-1.;
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 CENTER=vec3(.50,.16,.43);
const float T0[6]=float[6](0.,.166,.336,.497,.667,.83);
const float S[6]=float[6](.14,.62,.89,.28,.75,.43);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float wisp(vec3 o,vec3 d,float endpoint,float age,float seed){
 float wave=6.28318530718*(.94*age+seed);
 vec3 p=vec3(.08+.85*age,.12+.24*age-.07*age*age+.023*sin(wave)*smoothstep(.0,.31,age),.05+.85*age+.03*cos(wave)*smoothstep(0.,.30,age));
 vec3 rad=vec3(.09+.16*age,.07+.08*age,.045+.16*age);
 vec2 lean=vec2(.08+.20*sin(wave),-.025+.045*cos(wave));
 // Curved plan drift along exterior opening; anisotropic fictional surface art volume.
 o-=p;o.xy-=lean*o.z;d.xy-=lean*d.z;
 o/=rad;d/=rad;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),hi=min(hw,endpoint-t0);
 if(hi<=lo)return 0.;
 return max(0.,I(hi,k,a)-I(lo,k,a))*smoothstep(0.,.10,age)*(1.-smoothstep(.41,1.,age))*(.84+.25*seed);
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
 float mass=0.;for(int i=0;i<6;i++){mass+=wisp(o,d,end,fract(t+T0[i]),S[i]);}
 float a=min(opacity_cap,1.-exp(-density*mass))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(a<.00001)discard;ALBEDO=art_tone_linear;ALPHA=a;
}
