// Documented Godot 4.8 opaque screen snapshot / mip-blur transmission proxy, NOT real refraction.
// Does not capture transparent geometry behind and may include foreground objects; final optical/GPU hold.
// Use only in supported static isolated glass art. Actual clear aperture, mesh and collision unchanged.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;
uniform sampler2D scene_opaque_snapshot : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float blur_lod : hint_range(1,6) = 3.5;
uniform float dielectric_ior = 1.52;
uniform float diffuse_transmission_weight : hint_range(0,1) = 0.78;
uniform float surface_roughness : hint_range(0,1) = 0.60;
uniform vec3 milk_tint : source_color = vec3(0.84,0.88,0.86);
void fragment(){
    float c=clamp(abs(dot(normalize(NORMAL),normalize(VIEW))),0.0,1.0);
    float f0=pow((dielectric_ior-1.0)/(dielectric_ior+1.0),2.0);
    float fresnel=f0+(1.0-f0)*pow(1.0-c,5.0);
    vec3 blurred=textureLod(scene_opaque_snapshot,SCREEN_UV,blur_lod).rgb;
    float trans=diffuse_transmission_weight*(1.0-fresnel);
    // Approximate screen-derived transmitted scene plus soft diffuse surface component.
    // No inference of actual energy conserving scattering, spectral response or native screen color parity.
    EMISSION=blurred*milk_tint*trans;
    ALBEDO=milk_tint*(1.0-trans)*0.30;
    METALLIC=0.0;
    SPECULAR=clamp(f0/0.08,0.0,1.0);
    ROUGHNESS=surface_roughness;
    ALPHA=1.0;
}
