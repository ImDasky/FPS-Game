shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 art_tone_linear=vec3(.29,.265,.23);
uniform float density=1.02;
uniform float opacity_cap=.23;
uniform float period=9.;
uniform vec2 fade_m=vec2(7.,15.);
uniform float manual_phase=-1.;
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 CENTER=vec3(0.);
const float T0[6]=float[6](0.,.14,.294,.47,.62,.81);
const float S[6]=float[6](.32,.87,.11,.55,.72,.25);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float wisp(vec3 o,vec3 d,float endpoint,float age,float seed){
 float wave=6.28318530718*(.72*age+seed);
 vec3 p=vec3(-.67+1.33*age,.028+.065*sin(wave),.018+.050*cos(wave));
 vec3 rad=vec3(.125+.084*age,.063+.058*age,.064+.050*age);
 vec2 lean=vec2(.11*sin(wave),.09*cos(wave));
 // Detached sideways artistic trajectory; tapered ellipsoidal features, not a physical simulation.
 o-=p;o.yz-=lean*o.x;d.yz-=lean*d.x;o/=rad;d/=rad;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 q=o+d*t0;float k=1.-dot(q,q);if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),hi=min(hw,endpoint-t0);
 if(hi<=lo)return 0.;
 return max(0.,I(hi,k,a)-I(lo,k,a))*smoothstep(0.,.115,age)*(1.-smoothstep(.62,1.,age))*(.80+.28*seed);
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
