shader_type spatial;
render_mode skip_vertex_transform,blend_mix,depth_draw_never,cull_disabled,diffuse_burley,specular_disabled;
uniform float intensity:hint_range(0.,1.)=.64;
uniform float cycle_s:hint_range(5.,16.)=8.7;
uniform float phase_bias:hint_range(0.,1.)=0.;
uniform float hold_phase:hint_range(-1.,1.)=-1.;
uniform float motion_scale:hint_range(0.,1.)=1.;
varying float life;
varying float speck_kind;
void vertex(){
 // 54 actual source-registered dust clusters in the floor boundary layer, not screen-space floating noise.
 float t=hold_phase<0.?TIME/cycle_s+phase_bias:clamp(hold_phase,0.,1.)+phase_bias;
 float p=fract(UV2.x+t*mix(.82,1.17,COLOR.r));
 float style=COLOR.r;
 float loft=mix(.028,.165,UV2.y);
 float swell=4.*p*(1.-p);
 float swirl=sin(6.283185*p+style*2.4);
 float angle=6.283185*style;
 vec3 wind=vec3(cos(angle)*(.036+.034*style)+.021*swirl,0.,sin(angle)*(.029+.029*style));
 wind*=swell;
 wind.y=loft*swell*(.94+.06*cos(p*6.283185+angle));
 vec3 original_offset=vec3((UV.x-.5)*.01,(.5-UV.y)*.01,0.);
 vec3 local_center=VERTEX-original_offset;
 vec3 world_center=(MODEL_MATRIX*vec4(local_center+wind*motion_scale,1.)).xyz;
 // Explicit view-space quad, physical dimensions in metres. The real authored source centers remain independent.
 VERTEX=(VIEW_MATRIX*vec4(world_center,1.)).xyz + original_offset*mix(.15,.46,COLOR.g);
 NORMAL=vec3(0.,0.,1.);
 float born=smoothstep(.045,.20,p);float settles=1.-smoothstep(.65,.93,p);
 life=born*settles*intensity*motion_scale;
 speck_kind=style;
}
void fragment(){
 vec2 c=UV*2.-1.;
 // Restrained asymmetric air-scatter silhouette: no random bright core or emissive pixel.
 c.x*=mix(.94,1.20,speck_kind);
 c.y*=mix(1.08,.83,speck_kind);
 c.x+=.10*c.y*smoothstep(-.7,.65,c.y);
 float r=dot(c,c);
 float fuzzy=pow(max(0.,1.-r),2.15);
 float d=length(VERTEX);
 float fade=1.-smoothstep(1.6,3.0,d);
 ALBEDO=mix(vec3(.34,.31,.27),vec3(.57,.52,.44),speck_kind);
 ROUGHNESS=1.;METALLIC=0.;SPECULAR=0.;
 ALPHA=.46*fuzzy*life*fade;
}
