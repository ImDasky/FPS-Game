shader_type spatial;
render_mode blend_mix, depth_prepass_alpha, cull_back, diffuse_burley, specular_schlick_ggx;
uniform vec4 tint_face : source_color;
uniform vec4 tint_edge : source_color;
uniform float extinction : hint_range(0.03,0.40);
uniform sampler2D surface_data : hint_default_white, repeat_disable, filter_linear_mipmap_anisotropic;
uniform sampler2D micro_normal : hint_normal, repeat_disable, filter_linear_mipmap_anisotropic;
void fragment(){
 vec3 response=texture(surface_data,UV).rgb;
 float nv=clamp(dot(normalize(NORMAL),normalize(VIEW)),0.0,1.0);
 float fr=0.042+0.958*pow(1.0-nv,5.0);
 float edge=response.b;
 ALBEDO=mix(tint_face.rgb,tint_edge.rgb,edge*0.81+0.13*(1.0-nv));
 ROUGHNESS=clamp(response.r,0.055,0.49); METALLIC=0.0; SPECULAR=0.55;
 NORMAL_MAP=texture(micro_normal,UV).rgb; NORMAL_MAP_DEPTH=0.7;
 ALPHA=clamp(extinction+edge*(0.11+extinction*0.35)+fr*0.61+response.g*0.11,0.065,0.88);
}
