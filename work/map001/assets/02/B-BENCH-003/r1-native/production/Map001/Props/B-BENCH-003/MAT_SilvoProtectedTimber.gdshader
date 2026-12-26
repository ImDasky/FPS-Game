shader_type spatial;
render_mode diffuse_burley,specular_schlick_ggx;
uniform sampler2D face_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D end_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
void fragment(){
 bool end_cut=abs(UV.y)>90.0;
 vec3 c=end_cut?texture(end_color,vec2(UV.x-64.,UV.y+99.)).rgb:texture(face_color,UV).rgb;
 float lum=dot(c,vec3(.2126,.7152,.0722));
 // Protective, modestly pigmented oil, not radial grime or fake sky reflection.
 ALBEDO = mix(vec3(lum),c,.815)*vec3(.58,.61,.60);
 ROUGHNESS=end_cut?.62:clamp(texture(face_rough,UV).r*.76+.215,.35,.86);
 NORMAL_MAP=end_cut?vec3(.5,.5,1.):texture(face_normal,UV).rgb;NORMAL_MAP_DEPTH=.64;METALLIC=0.;
}
