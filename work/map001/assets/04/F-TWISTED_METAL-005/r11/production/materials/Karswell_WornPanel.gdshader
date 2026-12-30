shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
uniform sampler2D stock_color:source_color,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D stock_rough:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D stock_metal:filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D stock_normal:hint_normal,filter_linear_mipmap_anisotropic,repeat_disable;
uniform sampler2D ground_dust:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 localp;
void vertex(){localp=VERTEX;}
void fragment(){
 float role=UV.x<.33?0.:(UV.x<.68?1.:2.);float lo=role<.5?.025:(role<1.5?.365:.705);
 vec2 q=vec2(clamp((UV.x-lo)/.27,0.,1.),1.-UV.y);vec2 d=(q-.5)*vec2(.22,.15);
 vec3 c=texture(stock_color,q).rgb;float r=texture(stock_rough,q).r;float m=texture(stock_metal,q).r;
 float nearest=floor((d.y+.075)/.03);nearest=clamp(nearest,0.,4.);float a=.069-(nearest==1.? .003 :(nearest==2.? .008:(nearest==4.? .014:0.)));float radius=.0064-(nearest==1.? .0004:(nearest==3.?.0006:(nearest==4.?.0009:0.)));
 float slit=max(0.,length(vec2(max(abs(d.x)-a,0.),abs(d.y-(nearest-2.)*.03)))-radius);
 float edge=min(.11-abs(d.x),.075-abs(d.y));float width=.00035+.0009*smoothstep(.14,.55,r)*(.35+.65*smoothstep(.038,.085,abs(d.x)));
 float slot_exposure=(1.-smoothstep(width*.45,width,slit))*(.22+.68*smoothstep(.040,.100,d.x)*(.20+.80*smoothstep(.0,.060,d.y)));
 float outer=(1.-smoothstep(.0003,.0011,edge))*(.28+.66*smoothstep(.055,.105,d.x));
 float fold=smoothstep(.038,.090,d.x)*smoothstep(.014,.069,d.y)*(1.-smoothstep(.21,.48,r))*.50;
 float metal_mix=clamp(max(max(slot_exposure*.78,outer),fold),0.,1.);if(role>1.5){metal_mix=max(.80,metal_mix);}
 vec3 paint=vec3(.045,.064,.050)*(.78+.45*c);
 if(role>.5 && role<1.5){paint=mix(paint,vec3(.057,.065,.056),.42);}
 float contact=(1.-smoothstep(.001,.015,localp.y))*(.10+.10*(1.-smoothstep(.2,.55,r)));
 vec3 dust=texture(ground_dust,localp.xz/1.4+vec2(.16,.32)).rgb;
 ALBEDO=mix(mix(paint,mix(c,vec3(.22,.24,.22),.58),metal_mix),dust,contact);
 ROUGHNESS=clamp(mix(.55+.31*r,.39+.39*r,metal_mix)+contact*.25,.30,.88);
 METALLIC=clamp(m*metal_mix*(1.-contact*.65),0.,1.);SPECULAR=.38;
 NORMAL_MAP=texture(stock_normal,q).rgb;NORMAL_MAP_DEPTH=mix(.24,.48,metal_mix);
}
