shader_type spatial;
// Local purely decorative art tint and softly attenuated geometric edges.
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 art_rgb=vec3(.72,.80,.84);
uniform float art_alpha=0.;
void fragment(){
 float edge=1.-smoothstep(.48,1.04,length((UV-vec2(.5))*2.));
 float a=art_alpha*edge;
 if(a<.001)discard;
 float tone=.86+.14*abs(NORMAL.z);
 ALBEDO=art_rgb*tone;
 ALPHA=a;
}
