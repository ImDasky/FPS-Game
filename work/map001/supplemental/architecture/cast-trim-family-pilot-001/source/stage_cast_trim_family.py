"""One exact prior native receiver host for the three coherent first-pass cast trims."""
import sys,json,hashlib,shutil,math
from pathlib import Path
D=Path(__file__).resolve().parents[1];base=Path(sys.argv[1]).resolve();stock=Path(sys.argv[2]).resolve();host=Path(sys.argv[3]).resolve();assert not host.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=json.loads((D/'source/family-recipe.json').read_text())
# Exact prior old source material stock pins and original actual Ridgemere scene.
old=base.parent/'stringcourse-003/work/map001/assets/01/A-ARCHITECTURAL_TRIM-003/r1-kingsgate/source/existing-stock-lock.json'
oldlock=json.loads(old.read_text())
for p,e in oldlock['materials'].items():
 if p.startswith('MAT_URB_Concrete_Cast') or 'TEX_URB_Concrete_Cast_001' in p:
  assert sha(stock/p)==e['sha256']
r='assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn'
assert sha(stock/r)=='79f627a8e41b12dceb4b69d91054773a4b31ce83e9a2bc6f9c56d5f7ae9fc623'
host_lock={}
for p in stock.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(stock)
 if '.godot'in q.parts or p.suffix in ['.log','.unwrap_cache']:continue
 if q.parts[0]not in ['assets','textures'] and p.name not in ['project.godot','MAT_URB_Concrete_Cast_001.tres','MAT_URB_Plaster_Painted_001.tres','MAT_URB_Stone_Plinth_001.tres']:continue
 # Preserve exact dependencies; no previous newly staged Kingsgate kit needed (fixture only original Ridgemere).
 if 'A-ARCHITECTURAL_TRIM-003' in q.parts:continue
 dst=host/q;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
 if p.suffix not in ['.import','.uid']:host_lock[str(q)]={'sha256':sha(dst),'bytes':dst.stat().st_size}
scene='[gd_scene format=3]\n[ext_resource type="PackedScene" path="res://'+r+'" id="wall"]\n'
source_ids={}
for a in j['assets']:
 id=a['id'];n=a['name'];src=base/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native'
 g=json.loads((src/'geometry.json').read_text());dest=host/'assets/map001/architecture'/id/n;dest.mkdir(parents=True)
 for tier,role in g['roles'].items():assert sha(src/role['file'])==role['sha256'];shutil.copy2(src/role['file'],dest/role['file'])
 shutil.copy2(src/g['prefab'],dest/g['prefab'])
 source_ids[id]={'prefab':'res://'+str((dest/g['prefab']).relative_to(host)),'geometry':g,'installations':a['installations']}
 scene+=f'[ext_resource type="PackedScene" path="{source_ids[id]["prefab"]}" id="{id}"]\n'
scene+='[node name="CastTrimDraftFamily" type="Node3D"]\nmetadata/scope = "Three actual first-pass cast trims on unmodified original wall; detached diagnostic only."\n[node name="OriginalRidgemere" parent="." instance=ExtResource("wall")]\n'
for a in j['assets']:
 for i,(x,y)in enumerate(a['installations']):
  scene+=f'[node name="Trim{a["id"][-3:]}_{i}" parent="." instance=ExtResource("{a["id"]}")]\nposition = Vector3({x},{y},{j["seat_z_m"]})\n'
def cam(n,at,target,FOV):
 d=[target[i]-at[i]for i in range(3)];rx=math.atan2(d[1],math.hypot(d[0],d[2]));ry=math.atan2(-d[0],-d[2])
 return f'[node name="{n}" type="Camera3D" parent="."]\nposition = Vector3({",".join(map(str,at))})\nrotation = Vector3({rx},{ry},0)\nfov = {FOV}\nnear = 0.015\nfar = 30.0\n'
scene+=cam('Eye',(2.0,1.55,4.0),(2.,1.55,.27),54)+cam('CorniceEye',(2.0,2.48,1.25),(2,2.85,.3),58)+cam('ShaftEye',(3.24,1.55,.9),(3.61,1.65,.30),50)+cam('ApronEye',(1.55,.6,.97),(1.45,.45,.30),48)
f=host/'PF_CastTrimFamilyActualReceiver.tscn';f.write_text(scene);(D/'fixtures'/f.name).write_text(scene)
(host/'cast-trim-family-expected.json').write_text(json.dumps(source_ids,indent=2)+'\n')
(D/'source/exact-shared-host-lock.json').write_text(json.dumps({'scope':'Shared actual source original receiver/material host; no stock bodies copied into new output assets. Local isolated host only.','old_source_lock_sha256':sha(old),'original_wall_sha256':sha(stock/r),'shared_source_files':host_lock},indent=2)+'\n')
print('staged',len(host_lock),'exact existing source files and 6 new meshes, 3 distinct native prefabs')
