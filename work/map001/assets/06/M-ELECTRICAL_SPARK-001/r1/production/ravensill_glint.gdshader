shader_type spatial;
// Local nonphysical ornamental glint art; no light emission into scene, circuits or other systems.
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 art_rgb=vec3(1.0,.87,.66);
uniform float art_alpha=0.;
void fragment(){
 if(art_alpha<.001)discard;
 ALBEDO=art_rgb;
 ALPHA=art_alpha;
}
