shader_type spatial;
render_mode blend_mix,depth_prepass_alpha,cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D skin_micro : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D mould_lay : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D floor_dust : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D actual_dent_contact : filter_linear_mipmap,repeat_disable;
varying vec3 local_p;
void vertex(){local_p=VERTEX;}
void fragment(){
 vec3 shape=texture(actual_dent_contact,UV).rgb;
 float contact=shape.g*(1.0-smoothstep(.002,.018,local_p.y));
 float grit=shape.b;
 float base_rough=texture(mould_lay,UV*vec2(5.4,6.8)).r;
 vec3 dust=texture(floor_dust,local_p.xz/1.4).rgb;
 float f=pow(1.0-clamp(abs(dot(normalize(NORMAL),normalize(VIEW))),0.,1.),3.1);
 float band=smoothstep(.898,.912,UV.x)*(1.-smoothstep(.936,.946,UV.x));
 // Empty translucent pale mineral-blue polymer look. Distinct native alpha approximation, not physical transmissive raytrace.
 vec3 clear_pig=vec3(.89,.95,.92);
 ALBEDO=mix(clear_pig,vec3(.36,.59,.56),.13*grit);
 ALBEDO=mix(ALBEDO,dust,.14*contact);
 ALBEDO=mix(ALBEDO,vec3(.12,.36,.39),band*.36);
 ROUGHNESS=clamp(.068+.115*base_rough+.155*grit+.16*contact,.105,.49);
 METALLIC=0.0;SPECULAR=.54;
 NORMAL_MAP=texture(skin_micro,UV*vec2(7.3,9.2)).rgb;
 NORMAL_MAP_DEPTH=.065;
 ALPHA=clamp(.045+.41*f+.12*grit+.19*contact+.28*band,.045,.75);
}
