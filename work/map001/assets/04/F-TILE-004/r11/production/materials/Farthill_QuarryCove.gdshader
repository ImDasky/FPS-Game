shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D original_color: source_color,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D original_arm: filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D original_normal: hint_normal,filter_linear_mipmap_anisotropic,repeat_disable;
void fragment(){
 float role=UV.x<.33?0.:(UV.x<.68?1.:2.);
 float left=role<.5?.025:(role<1.5?.365:.705);
 vec2 q=vec2(clamp((UV.x-left)/.27,0.,1.),clamp(UV.y,0.,1.));
 vec2 photo=(vec2(625.5,995.5)+vec2(164.,164.)*q)/2048.;
 float fractured=step(.245,q.x);
 vec3 scanned=texture(original_color,photo).rgb;
 vec3 arm=texture(original_arm,photo).rgb;
 // Only the ceramic walking face uses the actual registered photographed surface verbatim. Interior and fractured skin are explicit authored analogous material interpretations.
 ALBEDO=role<.5?scanned:(role<1.5?mix(scanned,vec3(.24,.097,.048),.46):mix(mix(scanned,vec3(.12,.041,.018),.20),scanned,1.-fractured));
 ROUGHNESS=role<.5?clamp(arm.g,.35,.91):(role<1.5?.83+.13*arm.g:.68+.25*arm.g);
 METALLIC=0.;SPECULAR=.34;
 AO=mix(1.,arm.r,role<.5?.64:.21);
 NORMAL_MAP=texture(original_normal,photo).rgb;NORMAL_MAP_DEPTH=role<.5?.41:(role<1.5?.22:.34);
}
