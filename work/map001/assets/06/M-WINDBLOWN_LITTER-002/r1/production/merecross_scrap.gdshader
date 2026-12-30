shader_type spatial;
// Decorative material only; no actual physical interaction, wind, electrical or gameplay model.
render_mode blend_mix, depth_prepass_alpha, cull_back, specular_schlick_ggx;
uniform sampler2D paper_albedo:source_color,repeat_disable,filter_linear_mipmap;
uniform sampler2D paper_roughness:repeat_disable,filter_linear_mipmap;
uniform float piece_opacity=0.;
void fragment(){
 if(piece_opacity<.001)discard;
 ALBEDO=texture(paper_albedo,UV).rgb;
 ROUGHNESS=texture(paper_roughness,UV).r;
 METALLIC=0.;
 SPECULAR=.25;
 ALPHA=piece_opacity;
}
