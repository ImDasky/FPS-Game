from pathlib import Path
import json
r=Path(__file__).resolve().parents[1]
j=json.loads((r/'source/registered-original-sun-motes.json').read_text());m=j['motes'];assert len(m)==32
s='''[gd_resource type="Resource" script_class="Resource" load_steps=2 format=3]
[ext_resource type="Script" path="AshfieldMoteProfile.gd" id="1"]
[resource]
script=ExtResource("1")
'''
for key,k in [('anchors','anchor'),('amplitudes','amplitude'),('phase_radians','phase_rad'),('cycles','cycles')]:
 a=[v for q in m for v in q[k]];s+=key+'=PackedVector3Array('+', '.join('%.9f'%v for v in a)+')\n'
for key,k in [('diameters_m','diameter_m'),('opacity_seed','opacity_seed')]:
 s+=key+'=PackedFloat32Array('+', '.join('%.9f'%q[k] for q in m)+')\n'
s+='period_s=12.0\n'
(r/'production/PROF_URB_AshfieldOriginalPassageDust_004.tres').write_text(s)
