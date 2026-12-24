shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "powder_profile.gdshaderinc"
// No dependency on mesh tangents or UV islands. Baked or orthogonal positive node scale is supported.
uniform sampler2D field_color : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D field_roughness : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D field_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 origin_offset_m=vec3(0.0);
uniform float blend_exponent : hint_range(2.0,8.0,0.1)=4.0;
uniform float relief_scale : hint_range(0.0,1.5,0.01)=1.0;
uniform float roughness_offset : hint_range(-0.03,0.03,0.001)=0.0;
varying vec3 metric_point;
varying vec3 metric_normal;
varying vec3 rigid_x;
varying vec3 rigid_y;
varying vec3 rigid_z;
void vertex(){
    vec3 lens=vec3(length(MODELVIEW_MATRIX[0].xyz),length(MODELVIEW_MATRIX[1].xyz),length(MODELVIEW_MATRIX[2].xyz));
    lens=max(lens,vec3(0.000001));
    rigid_x=MODELVIEW_MATRIX[0].xyz/lens.x;rigid_y=MODELVIEW_MATRIX[1].xyz/lens.y;rigid_z=MODELVIEW_MATRIX[2].xyz/lens.z;
    metric_point=VERTEX*lens+origin_offset_m; metric_normal=NORMAL/lens;
}
void fragment(){
    vec3 c;float r;vec3 out_n;
    powder_metric_fields(field_color,field_roughness,field_normal,metric_point,metric_normal,blend_exponent,relief_scale,roughness_offset,c,r,out_n);
    ALBEDO=c;ROUGHNESS=r;
    NORMAL=normalize(rigid_x*out_n.x+rigid_y*out_n.y+rigid_z*out_n.z);
    METALLIC=0.0;SPECULAR=0.48;
}
