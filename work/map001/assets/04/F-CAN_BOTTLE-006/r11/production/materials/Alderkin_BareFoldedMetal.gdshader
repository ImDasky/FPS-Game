shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D donor_color : source_color,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D donor_roughness : filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D donor_metallic : filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D donor_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D floor_dust : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D actual_deform_contact : filter_linear_mipmap,repeat_disable;
varying vec3 local_p;
void vertex(){local_p=VERTEX;}
void fragment(){
 vec3 shape=texture(actual_deform_contact,UV).rgb;
 vec2 src=vec2(clamp(UV.x,.015,.985),clamp(fract((UV.y-.025)/.49),.015,.985));
 vec3 c=texture(donor_color,src).rgb;
 float rough=texture(donor_roughness,src).r;
 float metal=texture(donor_metallic,src).r;
 float contact=shape.g*(1.-smoothstep(.001,.008,local_p.y));
 float seam=shape.b;
 float rim=smoothstep(.965,.976,UV.y);
 vec3 dust=texture(floor_dust,local_p.xz/1.4).rgb;
 float inner_floor=smoothstep(.515,.545,UV.y)*(1.-smoothstep(.660,.705,UV.y))*(1.-smoothstep(.001,.006,local_p.y));
 ALBEDO=mix(c*.78,vec3(.57,.60,.61),.07+.28*rim);
 ALBEDO=mix(ALBEDO,mix(dust,vec3(.12,.14,.13),.35),clamp(.24*contact+.24*inner_floor,0.,.42));
 METALLIC=clamp(.92+.08*metal-.42*contact-.34*inner_floor-.12*shape.r,0.,1.);
 ROUGHNESS=clamp(.235+.47*rough+.18*shape.r+.20*contact+.17*inner_floor-.07*seam-.205*rim,.19,.78);
 NORMAL_MAP=texture(donor_normal,src).rgb;
 NORMAL_MAP_DEPTH=.17;
 SPECULAR=.52;
}
