"""Bake a reusable native 3x3 scene-linear source grid; preserve R1 density/physical distance/visibility."""
from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parents[1];base=r.parent/'r1';p=r/'production';p.mkdir(exist_ok=True)
r1=(base/'production/marsh_db_coldpool.gdshader').read_text()
knots=json.loads((r/'source/measured-overcourt-airlight.json').read_text())['nodes_z_major_x_minor']
start=r1.split('    // Four equal panels')[0]
start=start.replace('uniform vec4 air_radiance : source_color = vec4(0.690, 0.731, 0.754, 1.0);',
 '\n'.join('uniform vec3 '+n['id']+';' for n in knots))
fun='''// Nine measured relative linear radiance samples, not nine opacity controls.
vec3 court_light(vec2 q) {
    vec2 u=clamp(q/0.85+vec2(1.0),vec2(0.0),vec2(2.0));
    vec3 a=u.x<1.0?mix(knot_00,knot_01,u.x):mix(knot_01,knot_02,u.x-1.0);
    vec3 b=u.x<1.0?mix(knot_10,knot_11,u.x):mix(knot_11,knot_12,u.x-1.0);
    vec3 c=u.x<1.0?mix(knot_20,knot_21,u.x):mix(knot_21,knot_22,u.x-1.0);
    return u.y<1.0?mix(a,b,u.y):mix(b,c,u.y-1.0);
}
vec3 linear_to_compat_srgb(vec3 v) {
    return mix(12.92*v,1.055*pow(max(v,vec3(0.0)),vec3(1.0/2.4))-0.055,step(vec3(0.0031308),v));
}
'''
start=start.replace('void fragment()',fun+'\nvoid fragment()')
tail='''    // Same eight density samples as R1. Transport their measured, spatially varying
    // incident radiance front-to-back before converting the resulting source colour.
    float step_width=(hi-lo)*0.25;
    float tr=1.0;
    vec3 inscatter=vec3(0.0);
    for(int i=0;i<4;i++){
        float mid=lo+(float(i)+0.5)*step_width;
        for(int side=0;side<2;side++){
            float t=mid+(side==0?-0.288675134595:0.288675134595)*step_width;
            vec3 q=o+t*v;
            float atten=exp(-extinction_per_m*rho(q)*0.5*step_width);
            inscatter+=tr*(1.0-atten)*court_light(q.xz);
            tr*=atten;
        }
    }
    float full=1.0-tr;
    float fade=1.0-smoothstep(cull_distances_m.x,cull_distances_m.y,distance(eye,field_world_origin));
    float alpha=min(maximum_opacity,full)*fade;
    if(alpha<0.00001){discard;}
    vec3 source_linear=inscatter/max(full,0.0000001);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
    ALBEDO=linear_to_compat_srgb(source_linear);
#else
    ALBEDO=source_linear;
#endif
    ALPHA=alpha;
}
'''
(p/'marshbank_source_transport.gdshader').write_text(start+tail)
def ff(v):return ', '.join(f'{x:.8f}' for x in v)
(p/'MAT_URB_MarshbankCourtRadiance_002_R2.tres').write_text('[gd_resource type="ShaderMaterial" load_steps=2 format=3]\n\n[ext_resource type="Shader" path="marshbank_source_transport.gdshader" id="1"]\n\n[resource]\nresource_local_to_scene = true\nshader = ExtResource("1")\n'+'\n'.join('shader_parameter/'+n['id']+' = Vector3('+ff(n['linear_incident_rgb'])+')' for n in knots)+'\n')
(p/'PF_URB_MarshbankCourtInversion_002.tscn').write_text('''[gd_scene load_steps=3 format=3]

[ext_resource type="PackedScene" path="../../r1/production/PF_URB_MarshbankCourtInversion_002.tscn" id="1"]
[ext_resource type="ShaderMaterial" path="MAT_URB_MarshbankCourtRadiance_002_R2.tres" id="2"]

[node name="MarshbankCourtInversion002R2" instance=ExtResource("1")]

[node name="Envelope" parent="." index="0"]
material_override = ExtResource("2")
''')
print('Wrote 9 native radiance knots on the actual parent surface.')
