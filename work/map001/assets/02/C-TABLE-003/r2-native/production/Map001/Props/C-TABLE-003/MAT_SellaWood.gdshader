shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D face_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_rough : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D face_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D end_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

void fragment() {
    // OBJ's bottom-origin UV v becomes top-origin in the Godot importer. This
    // marker is set on cut-end face corners only and has no branch across triangles.
    bool end_cut = abs(UV.y) > 90.0;
    if (end_cut) {
        vec2 cut_uv = vec2(UV.x - 64.0, UV.y + 99.0);
        ALBEDO = texture(end_color, cut_uv).rgb;
        ROUGHNESS = 0.548;
        NORMAL_MAP = vec3(0.5, 0.5, 1.0);
    } else {
        ALBEDO = texture(face_color, UV).rgb;
        // Light furniture clear finish; preserve source roughness structure and source normals.
        ROUGHNESS = clamp(texture(face_rough, UV).r*0.82+0.09,0.18,0.82);
        NORMAL_MAP = texture(face_normal, UV).rgb;
        NORMAL_MAP_DEPTH = 0.72;
    }
    METALLIC = 0.0;
}
