shader_type spatial;
// Nonphysical camera-art shading using actual folded native facet normals.
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform float piece_opacity=0.;
uniform vec3 instance_tint=vec3(1.);
void fragment(){
 if(piece_opacity<.001)discard;
 vec3 wn=normalize((INV_VIEW_MATRIX*vec4(NORMAL,0.)).xyz);
 float tone=.79+.21*max(0.,dot(wn,normalize(vec3(-.30,.84,.46))));
 ALBEDO=COLOR.rgb*instance_tint*tone;
 ALPHA=piece_opacity;
}
