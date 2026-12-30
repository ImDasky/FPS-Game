shader_type spatial;
render_mode blend_mix, cull_back, depth_draw_never, shadows_disabled;
uniform sampler2D plaster_base:source_color,filter_linear_mipmap;
uniform sampler2D plaster_rough:filter_linear_mipmap;
uniform sampler2D plaster_normal:hint_normal,filter_linear_mipmap;
uniform vec3 art_rgb=vec3(.91,.90,.86);
uniform float art_alpha=0.;
void fragment(){
 if(art_alpha<.001)discard;
 vec3 underside=mix(vec3(1.),vec3(.60,.56,.51),step(.50,UV.x));
 ALBEDO=texture(plaster_base,UV).rgb*art_rgb*underside;
 ROUGHNESS=clamp(texture(plaster_rough,UV).r,.64,1.);
 METALLIC=0.;
 NORMAL_MAP=texture(plaster_normal,UV).rgb;
 NORMAL_MAP_DEPTH=.18;
 ALPHA=art_alpha;
}
