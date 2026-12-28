shader_type spatial;
render_mode blend_mix,depth_draw_never,cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D mineral_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform float cycle_s:hint_range(4.,24.)=8.4;
uniform float phase_bias:hint_range(0.,1.)=0.;
uniform float hold_phase:hint_range(-1.,1.)=-1.;
uniform float intensity:hint_range(0.,1.)=1.;
varying float wet;
varying vec2 uv_offset;
// Real cap fills, dwells at the pre-existing chip, then drains along the R1 film. No artificial bright pixels.
void vertex(){
 float p=hold_phase<0.?fract(TIME/cycle_s+phase_bias):clamp(hold_phase,0.,1.);
 float fill=(.045+.955*smoothstep(.395,.646,p)*(1.-smoothstep(.705,.843,p)))*intensity;
 vec3 base=normalize(COLOR.rgb*2.-1.);vec3 cap=normalize(NORMAL);
 float th=UV2.x*fill;float f=UV2.y;float q=COLOR.a*2.-1.;
 // Same animated parent crest at the contact; the cap grows on the film surface, not in midair.
 float fr=-.145+.175*smoothstep(.010,.220,p)+.605*smoothstep(.170,.575,p)+.063*smoothstep(.535,.65,p)+.495*smoothstep(.628,.847,p);
 float k=(f-fr)/(f>fr?.048:.102);float pu=exp(-k*k);
 float parent=.0008*pow(max(0.,1.-pow((q-.13*sin(5.3*f-.4))/(.19+.12*pu),2.)),1.45)*pu*smoothstep(.015,.14,p)*(1.-smoothstep(.86,.99,p))*intensity;
 VERTEX+=base*(UV2.x*(fill-1.)+parent);
 vec3 surface=normalize(mix(base,cap,max(.018,fill)));NORMAL=surface;
 // Thin optical transfer of underlying original stone. Near-vertical chart turns from X/Z to X/-Y.
 // 1.4 m per concrete repeat, water IOR 1.333. Signed offset occurs on the existing original map only.
 vec3 drift=(surface-base)*th*.25;
 uv_offset=vec2(drift.x,abs(base.y)>=abs(base.z)?drift.z:-drift.y)/1.4;
 wet=smoothstep(.08,.60,fill)*intensity;
}
void fragment(){
 float fade=1.-smoothstep(2.1,3.9,length(VERTEX));
 vec3 stone=texture(mineral_color,UV+uv_offset).rgb;
 // Closed liquid curvature reflects the actual environment, no painted glints, no global screen-copy pass.
 ALBEDO=stone*.72;ROUGHNESS=.032;METALLIC=0.;SPECULAR=.255;
 ALPHA=wet*fade;
}
