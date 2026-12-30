shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D linen_color : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D linen_roughness : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D linen_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D linen_ao : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D floor_dust : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 local_p;
void vertex(){local_p=VERTEX;}
void fragment(){
 vec3 c=texture(linen_color,UV).rgb;
 float rough=texture(linen_roughness,UV).r;
 float contact=1.-smoothstep(.0007,.0045,local_p.y);
 vec3 dust=texture(floor_dust,local_p.xz/1.4).rgb;
 ALBEDO=mix(c,mix(dust,vec3(.16,.19,.20),.35),.12*contact);
 METALLIC=0.;ROUGHNESS=clamp(.60+.35*rough+.045*contact,.64,.97);
 NORMAL_MAP=texture(linen_normal,UV).rgb;NORMAL_MAP_DEPTH=.52;
 AO=texture(linen_ao,UV).r;AO_LIGHT_AFFECT=.33;
 SPECULAR=.30;RIM=.12;RIM_TINT=.65;
}
