shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled, cull_front, depth_draw_never, depth_test_disabled, blend_mix;
uniform sampler2D opaque_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform float extinction : hint_range(0.0,1.2)=0.90;
uniform float opacity_cap : hint_range(0.0,0.40)=0.30;
uniform vec2 fade_distances=vec2(18.0,34.0);
uniform float manual_phase=-1.0;
uniform float period_s=7.5;
uniform vec4 airlight_tone : source_color = vec4(0.40,0.415,0.43,1.0);
varying flat mat4 world_to_box;
varying flat vec3 center_world;
const vec3 PROXY_CENTER=vec3(0.48,1.18,-0.12);
const float BIRTH[9]=float[9](0.0,0.108,0.224,0.328,0.453,0.554,0.663,0.789,0.889);
const float STYLE[9]=float[9](0.22,0.78,0.43,0.09,0.62,0.31,0.92,0.53,0.14);
void vertex(){world_to_box=inverse(MODEL_MATRIX);center_world=MODEL_MATRIX[3].xyz;}
float antideriv(float d,float k,float a){float q=d*d;return d*(k*k-(2.0/3.0)*k*a*q+0.2*a*a*q*q);}
float parcel(vec3 origin,vec3 ray,float opaque_end,float s,float st){
    float wave=6.28318530718*(0.76*s+st);
    vec3 cen=vec3(0.83*s*s+0.095*sin(wave)*smoothstep(0.0,0.5,s),
        2.40*s, -0.19*s+0.14*sin(wave+0.73)*smoothstep(0.0,0.43,s));
    vec3 radii=vec3(0.115+(0.32+0.09*st)*s,0.21+(0.23-0.06*st)*s,0.105+(0.25+0.06*st)*s);
    vec3 o=origin-cen;
    vec2 lean=vec2(0.05+0.42*s,-0.07+0.14*sin(wave));
    o.xz-=lean*o.y;ray.xz-=lean*ray.y;
    o/=radii;ray/=radii;
    float a=dot(ray,ray), t0=-dot(o,ray)/a;
    vec3 closest=o+t0*ray;float k=1.0-dot(closest,closest);
    if(k<=0.0){return 0.0;}
    float halfwidth=sqrt(k/a);
    float lo=max(-halfwidth,-t0),hi=min(halfwidth,opaque_end-t0);
    if(hi<=lo){return 0.0;}
    float weight=smoothstep(0.0,0.085,s)*(1.0-smoothstep(0.49,1.0,s))*(0.86+0.24*st)/(1.0+0.7*s);
    return max(0.0,antideriv(hi,k,a)-antideriv(lo,k,a))*weight;
}
void fragment(){
    vec2 xy=SCREEN_UV*2.0-1.0;vec4 nh=INV_PROJECTION_MATRIX*vec4(xy,1.0,1.0);
    vec3 eye=INV_VIEW_MATRIX[3].xyz;vec3 wr=normalize((INV_VIEW_MATRIX*vec4(nh.xyz/nh.w,0.0)).xyz);
    vec3 o=(world_to_box*vec4(eye,1.0)).xyz+PROXY_CENTER;
    vec3 dir=(world_to_box*vec4(wr,0.0)).xyz;
    float zraw=textureLod(opaque_depth,SCREEN_UV,0.0).r;
    float endpoint=100000.0;
    if(zraw>0.0000001){
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
        float ndepth=zraw*2.0-1.0;
#else
        float ndepth=zraw;
#endif
        vec4 h=INV_PROJECTION_MATRIX*vec4(xy,ndepth,1.0);endpoint=length(h.xyz/h.w);
    }
    float t=manual_phase<0.0?fract(TIME/period_s):fract(manual_phase);
    float optical=0.0;
    for(int i=0;i<9;i++){optical+=parcel(o,dir,endpoint,fract(t+BIRTH[i]),STYLE[i]);}
    float g=1.0-smoothstep(fade_distances.x,fade_distances.y,distance(eye,center_world));
    float opacity=min(opacity_cap,1.0-exp(-extinction*optical))*g;
    if(opacity<0.00001){discard;} ALBEDO=airlight_tone.rgb;ALPHA=opacity;
}
