shader_type spatial;
// Art-only source response, not a physical wind or illumination system.
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform float piece_opacity=0.;
uniform vec3 instance_tint=vec3(1.);
uniform sampler2D albedo_map:source_color,repeat_disable,filter_linear_mipmap;
uniform sampler2D roughness_map:repeat_disable,filter_linear_mipmap;
void fragment(){
 if(piece_opacity<.001)discard;
 vec3 wn=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
 float rough=texture(roughness_map,UV).r;
 float nd=max(0.,dot(wn,normalize(vec3(-.30,.84,.46))));
 float tone=.70+(.24+.06*(1.-rough))*nd;
 ALBEDO=COLOR.rgb*texture(albedo_map,UV).rgb*instance_tint*tone;
 ROUGHNESS=rough;
 ALPHA=piece_opacity;
}
