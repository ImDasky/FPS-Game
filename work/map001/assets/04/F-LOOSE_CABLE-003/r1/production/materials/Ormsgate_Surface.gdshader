shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D graphite : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D micro_skin : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D mould_rough : filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D floor_dust : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 localp;
void vertex(){localp=VERTEX;}
void fragment(){
 float ridge=pow(.5+.5*cos(6.2831853*20.*UV.x+.09*sin(15.*UV.x)),1.35);
 float ground=(1.-smoothstep(.001,.011,localp.y));
 float pocket=(.55+.45*cos(6.2831853*20.*UV.x));
 float especially_exposed=smoothstep(.3,.9,UV.x)*(1.-smoothstep(.93,1.,UV.x));
 float dust_weight=ground*(.14+.12*(1.-pocket))+.028*(1.-ridge)*especially_exposed;
 vec3 skin=texture(graphite,UV*vec2(3.,1.)).rgb;
 vec3 mineral=texture(floor_dust,localp.xz/1.4+vec2(.2,.1)).rgb;
 ALBEDO=mix(skin,mineral,clamp(dust_weight,.0,.34));
 ROUGHNESS=clamp(.39+.26*texture(mould_rough,UV*vec2(4.,2.)).r+.20*ground+.085*(1.-ridge)-.055*ridge,.35,.84);
 METALLIC=0.;SPECULAR=.37;
 NORMAL_MAP=texture(micro_skin,UV*vec2(5.7,1.5)).rgb;NORMAL_MAP_DEPTH=.18;
}
