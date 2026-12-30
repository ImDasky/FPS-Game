// Original actual photo-source broad localized optical dry-soiling adaptation, not actual chemical proof.
// Explicit data role preweights real measured linear luminance and signed roughness by prior exact alpha.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soil_data : hint_default_white, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 center_local_m = vec2(0.54,0.56);
uniform vec2 extent_m = vec2(0.1765625,0.1898046875);
uniform float stamp_strength : hint_range(0.0,1.0) = 1.0;
varying vec2 surface_m;
void vertex(){ surface_m=VERTEX.xz; }
vec3 decode_srgb(vec3 v){ return mix(v/12.92,pow((v+0.055)/1.055,vec3(2.4)),step(vec3(0.04045),v)); }
vec3 encode_srgb(vec3 v){ vec3 c=max(v,vec3(0.0)); return mix(12.92*c,1.055*pow(c,vec3(1.0/2.4))-0.055,step(vec3(0.0031308),c)); }
void fragment(){
    vec2 q=(surface_m-center_local_m)/extent_m+vec2(0.5);
    float domain=step(0.0,q.x)*step(q.x,1.0)*step(0.0,q.y)*step(q.y,1.0);
    vec4 d=texture(soil_data,clamp(q,vec2(0.0),vec2(1.0)));
    float strength=domain*stamp_strength;
    float trans=mix(1.0,d.r,strength);
    float rough_delta=((d.g*255.0-128.0)/127.0)*0.08*strength;
    vec3 stock=texture(base_color,UV).rgb;
    vec3 orm=texture(base_orm,UV).rgb;
    // Source opacity already in R, G. Alpha retained as exact evidence/cutoff, not multiplied twice.
    if (domain<=0.0 || d.a<=0.0 || stamp_strength<=0.0){
        ALBEDO=stock;
        ROUGHNESS=orm.g;
    } else {
        ALBEDO=OUTPUT_IS_SRGB ? encode_srgb(decode_srgb(stock)*trans) : stock*trans;
        ROUGHNESS=clamp(orm.g+rough_delta,0.0,1.0);
    }
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=1.0;
    AO=orm.r;
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.45;
}
