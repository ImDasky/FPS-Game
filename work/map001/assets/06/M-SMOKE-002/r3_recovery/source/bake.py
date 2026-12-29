"""Deterministic, opt-in native recovery from exact R1 + independently re-measured original court source."""
import json
from pathlib import Path
r=Path(__file__).resolve().parents[1]
p=r.parent/'r1/production'
j=json.loads((r/'source/roof-incident-samples.json').read_text())
s=(p/'rookwell_compact_plume.gdshader').read_text()
knot=[a['linear_incident_rgb'] for a in j['nodes']]
s=s.replace('uniform vec4 airlight_tone : source_color = vec4(0.40,0.415,0.43,1.0);','uniform float scatter_fraction : hint_range(0.30,0.68) = 0.44;\n'+'\n'.join('uniform vec3 roof%d=vec3(%.9f,%.9f,%.9f);'%(i,*v) for i,v in enumerate(knot))+'\nvec3 source_at(float s){float a=s*4.0;if(a<1.0){return mix(roof0,roof1,a);}if(a<2.0){return mix(roof1,roof2,a-1.0);}if(a<3.0){return mix(roof2,roof3,a-2.0);}return mix(roof3,roof4,a-3.0);}')
s=s.replace('    float optical=0.0;\n    for(int i=0;i<9;i++){optical+=parcel(o,dir,endpoint,fract(t+BIRTH[i]),STYLE[i]);}', '''    float optical=0.0;
    vec3 weighted_source=vec3(0.0);
    for(int i=0;i<9;i++){float age=fract(t+BIRTH[i]);float mass=parcel(o,dir,endpoint,age,STYLE[i]);optical+=mass;weighted_source+=mass*source_at(age);}''').replace('ALBEDO=airlight_tone.rgb;','ALBEDO=scatter_fraction*weighted_source/max(optical,0.00000001);')
(r/'production/rookwell_measured_recovery.gdshader').write_text(s)
g=(p/'Rookwell.gd').read_text()
g=g.replace('@export var effect_enabled', '''@export_range(.30,.68,.01) var scatter_fraction:float=.44:
	set(v):
		scatter_fraction=clampf(v,.30,.68)
		if is_node_ready():_sync()
@export var effect_enabled''').replace('_mat.set_shader_parameter("extinction",visual_density)','_mat.set_shader_parameter("scatter_fraction",scatter_fraction)\n\t_mat.set_shader_parameter("extinction",visual_density)')
(r/'production/RookwellRecovery.gd').write_text(g)
t=(p/'PF_URB_RookwellDrift_002.tscn').read_text().replace('Rookwell.gd','RookwellRecovery.gd').replace('rookwell_compact_plume.gdshader','rookwell_measured_recovery.gdshader').replace('2.18, 3.2, 1.52','2.18, 3.44, 1.52').replace('RookwellLeeDrift002','RookwellLeeDrift002Recovery')
t=t.replace('shader = ExtResource("2")','shader = ExtResource("2")\n'+'\n'.join('shader_parameter/roof%d = Vector3(%.9f, %.9f, %.9f)'%(i,*v) for i,v in enumerate(knot))+'\nshader_parameter/scatter_fraction = 0.44')
(r/'production/PF_URB_RookwellDrift_002_R3_Recovery.tscn').write_text(t)
