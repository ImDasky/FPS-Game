shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D index_mask : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 opal_day : source_color=vec4(0.575,0.388,0.19,1.0);
uniform vec4 amber_light : source_color=vec4(1.0,0.674,0.287,1.0);
uniform vec4 back_ink : source_color=vec4(0.102,0.096,0.087,1.0);
uniform float illumination : hint_range(0.0, 3.0, 0.01)=0.8;
void fragment() {
 vec3 atlas=texture(index_mask,UV).rgb;
 // Backprinted strokes are opaque material, not transparent floating numerals.
 vec3 ink=mix(back_ink.rgb,opal_day.rgb,atlas.r);
 ink=mix(ink,vec3(0.12,0.082,0.046),atlas.g*0.58);
 ALBEDO=ink;
 METALLIC=0.0;
 ROUGHNESS=mix(0.59,0.42,atlas.b);
 SPECULAR=0.34;
 // Runtime only emits on the route numeral/locator. Registration rules and carrier stay dark.
 EMISSION=atlas.r*amber_light.rgb*max(illumination,0.0);
}
