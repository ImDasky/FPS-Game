shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx, cull_back;
uniform sampler2D captured_ceramic : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D captured_roles : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D captured_relief : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
// Values are deliberately specified in scene-linear reflectance. The registered source was brown/gray, not green enamel.
uniform vec3 linear_enamel=vec3(0.14,0.265,0.207);
uniform float wear_under_enamel : hint_range(0.,1.,.01)=0.36;
uniform float base_roughness : hint_range(0.,1.,.01)=0.162;
uniform float capture_roughness_amount : hint_range(0.,1.,.01)=0.17;
uniform float relief_read : hint_range(0.,1.,.01)=0.19;
uniform float amount_of_glaze : hint_range(0.,1.,.01)=0.58;
uniform bool same_finish_matte_control=false;
float lin(float x){return x<=0.04045?x/12.92:pow((x+0.055)/1.055,2.4);}
float srgb(float x){return x<=0.0031308?12.92*x:1.055*pow(x,1./2.4)-0.055;}
void fragment(){
 vec3 s=texture(captured_ceramic,UV).rgb;
 vec3 c=OUTPUT_IS_SRGB?vec3(lin(s.r),lin(s.g),lin(s.b)):s;
 vec3 p=texture(captured_roles,UV).rgb;
 float luminance=dot(c,vec3(0.2126,0.7152,0.0722));
 float density=clamp(1.+wear_under_enamel*(sqrt(max(0.0001,luminance)/0.06613)-1.),0.73,1.30);
 vec3 actual=linear_enamel*density;ALBEDO=OUTPUT_IS_SRGB?vec3(srgb(actual.r),srgb(actual.g),srgb(actual.b)):actual;
 METALLIC=0.;ROUGHNESS=same_finish_matte_control?0.83:clamp(base_roughness+capture_roughness_amount*p.g,0.12,0.60);
 SPECULAR=0.47;CLEARCOAT=same_finish_matte_control?0.:amount_of_glaze;CLEARCOAT_ROUGHNESS=clamp(0.145+0.13*p.g,0.16,0.33);AO=mix(1.,p.r,0.55);
 vec2 xy=texture(captured_relief,UV).rg*2.-1.;vec3 nz=normalize(vec3(xy,sqrt(max(0.0001,1.-min(0.99999,dot(xy,xy))))));NORMAL_MAP=nz*.5+.5;NORMAL_MAP_DEPTH=relief_read;
}
