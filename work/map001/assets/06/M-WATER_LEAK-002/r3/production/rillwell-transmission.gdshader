shader_type spatial;
render_mode blend_mix,depth_draw_never,cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D already_lit_stone:hint_screen_texture,repeat_disable,filter_linear;
uniform float cycle_s:hint_range(4.,24.)=8.4;
uniform float phase_bias:hint_range(0.,1.)=0.;
uniform float hold_phase:hint_range(-1.,1.)=-1.;
uniform float intensity:hint_range(0.,1.)=1.;
varying float wet;
varying float lens_thickness;
varying vec3 receiving_normal_view;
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
 // Explicit optical separation: transmitted stone is already lit. Do not Lambert-shade it again using the curved water normal.
 lens_thickness=th;receiving_normal_view=normalize(MODELVIEW_NORMAL_MATRIX*base);
 wet=smoothstep(.08,.60,fill)*intensity;
}
void fragment(){
 float fade=1.-smoothstep(1.45,2.30,length(VERTEX));
 vec3 toward=normalize(VIEW);vec3 bn=normalize(receiving_normal_view);vec3 sn=normalize(NORMAL);vec3 incoming=-toward;
 vec3 transmitted=refract(incoming,sn,1./1.333);
 vec3 through=transmitted*lens_thickness/max(.18,-dot(transmitted,bn));
 vec3 straight=incoming*lens_thickness/max(.18,-dot(incoming,bn));
 vec3 offset=through-straight;
 // Project only the small local refractive difference using native per-screen derivatives. This avoids hard-coding API Y orientation.
 vec3 dx=dFdx(VERTEX);vec3 dy=dFdy(VERTEX);
 float aa=dot(dx,dx);float ab=dot(dx,dy);float bb=dot(dy,dy);
 float det=max(aa*bb-ab*ab,1e-18);
 vec2 pp=vec2((dot(offset,dx)*bb-dot(offset,dy)*ab)/det,(dot(offset,dy)*aa-dot(offset,dx)*ab)/det);
 pp=clamp(pp,vec2(-6.),vec2(6.));
 vec2 shift=dFdx(SCREEN_UV)*pp.x+dFdy(SCREEN_UV)*pp.y;
 vec3 backdrop=textureLod(already_lit_stone,clamp(SCREEN_UV+shift,vec2(.001),vec2(.999)),0.).rgb;
 float fr=.02037+.97963*pow(1.-clamp(dot(toward,sn),0.,1.),5.);
 ALBEDO=vec3(0.);EMISSION=backdrop*(1.-fr)*vec3(.996,.999,1.);
 // EMISSION here carries existing scene radiance; it is not a light, painted glint, or animated brightness. Real reflection comes from native PBR specular.
 ROUGHNESS=.032;METALLIC=0.;SPECULAR=.255;ALPHA=wet*fade;
}
