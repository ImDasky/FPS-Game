shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
// Existing actual shared polymer pigment/skin and existing tool-lay response, not a bag photoscan.
// Contact dust samples original existing licensed Concrete040 color only, bound to real geometric floor contact.
uniform sampler2D pigment : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D skin_micro : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D laid_roughness : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D floor_dust : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D actual_fold_contact : repeat_disable, filter_linear_mipmap_anisotropic;
varying vec3 local_p;
void vertex(){ local_p=VERTEX; }
void fragment(){
 vec3 shape=texture(actual_fold_contact,UV).rgb;
 vec3 base=texture(pigment,UV*vec2(6.5,11.5)).rgb;
 float lay=texture(laid_roughness,UV*vec2(7.2,12.)).r;
 vec3 ground=texture(floor_dust,local_p.xz/1.4).rgb;
 float contact=shape.g*(1.-smoothstep(.004,.052,local_p.y));
 // Quiet contact-worn graphite, slightly drier at actual bottom; no painted highlights or random dirt noise.
 ALBEDO=mix(base,base*.62+ground*.16,contact*.39);
 ROUGHNESS=clamp(lay*.81-shape.r*.095+contact*.20+shape.b*.035,.245,.67);
 METALLIC=0.;
 SPECULAR=.49;
 NORMAL_MAP=texture(skin_micro,UV*vec2(6.5,11.5)).rgb;
 NORMAL_MAP_DEPTH=.16;
}
