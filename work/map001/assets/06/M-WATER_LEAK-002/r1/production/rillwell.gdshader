shader_type spatial;
render_mode blend_mix,depth_draw_never,cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D mineral_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D mineral_roughness:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D mineral_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D mineral_ao:filter_linear_mipmap_anisotropic,repeat_enable;
uniform float cycle_s:hint_range(4.,24.)=8.4;
uniform float phase_bias:hint_range(0.,1.)=0.;
uniform float hold_phase:hint_range(-1.,1.)=-1.;
uniform float intensity:hint_range(0.,1.)=1.;
uniform float length_m=.25607212;
varying float f_s;
varying float q_w;
varying float travel;
varying float life;
float body_phase(float p){
 return -.145+.175*smoothstep(.010,.220,p)+.605*smoothstep(.170,.575,p)+.063*smoothstep(.535,.65,p)+.495*smoothstep(.628,.847,p);
}
float pulse_at(float s,float front){
 float k=(s-front)/(s>front?.048:.102);
 return exp(-k*k);
}
float centre(float f){return .13*sin(f*5.3-.4);}
float wet_mound(float f,float q,float front){
 float w=.19+.12*pulse_at(f,front);
 float cross_q=(q-centre(f))/w;
 return .0008*pow(max(0.,1.-cross_q*cross_q),1.45)*pulse_at(f,front);
}
float rest_layer(float f,float q){
 float w=.21+.09*exp(-pow((f-.60)/.12,2.));
 float cross_q=(q-centre(f))/w;
 return .00008+.00011*pow(1.-q*q,2.)+.00021*pow(max(0.,1.-cross_q*cross_q),1.55);
}
void vertex(){
 f_s=UV2.x; q_w=UV2.y*2.-1.;
 float p=hold_phase<0.?fract(TIME/cycle_s+phase_bias):clamp(hold_phase,0.,1.);
 travel=body_phase(p); life=smoothstep(.015,.14,p)*(1.-smoothstep(.86,.99,p))*intensity;
 vec3 n=normalize(NORMAL),across=normalize(vec3(1.,0.,0.)-n*n.x);
 vec3 down=normalize(cross(across,n));
 VERTEX+=n*wet_mound(f_s,q_w,travel)*life;
 float eps=.01;
 float dl=((rest_layer(f_s,q_w+eps)-rest_layer(f_s,q_w-eps))+(wet_mound(f_s,q_w+eps,travel)-wet_mound(f_s,q_w-eps,travel))*life)/(.02*max(.0008,COLOR.r*.025));
 float ds=(wet_mound(f_s+eps,q_w,travel)-wet_mound(f_s-eps,q_w,travel))*life/(.02*length_m);
 NORMAL=normalize(n-across*dl-down*ds);
}
void fragment(){
 float f=f_s,q=q_w,flow=pulse_at(f,travel)*life;
 float crest=exp(-pow((q-centre(f))/.31,2.));
 float soft=(1.-smoothstep(.58,1.,abs(q)));
 float t_rim=smoothstep(0.,.016,f)*(1.-smoothstep(.985,1.,f));
 float moisture=(.39+.47*crest+.14*flow)*soft;
 vec3 stone=texture(mineral_color,UV).rgb;
 float r=texture(mineral_roughness,UV).r;
 ALBEDO=stone*mix(1.,.65,moisture);
 METALLIC=0.;SPECULAR=mix(.5,.255,moisture);
 ROUGHNESS=mix(r,.065,moisture);
 AO=texture(mineral_ao,UV).r;
 NORMAL_MAP=texture(mineral_normal,UV).rgb;NORMAL_MAP_DEPTH=mix(1.,.12,moisture);
 float fade=1.-smoothstep(3.3,5.4,length(VERTEX));
 ALPHA=soft*t_rim*fade*intensity;
}
