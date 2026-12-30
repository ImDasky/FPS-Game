// Original bound stencil paint/pasted notice film; existing physically registered wall substrate.
// GL Compatibility receiver fallback, no native Decal reliance, no mesh/collision change.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_orm : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D overlay_art : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 receiver_period_m = vec2(2.1023159);
uniform vec2 center_uv = vec2(0.58,0.59033203125);
uniform vec2 extent_m = vec2(0.52,0.20);
uniform float rotation_rad = 0.0;
uniform int film_kind = 0; // 0 stencil paint, 1 thin pasted paper
uniform float strength : hint_range(0,1) = 0.89;
uniform float film_roughness : hint_range(0,1) = 0.76;
void fragment(){
    vec2 p=(UV-center_uv)*receiver_period_m;
    float sn=sin(rotation_rad),cs=cos(rotation_rad);
    p=vec2(cs*p.x+sn*p.y,-sn*p.x+cs*p.y);
    vec2 mark_uv=p/extent_m+vec2(0.5);
    float domain=step(0.0,mark_uv.x)*step(mark_uv.x,1.0)*step(0.0,mark_uv.y)*step(mark_uv.y,1.0);
    vec4 mark=texture(overlay_art,mark_uv);
    vec3 col=texture(base_color,UV).rgb;
    vec3 orm=texture(base_orm,UV).rgb;
    float a=mark.a*domain*strength*(film_kind==0 ? 0.83+0.16*orm.r : 1.0);
    ALBEDO=mix(col,mark.rgb,a);
    ROUGHNESS=mix(orm.g,film_roughness,(film_kind==0 ? 0.62 : 0.90)*a);
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=mix(1.0,film_kind==0 ? 0.92 : 0.24,a);
    AO=mix(orm.r,1.0,film_kind==0 ? 0.0 : 0.60*a);
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.45;
}
