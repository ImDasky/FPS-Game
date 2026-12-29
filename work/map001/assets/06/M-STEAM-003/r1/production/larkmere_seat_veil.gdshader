shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform vec3 veil_source_linear=vec3(.19,.177,.155);
uniform float density=.87;
uniform float opacity_cap=.18;
uniform float period=8.;
uniform vec2 fade_m=vec2(7.,16.);
uniform float manual_phase=-1.;
varying flat mat4 world_to_proxy;
varying flat vec3 proxy_world;
const vec3 CENTER=vec3(.205,-.078,.035);
const float BIRTH[5]=float[5](0.,.20,.43,.66,.83);
const float STYLE[5]=float[5](.26,.71,.12,.58,.89);
void vertex(){world_to_proxy=inverse(MODEL_MATRIX);proxy_world=MODEL_MATRIX[3].xyz;}
float I(float u,float k,float a){float q=u*u;return u*(k*k-(2.0/3.0)*k*a*q+.2*a*a*q*q);}
float wisp(vec3 o,vec3 d,float endpoint,float age,float st){
 float wave=6.28318530718*(.92*age+st);
 vec3 p=vec3(.015+.34*age,-.020-.095*sin(1.570796327*age)+.045*age*age,.042*age+.037*sin(wave)*smoothstep(0.,.34,age));
 vec3 r=vec3(.022+.081*age,.016+.027*age,.018+.043*age);
 vec2 shear=vec2(-.03+.08*sin(wave),.10+.17*cos(wave));
 o-=p;o.yz-=shear*o.x;d.yz-=shear*d.x;
 o/=r;d/=r;
 float a=dot(d,d),t0=-dot(o,d)/a;
 vec3 nearest=o+t0*d;float k=1.-dot(nearest,nearest);
 if(k<=0.)return 0.;
 float hw=sqrt(k/a),lo=max(-hw,-t0),hi=min(hw,endpoint-t0);
 if(hi<=lo)return 0.;
 float envelope=smoothstep(0.,.085,age)*(1.-smoothstep(.38,1.,age))*(.82+.27*st);
 return envelope*max(0.,I(hi,k,a)-I(lo,k,a));
}
void fragment(){
 vec2 xy=SCREEN_UV*2.-1.;vec4 n=INV_PROJECTION_MATRIX*vec4(xy,1.,1.);
 vec3 world_eye=INV_VIEW_MATRIX[3].xyz;vec3 wd=normalize((INV_VIEW_MATRIX*vec4(n.xyz/n.w,0.)).xyz);
 vec3 o=(world_to_proxy*vec4(world_eye,1.)).xyz+CENTER;
 vec3 d=(world_to_proxy*vec4(wd,0.)).xyz;
 float raw=textureLod(opaque_depth,SCREEN_UV,0.).r;
 float endpoint=100000.;
 if(raw>.0000001){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
 float z=raw*2.-1.;
#else
 float z=raw;
#endif
 vec4 w=INV_PROJECTION_MATRIX*vec4(xy,z,1.);endpoint=length(w.xyz/w.w);}
 float phase=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float total=0.;
 for(int j=0;j<5;j++){total+=wisp(o,d,endpoint,fract(phase+BIRTH[j]),STYLE[j]);}
 float a=min(opacity_cap,1.-exp(-density*total))*(1.-smoothstep(fade_m.x,fade_m.y,distance(world_eye,proxy_world)));
 if(a<.00001)discard;ALBEDO=veil_source_linear;ALPHA=a;
}
