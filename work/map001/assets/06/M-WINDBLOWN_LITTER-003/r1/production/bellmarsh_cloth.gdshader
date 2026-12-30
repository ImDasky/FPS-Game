shader_type spatial;
// Pure decorative local visual material. No physical cloth dynamics, lighting source or game effect.
render_mode blend_mix,depth_prepass_alpha,cull_back,specular_schlick_ggx;
uniform sampler2D cloth_albedo:source_color,repeat_disable,filter_linear_mipmap;
uniform sampler2D cloth_roughness:repeat_disable,filter_linear_mipmap;
uniform float piece_opacity=0.;
void fragment(){
 if(piece_opacity<.001)discard;
 ALBEDO=texture(cloth_albedo,UV).rgb;
 ROUGHNESS=texture(cloth_roughness,UV).r;
 METALLIC=0.;
 SPECULAR=.22;
 ALPHA=piece_opacity;
}
