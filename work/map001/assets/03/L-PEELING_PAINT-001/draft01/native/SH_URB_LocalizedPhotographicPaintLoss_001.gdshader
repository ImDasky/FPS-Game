// Localized source-photo-inspired coating wear on original Aldwych R2 paint-film mesh.
// Actual source maps, metric crop and exact native original receiver. No displaced paint loss,
// material-chemistry inference, new geometry, gameplay, or actual GPU/optical parity claim.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_roughness : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 base_tint : source_color = vec4(0.24,0.52,0.41,1.0);
uniform sampler2D photo_color : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D photo_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D photo_roughness : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D photo_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 local_center_m = vec2(0.69,1.6);
uniform vec2 patch_extent_m = vec2(0.03046875,0.0765625);
uniform vec2 source_origin_px = vec2(1757.0,895.0);
uniform vec2 source_crop_px = vec2(39.0,98.0);
uniform float opacity = 0.92;
varying vec3 receiver_local;
varying vec3 receiver_normal_local;
void vertex(){
    receiver_local=VERTEX;
    receiver_normal_local=NORMAL;
}
vec3 linear_to_srgb(vec3 c){
    vec3 v=max(c,vec3(0.0));
    return mix(12.92*v,1.055*pow(v,vec3(1.0/2.4))-0.055,step(vec3(0.0031308),v));
}
void fragment(){
    // Model-local in the exact existing baked receiver coordinates. Parent rigid transforms cannot move the coating.
    vec2 q=vec2((receiver_local.x-local_center_m.x)/patch_extent_m.x+0.5,0.5-(receiver_local.y-local_center_m.y)/patch_extent_m.y);
    float in_patch=step(0.0,q.x)*step(q.x,1.0)*step(0.0,q.y)*step(q.y,1.0);
    vec2 limited=clamp(q,vec2(0.0),vec2(1.0));
    vec2 local_px=limited*source_crop_px;
    float border=smoothstep(0.0,3.0,min(min(local_px.x,source_crop_px.x-local_px.x),min(local_px.y,source_crop_px.y-local_px.y)));
    vec2 suv=(source_origin_px+local_px)/2048.0;
    vec3 source_rgb=texture(photo_color,suv).rgb;
    // source_color samplers are decoded to linear; chromatic matte evaluated in original 8-bit sRGB code domain.
    vec3 code=linear_to_srgb(source_rgb)*255.0;
    float chroma=smoothstep(26.0,34.0,code.r-code.b)*smoothstep(3.0,7.0,code.r-code.g)*(1.0-smoothstep(159.0,168.0,code.b));
    float face=step(0.33810,receiver_local.z)*step(receiver_local.z,0.33822)*step(0.98,receiver_normal_local.z);
    float a=opacity*in_patch*border*chroma*face;
    ALBEDO=mix(texture(base_color,UV).rgb*base_tint.rgb,source_rgb,a);
    ROUGHNESS=mix(texture(base_roughness,UV).r,texture(photo_roughness,suv).r,a);
    vec3 n=texture(photo_normal,suv).rgb;
    // Exact receiver native front UV: U decreases along +X, V decreases along +Y.
    // Direction-aligned photo crop U increases along +X while V decreases along +Y.
    n.x=1.0-n.x;
    NORMAL_MAP=mix(texture(base_normal,UV).rgb,n,a);
    NORMAL_MAP_DEPTH=mix(0.28,1.0,a);
    AO=mix(1.0,texture(photo_ao,suv).r,a);
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.5;
}
