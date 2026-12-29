shader_type spatial;
render_mode unshaded, blend_mul, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
uniform bool pavement=false;
uniform float strength : hint_range(0.0,1.0)=0.65;
uniform vec3 diffuse_transmittance=vec3(0.58,0.65,0.68);
uniform vec2 fade_m=vec2(10.0,24.0);
varying vec3 original_local_m;
varying flat vec3 pivot_world;
void vertex(){original_local_m=VERTEX;pivot_world=MODEL_MATRIX[3].xyz;}
float wet_width(float s){
 return 0.027+0.153*(1.0-smoothstep(0.0,1.22,s));
}
float wet_mask(vec3 q){
 float t=pavement?clamp(-q.x,0.0,0.75):max(0.0,q.y);
 float center=pavement?(0.035*sin(7.0*t)*smoothstep(0.0,0.1,t)):0.035*sin(4.2*t)*smoothstep(0.0,0.14,t);
 float wid=pavement?0.18+0.069*sin(4.18*t)*smoothstep(0.0,0.25,t):wet_width(t);
 float irregular=1.0+(0.10*sin(28.0*t+0.4)+0.045*cos(67.0*t))*smoothstep(0.0,0.10,t);
 float transverse=abs(q.z-center)/(wid*irregular);
 float coverage=1.0-smoothstep(0.60,1.0,transverse);
 float length_fade=pavement?(1.0-smoothstep(0.34,0.74,t)):(1.0-smoothstep(0.93,1.27,t));
 float striation=1.0-0.12*sin(44.0*q.z+0.9*sin(12.0*t))*sin(44.0*q.z+0.9*sin(12.0*t))*smoothstep(0.0,0.12,t);
 return coverage*length_fade*striation;
}
void fragment(){
 float fade=1.0-smoothstep(fade_m.x,fade_m.y,distance(INV_VIEW_MATRIX[3].xyz,pivot_world));
 float a=wet_mask(original_local_m)*strength*fade;
 if(a<0.001){discard;}
 ALBEDO=mix(vec3(1.0),diffuse_transmittance,a);
 ALPHA=1.0;
}
