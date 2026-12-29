shader_type spatial;
render_mode unshaded, blend_mix, cull_back, depth_draw_never, shadows_disabled, fog_disabled;
uniform vec3 mote_color_linear=vec3(0.92,0.35,0.055);
uniform float mote_opacity=0.0;
uniform float overall_strength:hint_range(0.0,1.0)=1.0;
void fragment(){
 float a=mote_opacity*overall_strength;
 if(a<.001)discard;
 ALBEDO=mote_color_linear;
 ALPHA=a;
}
