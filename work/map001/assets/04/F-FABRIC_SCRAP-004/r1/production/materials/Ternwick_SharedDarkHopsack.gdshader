shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D weave_color : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D weave_rough : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D weave_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D floor_dust : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 local_p;
void vertex(){local_p=VERTEX;}
void fragment(){
 vec2 uv=UV*vec2(180./66.,130./66.);
 vec3 c=texture(weave_color,uv).rgb;
 float r=texture(weave_rough,uv).r;
 float contact=1.-smoothstep(.0006,.0048,local_p.y);
 vec3 dust=texture(floor_dust,local_p.xz/1.4).rgb;
 ALBEDO=mix(c,mix(dust,vec3(.09,.13,.12),.55),.19*contact);
 ROUGHNESS=clamp(r+.035*contact,.66,.94);METALLIC=0.;
 NORMAL_MAP=texture(weave_normal,uv).rgb;NORMAL_MAP_DEPTH=.55;
 SPECULAR=.28;RIM=.08;RIM_TINT=.62;
}
