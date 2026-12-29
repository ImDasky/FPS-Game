"""Original fictional, purely decorative lateral stair landing wisp.
No actual combustion, smoke transport engineering or real process systems."""
from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
reg={'asset':'M-SMOKE-006','name':'Haverleigh detached stair landing lateral wisp','revision':'R1','scope':'Purely fictional visual-only detached horizontal stair-return wisp above the actual middle landing. No real combustion, ignition, threat, gas model, equipment, damage or game system.','receiver':'Exact native PF_MarwickEnclosedStairwellFixture_001, original R2 actual staircase, rail, floor and wall materials unchanged. Original optional visual fixture has open lower void; NOT a complete room or gameplay movement verification.','pivot_xyz_m':[1.25,2.13,-3.02],'proxy_center_local_m':[0.,0.,0.],'proxy_size_m':[1.90,.54,.48],'period_s':9.,'birth':[0,.14,.294,.47,.62,.81],'styles':[.32,.87,.11,.55,.72,.25],'density':1.02,'opacity_cap':.23,'fade_m':[7.,15.],'art_source_linear_rgb':[.29,.265,.23]}
(r/'source/registration.json').write_text(json.dumps(reg,indent=2)+'\n')
prior=r.parent.parent/'M-SMOKE-005/r1/production'
s=(prior/'marnell_recess_wisp.gdshader').read_text().replace('vec3(.24,.215,.18)','vec3(.29,.265,.23)').replace('float density=.95','float density=1.02').replace('period=10.','period=9.').replace('fade_m=vec2(16.,34.)','fade_m=vec2(7.,15.)').replace('vec3(.50,.16,.43)','vec3(0.)').replace('float[6](0.,.166,.336,.497,.667,.83)','float[6](0.,.14,.294,.47,.62,.81)').replace('float[6](.14,.62,.89,.28,.75,.43)','float[6](.32,.87,.11,.55,.72,.25)')
a=s.index(' float wave=');b=s.index(' float a=dot(d,d)',a)
s=s[:a]+''' float wave=6.28318530718*(.72*age+seed);
 vec3 p=vec3(-.67+1.33*age,.028+.065*sin(wave),.018+.050*cos(wave));
 vec3 rad=vec3(.125+.084*age,.063+.058*age,.064+.050*age);
 vec2 lean=vec2(.11*sin(wave),.09*cos(wave));
 // Detached sideways artistic trajectory; tapered ellipsoidal features, not a physical simulation.
 o-=p;o.yz-=lean*o.x;d.yz-=lean*d.x;o/=rad;d/=rad;
''' +s[b:]
s=s.replace('smoothstep(0.,.10,age)*(1.-smoothstep(.41,1.,age))*(.84+.25*seed)','smoothstep(0.,.115,age)*(1.-smoothstep(.62,1.,age))*(.80+.28*seed)')
(r/'production/haverleigh_lateral_wisp.gdshader').write_text(s)
g=(prior/'Marnell.gd').read_text().replace('visual_density:float=.95','visual_density:float=1.02').replace('var cycle:int=4','var cycle:int=4').replace('Vector2(16,34)','Vector2(7,15)').replace('6.0 s","7.5 s","8.0 s","10.0 s','6.0 s","7.5 s","8.0 s","9.0 s').replace('[5.,6.,7.5,8.,10.,12.]','[5.,6.,7.5,8.,9.,12.]')
(r/'production/Haverleigh.gd').write_text(g)
t=(prior/'PF_URB_MarnellRecessWisp_005.tscn').read_text().replace('Marnell.gd','Haverleigh.gd').replace('marnell_recess_wisp.gdshader','haverleigh_lateral_wisp.gdshader').replace('MarnellRecessWisp005','HaverleighLateralWisp006').replace('1.65,0.72,1.55','1.90,0.54,0.48').replace('0.50,0.16,0.43','0.0,0.0,0.0').replace('0.24,0.215,0.18','0.29,0.265,0.23').replace('visibility_range_end=35.0','visibility_range_end=16.0')
(r/'production/PF_URB_HaverleighLateralWisp_006.tscn').write_text(t)
