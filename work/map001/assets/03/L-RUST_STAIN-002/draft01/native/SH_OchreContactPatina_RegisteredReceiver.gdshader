// Actual non-runoff rust-coloured local transfer candidate, source premultiplied linear attenuation.
// This is a partial optical film: cap overall strength to 0.8 so original substrate remains visible
// even when the genuine source photo has quantized zero colour channels. No chemistry diagnosis.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D patina_ratio_mask : filter_linear_mipmap, repeat_disable;
uniform sampler2D patina_rough_delta : filter_linear_mipmap, repeat_disable;
uniform vec2 receiver_period_m=vec2(2.1023159,2.1023159);
uniform vec2 stamp_center_uv=vec2(0.42,0.21);
uniform vec2 stamp_extent_m=vec2(0.033154296875,0.024609375);
uniform float transfer_strength : hint_range(0.0,0.8)=0.8;
vec3 decode_srgb(vec3 v){
    return mix(v/12.92,pow((v+0.055)/1.055,vec3(2.4)),step(vec3(0.04045),v));
}
vec3 encode_srgb(vec3 v){
    vec3 c=max(v,vec3(0.0));
    return mix(12.92*c,1.055*pow(c,vec3(1.0/2.4))-0.055,step(vec3(0.0031308),c));
}
void fragment(){
    vec2 q=(UV-stamp_center_uv)*receiver_period_m/stamp_extent_m+vec2(0.5);
    vec4 d=texture(patina_ratio_mask,q);
    float domain=step(0.0,q.x)*step(q.x,1.0)*step(0.0,q.y)*step(q.y,1.0);
    float s=clamp(transfer_strength,0.0,0.8);
    vec3 stock=texture(base_color,UV).rgb;
    vec3 orm=texture(base_orm,UV).rgb;
    ALBEDO=stock;
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=1.0;
    AO=orm.r;
    AO_LIGHT_AFFECT=0.0;
    ROUGHNESS=orm.g;
    METALLIC=0.0;
    SPECULAR=0.45;
    if(domain*d.a>0.0 && s>0.0){
        // Original exact data carry spatial attenuation already; A is support only.
        vec3 attenuation=mix(vec3(1.0),d.rgb,s);
        if(OUTPUT_IS_SRGB){ALBEDO=encode_srgb(decode_srgb(stock)*attenuation);}
        else{ALBEDO=stock*attenuation;}
        ROUGHNESS=clamp(orm.g+(texture(patina_rough_delta,q).r*255.0-128.0)/255.0*s,0.0,1.0);
    }
}
