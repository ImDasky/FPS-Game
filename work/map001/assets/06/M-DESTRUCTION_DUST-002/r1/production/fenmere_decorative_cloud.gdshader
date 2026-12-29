shader_type spatial;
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
const vec3 P0[10]=vec3[10](vec3(-0.170000,0.100000,-0.040000),vec3(-0.260000,0.105000,-0.035000),vec3(-0.130000,0.140000,0.015000),vec3(0.008000,0.125000,0.017000),vec3(0.070000,0.095000,0.040000),vec3(-0.100000,0.102000,0.052000),vec3(-0.210000,0.126000,-0.070000),vec3(0.000000,0.155000,0.018000),vec3(-0.240000,0.140000,-0.020000),vec3(-0.300000,0.085000,0.025000));
const vec3 P1[10]=vec3[10](vec3(0.120000,0.145000,0.040000),vec3(-0.340000,0.130000,-0.025000),vec3(0.080000,0.255000,0.045000),vec3(0.430000,0.180000,0.080000),vec3(0.580000,0.130000,0.160000),vec3(0.130000,0.130000,0.250000),vec3(-0.160000,0.200000,-0.180000),vec3(0.350000,0.300000,0.145000),vec3(-0.350000,0.202000,0.045000),vec3(-0.490000,0.105000,0.115000));
const vec3 R0[10]=vec3[10](vec3(0.150000,0.050000,0.068000),vec3(0.125000,0.049000,0.060000),vec3(0.091000,0.058000,0.069000),vec3(0.105000,0.064000,0.068000),vec3(0.091000,0.047000,0.063000),vec3(0.095000,0.048000,0.065000),vec3(0.101000,0.060000,0.063000),vec3(0.075000,0.064000,0.068000),vec3(0.073000,0.063000,0.065000),vec3(0.077000,0.036000,0.059000));
const vec3 R1[10]=vec3[10](vec3(0.290000,0.085000,0.160000),vec3(0.230000,0.069000,0.120000),vec3(0.210000,0.135000,0.129000),vec3(0.280000,0.101000,0.125000),vec3(0.210000,0.065000,0.105000),vec3(0.200000,0.065000,0.170000),vec3(0.235000,0.090000,0.115000),vec3(0.132000,0.100000,0.086000),vec3(0.160000,0.078000,0.101000),vec3(0.190000,0.052000,0.120000));
const float S[10]=float[10](0.280000,0.770000,0.430000,0.190000,0.880000,0.640000,0.370000,0.560000,0.130000,0.960000);
const float W[10]=float[10](1.080000,0.900000,0.850000,0.980000,0.700000,0.570000,0.660000,0.440000,0.490000,0.460000);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float lobe(vec3 o,vec3 d,float opaque_end,int i,float t){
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
 float t=clamp(art_pose,0.,1.);float mass=0.;float tint=0.;
 for(int i=0;i<10;i++){float a=lobe(o,d,end,i,t);mass+=a;tint+=a*clamp(P1[i].y/.50,0.,1.);}
 float a=opacity_cap*(1.-exp(-visual_strength*mass/max(opacity_cap,.00001)))*(1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world)));
 if(a<.00001)discard;ALBEDO=mix(low_tone,pale_tone,clamp(tint/max(mass,.000001),0.,1.));ALPHA=a;
}
