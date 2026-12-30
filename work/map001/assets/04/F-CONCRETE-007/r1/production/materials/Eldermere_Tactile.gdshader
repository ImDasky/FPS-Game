shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D original_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D original_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D original_rough:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D original_ao:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 localp;
void vertex(){localp=VERTEX;}
void fragment(){
 float role=UV.x<.33?0.:(UV.x<.68?1.:2.);float lo=role<.5?.025:(role<1.5?.365:.705);vec2 q=vec2((UV.x-lo)/.27,UV.y);
 // Face source coordinates match actual licensed height sample, registered in world meters. Fracture and underside are authored analogous concrete, not actual broken-item scans.
 vec2 src=localp.xz/1.4+vec2(.31,.24);if(role>1.5)src=vec2(.21,.52)+q*vec2(.33,.047);
 vec3 c=texture(original_color,src).rgb;float rr=texture(original_rough,src).r;float aa=texture(original_ao,src).r;
 float cap=smoothstep(.0372,.0408,localp.y);vec3 cast_pigment=vec3(.97,.79,.42);vec3 worn_pigment=vec3(.95,.85,.63);
 vec3 pigment=mix(cast_pigment,worn_pigment,.46*cap);if(role>.5)pigment=role<1.5?vec3(.88,.84,.73):vec3(.97,.91,.79);
 ALBEDO=c*pigment;ROUGHNESS=clamp(rr*.76+.19+.06*(1.-cap),.48,.96);METALLIC=0.;SPECULAR=.31;
 AO=aa;NORMAL_MAP=texture(original_normal,src).rgb;NORMAL_MAP_DEPTH=role<.5?.38:.52;
}
