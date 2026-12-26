shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
// Reusable non-repeating *wear* is intentionally separate from the seamless 128mm molding skin.
// Set use_local_crest=false for any other asset. No instance has to copy a historical model.
uniform sampler2D oxide_pigment : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D ao_rough_metal : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D molding_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D local_crest_mask : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 tiles_per_uv = vec2(1.0);
uniform bool use_local_crest = false;
uniform float accessible_contact : hint_range(0.0,1.0)=0.0;
uniform vec3 exposed_iron_linear = vec3(0.51,0.49,0.46);
uniform float exposure_gain : hint_range(0.0,1.0)=0.86;
void fragment(){
 vec2 uv = UV*tiles_per_uv;
 vec3 fields = texture(ao_rough_metal, uv).rgb;
 vec3 local_fields = use_local_crest ? texture(local_crest_mask, UV).rgb : vec3(0.0);
 float touch0 = use_local_crest ? local_fields.r : accessible_contact;
 // Oxide persists in sand hollows even on the raised contact land; a sheltered groove never auto-polishes.
 float rubbed = clamp(touch0*exposure_gain*(0.84+0.22*(1.0-fields.g))*(1.0-0.50*local_fields.g)*(1.0-0.36*local_fields.b),0.0,1.0);
 vec3 oxide = texture(oxide_pigment,uv).rgb*(1.0-0.075*local_fields.g);
 ALBEDO = mix(oxide,exposed_iron_linear,rubbed);
 ROUGHNESS = clamp(mix(fields.g,0.37+0.125*fields.g,rubbed),0.22,0.95);
 METALLIC = clamp(mix(fields.b,0.96,rubbed),0.0,1.0);
 SPECULAR = 0.42;
 AO = min(fields.r,1.0-0.10*local_fields.g-0.11*local_fields.b);
 AO_LIGHT_AFFECT = 0.0;
 NORMAL_MAP = texture(molding_normal,uv).rgb;
 NORMAL_MAP_DEPTH = mix(1.0,0.39,rubbed);
}
