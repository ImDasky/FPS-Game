shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D original_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D original_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D original_rough:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D original_ao:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 localp;
varying vec3 localn;
void vertex(){localp=VERTEX;localn=NORMAL;}
void fragment(){
 float role=UV.x<.33?0.:(UV.x<.68?1.:2.);float lo=role<.5?.025:(role<1.5?.365:.705);vec2 q=vec2((UV.x-lo)/.27,UV.y);
 // Face source coordinates match actual licensed height sample, registered in world meters. Fracture and underside are authored analogous concrete, not actual broken-item scans.
 vec2 src=localp.xz/1.4+vec2(.31,.24);
 vec2 sx=vec2(localp.z,-localp.y)/1.4+vec2(.21,.52);vec2 sz=vec2(localp.x,-localp.y)/1.4+vec2(.21,.52);
 float wx=abs(localn.x)/(abs(localn.x)+abs(localn.z)+.00001);
 vec3 c=texture(original_color,src).rgb;float rr=texture(original_rough,src).r;float aa=texture(original_ao,src).r;vec3 n=texture(original_normal,src).rgb;
 if(role>1.5){c=mix(texture(original_color,sz).rgb,texture(original_color,sx).rgb,wx);rr=mix(texture(original_rough,sz).r,texture(original_rough,sx).r,wx);aa=mix(texture(original_ao,sz).r,texture(original_ao,sx).r,wx);n=mix(texture(original_normal,sz).rgb,texture(original_normal,sx).rgb,wx);}
 float cap=smoothstep(.0372,.0408,localp.y);vec3 cast_pigment=vec3(.82,.58,.21);vec3 worn_pigment=vec3(.90,.77,.46);
 vec3 pigment=mix(cast_pigment,worn_pigment,.46*cap);if(role>.5)pigment=role<1.5?vec3(.88,.84,.73):vec3(.97,.91,.79);
 ALBEDO=c*pigment;ROUGHNESS=clamp(rr*.76+.19+.06*(1.-cap),.48,.96);METALLIC=0.;SPECULAR=.31;
 AO=aa;NORMAL_MAP=n;NORMAL_MAP_DEPTH=role<.5?.38:.38;
}
