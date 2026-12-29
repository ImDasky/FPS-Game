shader_type spatial;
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
const vec3 C[7]=vec3[7](vec3(-0.032000,-0.122000,0.007000),vec3(0.038000,-0.075000,-0.012000),vec3(-0.046000,-0.023000,0.015000),vec3(0.012000,0.032000,0.009000),vec3(0.044000,0.086000,-0.009000),vec3(-0.012000,0.144000,0.018000),vec3(-0.041000,0.202000,0.002000));
const vec3 R[7]=vec3[7](vec3(0.084000,0.075000,0.068000),vec3(0.073000,0.084000,0.060000),vec3(0.062000,0.091000,0.048000),vec3(0.063000,0.098000,0.054000),vec3(0.042000,0.080000,0.043000),vec3(0.039000,0.077000,0.033000),vec3(0.025000,0.053000,0.028000));
const float S[7]=float[7](0.150000,0.680000,0.350000,0.870000,0.230000,0.590000,0.050000);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float silhouette(vec3 o,vec3 d,float endpoint,int i,float phase){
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
}
void fragment(){
 vec2 xy=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(xy,1.,1.);
 vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 world_ray=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 o=(world_to_proxy*vec4(eye,1.)).xyz;vec3 d=(world_to_proxy*vec4(world_ray,0.)).xyz;
 float dep=textureLod(opaque_depth,SCREEN_UV,0.).r;float end=100000.;
 if(dep>.0000001){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=dep*2.-1.;
#else
 float z=dep;
#endif
 vec4 h=INV_PROJECTION_MATRIX*vec4(xy,z,1.);end=length(h.xyz/h.w);}
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float mass=0.;float core=0.;for(int i=0;i<7;i++){float a=silhouette(o,d,end,i,t);mass+=a;core+=a*(1.-float(i)/6.);}
 float alpha=min(opacity_cap,1.-exp(-density*mass))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(alpha<.00001)discard;ALBEDO=mix(outer_tone,core_tone,clamp(core/max(mass,.000001),0.,1.));ALPHA=alpha;
}
