shader_type spatial;
// Purely decorative fictional artist-authored shapes. No destructive trigger or physical process.
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth:hint_depth_texture,repeat_disable,filter_nearest;
uniform vec3 low_tone=vec3(.315,.272,.222);
uniform vec3 pale_tone=vec3(.405,.363,.310);
uniform float visual_strength=3.0;
uniform float opacity_cap=.42;
uniform float art_pose=0.;
uniform vec2 fade_m=vec2(9.,19.);
varying flat mat4 world_to_proxy;
varying flat vec3 center_world;
const vec3 CENTER=vec3(.04,.42,.02);
const vec3 P0[18]=vec3[18](vec3(0.015000,0.100000,0.015000),vec3(-0.075000,0.160000,-0.012000),vec3(0.105000,0.161000,0.012000),vec3(-0.008000,0.190000,-0.018000),vec3(0.072000,0.184000,0.022000),vec3(0.017000,0.105000,0.070000),vec3(-0.036000,0.178000,-0.052000),vec3(-0.080000,0.190000,0.014000),vec3(0.080000,0.098000,-0.026000),vec3(-0.075000,0.104000,0.028000),vec3(0.090000,0.100000,0.025000),vec3(-0.064000,0.200000,0.021000),vec3(0.080000,0.175000,-0.020000),vec3(0.030000,0.130000,0.040000),vec3(0.035000,0.117000,0.005000),vec3(-0.055000,0.165000,0.014000),vec3(0.075000,0.180000,-0.030000),vec3(-0.023000,0.180000,0.031000));
const vec3 P1[18]=vec3[18](vec3(0.055000,0.175000,0.045000),vec3(-0.270000,0.245000,-0.045000),vec3(0.300000,0.278000,0.052000),vec3(-0.065000,0.447000,0.018000),vec3(0.194000,0.390000,0.141000),vec3(0.055000,0.145000,0.224000),vec3(-0.105000,0.300000,-0.192000),vec3(-0.226000,0.393000,0.094000),vec3(0.220000,0.139000,-0.130000),vec3(-0.230000,0.122000,0.115000),vec3(0.240000,0.145000,0.179000),vec3(-0.145000,0.455000,0.083000),vec3(0.310000,0.305000,-0.030000),vec3(0.025000,0.235000,0.265000),vec3(0.090000,0.169000,0.106000),vec3(-0.035000,0.320000,0.055000),vec3(0.175000,0.310000,-0.125000),vec3(-0.120000,0.400000,0.100000));
const vec3 R0[18]=vec3[18](vec3(0.105000,0.064000,0.092000),vec3(0.078000,0.061000,0.067000),vec3(0.080000,0.062000,0.066000),vec3(0.080000,0.068000,0.074000),vec3(0.072000,0.067000,0.069000),vec3(0.084000,0.059000,0.065000),vec3(0.078000,0.064000,0.068000),vec3(0.065000,0.066000,0.059000),vec3(0.070000,0.052000,0.061000),vec3(0.055000,0.035000,0.045000),vec3(0.048000,0.037000,0.046000),vec3(0.044000,0.053000,0.044000),vec3(0.050000,0.055000,0.042000),vec3(0.050000,0.042000,0.041000),vec3(0.035000,0.028000,0.030000),vec3(0.041000,0.053000,0.038000),vec3(0.036000,0.050000,0.035000),vec3(0.032000,0.036000,0.035000));
const vec3 R1[18]=vec3[18](vec3(0.275000,0.135000,0.205000),vec3(0.207000,0.139000,0.158000),vec3(0.208000,0.151000,0.156000),vec3(0.176000,0.181000,0.150000),vec3(0.155000,0.164000,0.142000),vec3(0.195000,0.109000,0.170000),vec3(0.189000,0.144000,0.162000),vec3(0.139000,0.153000,0.123000),vec3(0.182000,0.106000,0.139000),vec3(0.147000,0.052000,0.087000),vec3(0.120000,0.057000,0.072000),vec3(0.099000,0.094000,0.067000),vec3(0.091000,0.096000,0.074000),vec3(0.095000,0.078000,0.077000),vec3(0.108000,0.052000,0.115000),vec3(0.084000,0.147000,0.093000),vec3(0.094000,0.102000,0.073000),vec3(0.073000,0.055000,0.066000));
const float S[18]=float[18](0.320000,0.780000,0.180000,0.530000,0.930000,0.120000,0.670000,0.410000,0.860000,0.210000,0.680000,0.370000,0.870000,0.460000,0.350000,0.620000,0.800000,0.110000);
const float W[18]=float[18](0.780000,0.700000,0.670000,0.780000,0.620000,0.650000,0.580000,0.520000,0.510000,0.870000,0.900000,0.990000,0.840000,0.910000,1.320000,1.240000,1.120000,1.130000);
const float SIGN[18]=float[18](1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,1.000000,-1.000000,-1.000000,-1.000000,-1.000000);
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
 // Nonphysical color-art sculpting: broad connected art, narrower feather accents and subtractive coverage pockets.
 float t=clamp(art_pose,0.,1.);float positive=0.;float pocket=0.;float tint=0.;
 for(int i=0;i<18;i++){float a=lobe(o,d,end,i,t);if(SIGN[i]>0.){positive+=a;tint+=a*clamp(P1[i].y/.50+(i>=9?.24:0.),0.,1.);}else{pocket+=a;}}
 // Artistic coverage refinement only: bounded pocket response retains continuous translucent color.
 float pocket_response=1.-exp(-4.5*pocket);
 float mass=positive*(1.-.68*pocket_response);
 // Soft compression rather than flat hard cap: retain internal variations of the artistic shape.
 float alpha=opacity_cap*(1.-exp(-visual_strength*mass/max(opacity_cap,.00001)));
 alpha*=1.-smoothstep(fade_m.x,fade_m.y,distance(eye,center_world));
 if(alpha<.00001)discard;ALBEDO=mix(low_tone,pale_tone,clamp(tint/max(positive,.000001),0.,1.));ALPHA=alpha;
}
