// Source-derived local micro-fissure normal and color/roughness data on original physical mineral receiver.
// GL Compatibility data textures untagged; no physical mesh damage, no source chemical/structural inference.
// Premultiplied source attenuation and slope already carry localized mask: no double alpha attenuation.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D fissure_data : filter_linear_mipmap, repeat_disable;
uniform sampler2D fissure_normal : hint_normal, filter_linear_mipmap, repeat_disable;
uniform vec2 receiver_period_m = vec2(2.1023159,2.1023159);
uniform vec2 stamp_center_uv = vec2(0.32,0.278);
uniform vec2 stamp_extent_m = vec2(0.0390625,0.03125);
uniform float stamp_strength : hint_range(0.0,1.0)=1.0;
vec3 decode_srgb(vec3 v){
    return mix(v/12.92,pow((v+0.055)/1.055,vec3(2.4)),step(vec3(0.04045),v));
}
vec3 encode_srgb(vec3 v){
    vec3 c=max(v,vec3(0.0));
    return mix(12.92*c,1.055*pow(c,vec3(1.0/2.4))-0.055,step(vec3(0.0031308),c));
}
vec2 safe_slope(vec2 xy){
    float mag=length(xy);
    vec2 q=xy/max(1.0,mag/0.9999);
    return q/max(0.05,sqrt(max(0.0,1.0-dot(q,q))));
}
void fragment(){
    vec2 q=(UV-stamp_center_uv)*receiver_period_m/stamp_extent_m+vec2(0.5);
    vec4 d=texture(fissure_data,q);
    float domain=step(0.0,q.x)*step(q.x,1.0)*step(0.0,q.y)*step(q.y,1.0);
    vec3 stock=texture(base_color,UV).rgb;
    vec3 n=texture(base_normal,UV).rgb;
    vec3 orm=texture(base_orm,UV).rgb;
    ALBEDO=stock;
    NORMAL_MAP=n;
    ROUGHNESS=orm.g;
    AO=orm.r;
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.45;
    NORMAL_MAP_DEPTH=1.0;
    if(domain*d.a>0.0 && stamp_strength>0.0){
        float attenuation=mix(1.0,d.r,stamp_strength);
        if(OUTPUT_IS_SRGB){ALBEDO=encode_srgb(decode_srgb(stock)*attenuation);}
        else{ALBEDO=stock*attenuation;}
        ROUGHNESS=clamp(orm.g+(d.g*255.0-128.0)/255.0*stamp_strength,0.0,1.0);
        // Data exact flat RG=(128,128) means zero additional slope; no perturbation outside support.
        vec2 detail_xy=(texture(fissure_normal,q).rg*255.0-vec2(128.0))/127.5;
        if(length(detail_xy)>0.000001){
            vec2 slope=safe_slope(n.rg*2.0-1.0)+safe_slope(detail_xy)*stamp_strength;
            NORMAL_MAP=normalize(vec3(slope,1.0))*0.5+0.5;
        }
    }
}
