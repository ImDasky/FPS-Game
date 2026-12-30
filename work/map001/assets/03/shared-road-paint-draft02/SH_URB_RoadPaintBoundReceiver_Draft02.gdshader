// Original urban game environment paint mask. Godot GL Compatibility receiver-material fallback.
// Draft02 local receiver anchoring only; exact Draft01 shape and PBR functions retained.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D base_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_roughness : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_ao : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform int marking_kind = 0; // 0: pedestrian crossing bars, 1: road directional arrow
uniform vec2 mark_center_local_m = vec2(1.25, 1.25);
uniform vec3 receiver_origin_world_m = vec3(0.0);
uniform vec3 receiver_world_to_local_row_x = vec3(1.0,0.0,0.0);
uniform vec3 receiver_world_to_local_row_z = vec3(0.0,0.0,1.0);
uniform float rotation_rad = 0.0;
uniform vec3 paint_color : source_color = vec3(0.80, 0.78, 0.72);
uniform float coverage : hint_range(0.0,1.0) = 0.93;
uniform float paint_roughness : hint_range(0.0,1.0) = 0.72;
uniform float edge_feather_m = 0.002;
varying vec2 receiver_surface_m;
void vertex(){
    vec3 world_position = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
    vec3 delta = world_position-receiver_origin_world_m;
    receiver_surface_m = vec2(dot(receiver_world_to_local_row_x,delta),dot(receiver_world_to_local_row_z,delta));
}
float outside_rect(vec2 p, vec2 half_size){
    vec2 d=abs(p)-half_size;
    return max(d.x,d.y);
}
float crossing_signed(vec2 p) {
    float a=outside_rect(p-vec2(-0.60,0.0),vec2(0.16,0.95));
    float b=outside_rect(p,vec2(0.16,0.95));
    float c=outside_rect(p-vec2(0.60,0.0),vec2(0.16,0.95));
    return min(a,min(b,c));
}
float direction_arrow_signed(vec2 p){
    float shaft=outside_rect(p-vec2(0.0,-0.20),vec2(0.11,0.48));
    float head_half_width=0.42*(0.65-p.y)/0.47;
    float head=max(abs(p.x)-head_half_width,max(0.18-p.y,p.y-0.65));
    return min(shaft,head);
}
void fragment(){
    vec2 metric=receiver_surface_m-mark_center_local_m;
    float sn=sin(rotation_rad), cs=cos(rotation_rad);
    vec2 p=vec2(cs*metric.x+sn*metric.y,-sn*metric.x+cs*metric.y);
    float sd=marking_kind==0 ? crossing_signed(p) : (marking_kind==1 ? direction_arrow_signed(p) : 10.0);
    float mask=1.0-smoothstep(-edge_feather_m,edge_feather_m,sd);
    vec3 b=texture(base_color,UV).rgb;
    float r=texture(base_roughness,UV).r;
    float ao=texture(base_ao,UV).r;
    // Source AO only modestly modulates authored coating occupancy; not a photographed paint film.
    float a=mask*coverage*clamp(0.78+0.20*ao,0.0,1.0);
    ALBEDO=mix(b,paint_color,a);
    ROUGHNESS=mix(r,paint_roughness,0.60*a);
    NORMAL_MAP=texture(base_normal,UV).rgb;
    NORMAL_MAP_DEPTH=mix(1.0,0.60,a);
    AO=ao;
    AO_LIGHT_AFFECT=0.0;
    METALLIC=0.0;
    SPECULAR=0.38;
}
