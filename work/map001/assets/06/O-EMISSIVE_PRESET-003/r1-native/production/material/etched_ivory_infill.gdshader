shader_type spatial;
render_mode cull_back, specular_schlick_ggx;
uniform sampler2D relief_chart : hint_default_black, repeat_disable, filter_linear_mipmap;
uniform sampler2D opaque_scene : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform vec2 chart_size_m = vec2(0.256, 0.128);
uniform float diffusion_radius_m : hint_range(0.0, 0.008, 0.0001) = 0.0028;
uniform float max_mip : hint_range(0., 5., 0.1) = 3.6;
uniform float infill_gain : hint_range(0., 3., 0.01) = 0.27;
uniform vec4 porcelain : source_color = vec4(0.322, 0.335, 0.341, 1.0);
uniform vec4 frost_body : source_color = vec4(0.61, 0.66, 0.66, 1.0);
uniform vec4 ivory : source_color = vec4(0.960, 0.952, 0.905, 1.0);
void fragment() {
  vec3 property = texture(relief_chart, UV).rgb;
  float rim = 1.0 - smoothstep(0.02, 0.32, property.b);
  vec2 surface_m = UV * chart_size_m;
  float m_per_pixel = max(0.000002, max(length(dFdx(surface_m)), length(dFdy(surface_m))));
  float optical_pixels = 1.0 + diffusion_radius_m * property.g / m_per_pixel;
  float filter_lod = clamp(log2(optical_pixels), 0.0, max_mip);
  vec3 transmitted_view = textureLod(opaque_scene, SCREEN_UV, filter_lod).rgb;
  // A single opaque-buffer read, not physical volumetric transmission. Gain changes self-light only.
  vec3 self_light = ivory.rgb * property.r * infill_gain;
  vec3 transmitted_light = transmitted_view * property.b * EXPOSURE;
  ALBEDO = mix(frost_body.rgb * (0.15 + 0.85 * property.g), porcelain.rgb, rim) * (1.0 - property.b);
  METALLIC = 0.0;
  SPECULAR = mix(0.40, 0.30, rim);
  ROUGHNESS = mix(mix(0.14, 0.54, property.g), 0.47, rim);
  EMISSION = transmitted_light + self_light;
  ALPHA = 1.0;
}
