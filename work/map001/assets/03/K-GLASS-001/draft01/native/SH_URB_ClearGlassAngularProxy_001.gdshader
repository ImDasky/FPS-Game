// Authored transparent dielectric material for existing closed 7 mm storefront pane.
// Compatibility alpha compositing proxy ONLY: no screen refraction, caustics or verified spectral transmission.
shader_type spatial;
render_mode blend_mix, depth_draw_never, cull_back, diffuse_burley, specular_schlick_ggx;
uniform float dielectric_ior = 1.52;
uniform float measured_pane_m = 0.007;
uniform float absorption_per_m = 0.85;
uniform float surface_roughness : hint_range(0,1) = 0.095;
uniform vec3 glass_surface_tint : source_color = vec3(0.95,0.97,0.965);
void fragment(){
    float c=clamp(abs(dot(normalize(NORMAL),normalize(VIEW))),0.05,1.0);
    float f0=pow((dielectric_ior-1.0)/(dielectric_ior+1.0),2.0);
    float fresnel=f0+(1.0-f0)*pow(1.0-c,5.0);
    float bulk=exp(-absorption_per_m*measured_pane_m/c);
    // Alpha is a bounded approximation of one interface and through-thickness scalar loss.
    ALPHA=clamp(1.0-(1.0-fresnel)*bulk,0.0,1.0);
    ALBEDO=glass_surface_tint;
    METALLIC=0.0;
    ROUGHNESS=surface_roughness;
    SPECULAR=clamp(f0/0.08,0.0,1.0);
}
