shader_type spatial;
// Nonphysical local visual-only art. No actual thermal/fire/light mechanism.
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 art_rgb=vec3(.88,.49,.2);
uniform float art_alpha=0.;
void fragment(){
 if(art_alpha<.001)discard;
 // Warm matte ornamental facet contrast, no scene light contribution.
 float shade=.86+.14*abs(NORMAL.z);
 ALBEDO=art_rgb*shade;
 ALPHA=art_alpha;
}
