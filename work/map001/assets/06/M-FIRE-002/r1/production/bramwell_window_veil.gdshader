shader_type spatial;
// Nonphysical distant decorative art. No emitted light, heat, combustion, particles or damage.
render_mode unshaded, shadows_disabled, fog_disabled, cull_disabled, depth_draw_never, blend_mix;
uniform vec3 shade_cool=vec3(.070,.098,.105);
uniform vec3 shade_neutral=vec3(.285,.244,.182);
uniform float effect_strength=1.0;
uniform float opacity_cap=.60;
uniform float role=0.;
uniform float period=7.;
uniform float manual_phase=-1.;
uniform vec4 fade_m=vec4(16.,24.,58.,74.);
varying vec3 world_position;
void vertex(){world_position=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){
 float t=manual_phase<0.?fract(TIME/period):fract(manual_phase);
 float w=6.28318530718*t;
 float y=1.-UV.y;float x=UV.x;
 float role_phase=role*2.43;
 float axis=.49+.089*sin(w+role_phase)+.043*sin(3.*w+role_phase)+.078*sin(2.7*y+.56*sin(w)+role_phase);
 float width=.43+.029*cos(2.*w+role_phase)+.028*sin(4.2*y+role_phase);
 float feather=1.-smoothstep(.25,1.,abs(x-axis)/width);
 float base=smoothstep(.01,.16,y);
 float top=1.-smoothstep(.67+.037*sin(2.*w+role_phase),.96,y);
 float border=smoothstep(.024,.11,x)*(1.-smoothstep(.89,.976,x))*smoothstep(.018,.10,y)*(1.-smoothstep(.90,.982,y));
 float softform=feather*base*top*border;
 float pulse=.68+.15*sin(2.*w+.41+role_phase)+.10*sin(5.*w+role_phase)+.065*cos(7.*w-.33+role_phase);
 float core=clamp((1.-smoothstep(.08,.73,abs(x-axis)/width))*(1.-smoothstep(.28,.83,y)),0.,1.);
 float subtle=1.-.35*role;
 vec3 tone=mix(shade_cool,shade_neutral,core*(1.-.58*role));
 float distance_m=distance(INV_VIEW_MATRIX[3].xyz,world_position);
 float range_factor=smoothstep(fade_m.x,fade_m.y,distance_m)*(1.-smoothstep(fade_m.z,fade_m.w,distance_m));
 ALPHA=min(opacity_cap,max(0.,effect_strength*softform*pulse*subtle))*range_factor;
 if(ALPHA<.00001)discard;
 ALBEDO=tone;
}
