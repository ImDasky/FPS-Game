"""Create one localized R2 native prefab, relative canonical dependencies on exact R1 original material and seven unchanged mesh tiers. No copies of shared stock in R2."""
from pathlib import Path
import hashlib,json,sys
r=Path(__file__).resolve().parents[1];R1=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else r.parent/'buff-brick-r1';P=r/'production';E=r/'evidence';D=R1/'production';d=json.loads((R1/'evidence/true-physical-material.json').read_text());p=json.loads((E/'actual-localized-optimized-lip-topology.json').read_text());sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();rows=[];old='SM_Tallowick_BuffBrick_1_1_Near.obj';new='SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj'
for x in d['patches']:
 q=dict(x);a=D/q['mesh'];assert sha(a)==q['sha256'];q['dependency']='r1/production/'+q['mesh']
 if q['mesh']==old:
  b=P/new;ys=[float(line.split()[2])*1000 for line in b.read_text().splitlines()if line.startswith('v ')];q.update(mesh=new,dependency='r21/production/'+new,triangles=p['actual_near_triangles'][1],vertices=p['actual_near_vertices'][1],y_mm=[min(ys),max(ys)],bytes=b.stat().st_size,sha256=sha(b))
 rows.append(q)
a=['[gd_scene format=3]','[ext_resource type="Material" path="../../r1/production/MAT_Tallowick_Physical.tres" id="mat"]']+[f'[ext_resource type="Mesh" path="{q["mesh"] if q["dependency"].startswith("r21/")else "../../"+q["dependency"]}" id="m{i}"]'for i,q in enumerate(rows)]+['[node name="TallowickLocalizedLipR21" type="Node3D"]','rotation = Vector3(1.5707963, 0, 0)','position = Vector3(0, 1.0, 0)','metadata/asset_id = "K-BRICK-002"','metadata/revision = "R2.1 optimized 0.5m source-aware hero cell"','metadata/fixture_role = "Existing R1 wall source, one corrected near cell, original collider unaffected"']
for i,q in enumerate(rows):
 x,z=q['cell'];t=q['tier'];a.extend([f'[node name="Tile{x}{z}{t}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("m{i}")','material_override = ExtResource("mat")']);a+=['visibility_range_end = 2.7']if t=='Near'else['visibility_range_begin = 2.7','visibility_range_end = 36.0']
(P/'PF_Tallowick_LocalizedLipR21.tscn').write_text('\n'.join(a)+'\n');(E/'actual-native-r21-expected.json').write_text(json.dumps({'asset':'K-BRICK-002 R2.1 optimized local one cell','patches':rows,'source_original_archive_sha256':'cbcf756974aebd224eb6a9cd773587be3a3664a37c0035d4a886a11df4314a51','source_material_sha256':sha(D/'MAT_Tallowick_Physical.tres')},indent=2)+'\n')
