from pathlib import Path
import sys,json,hashlib,shutil,math
D=Path(__file__).resolve().parents[1];base,old,host=map(lambda p:Path(p).resolve(),sys.argv[1:4]);assert not host.exists()
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
RP='assets/map001/architecture/A-WALL-007/PF_URB_RidgemereTwinSashResidence_007.tscn';WP='assets/map001/architecture/A-WALL-008/PF_URB_WicklowRecessedApartmentEntry_008.tscn'
SW='D-SIDEWALK-001.tscn'
pins={RP:'79f627a8e41b12dceb4b69d91054773a4b31ce83e9a2bc6f9c56d5f7ae9fc623',WP:'95d3a904544cf863c62127fb9e28e26b382a562db66ca162a706847b0d03f1a7',SW:'b6fde944320761accd1a1b9e2eb8d62f45d06b6025eb2a306e646f0aa896c2f3','MAT_URB_Concrete_Cast_001.tres':'159433deb628f69d17aed961e008c7e8cdbf0363b1ca5fed6f20bb3da5701927'}
assert all(sha(old/p)==s for p,s in pins.items())
R=json.loads((D/'source/foundation-recipe.json').read_text())
roots=['assets/map001/architecture/'+x for x in ['A-WALL-007','A-WALL-008','A-WALL-006','A-DOOR_FRAME-002']]
files=[]
for p in old.rglob('*'):
 if not p.is_file():continue
 q=p.relative_to(old);s=str(q)
 if '.godot' in q.parts or p.suffix in ['.unwrap_cache','.log']:continue
 if any(s.startswith(x+'/') for x in roots) or (q.parts[0]=='textures' and any(x in p.name for x in ['TEX_URB_Concrete_Cast','TEX_URB_Plaster_Painted','TEX_URB_Stone_Plinth'])) or len(q.parts)==1 and (p.name=='project.godot'or p.name.startswith('D-SIDEWALK-001')or p.name.startswith('sidewalk_lod.gd')or p.name.startswith('MAT_URB_')):
  files.append(p)
lock={}
for p in files:
 q=p.relative_to(old);t=host/q;t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,t)
 if p.suffix not in ['.import','.uid']:lock[str(q)]={'sha256':sha(t),'bytes':t.stat().st_size}
data={}
scene='[gd_scene format=3]\n'+f'[ext_resource type="PackedScene" path="res://{RP}" id="R"]\n[ext_resource type="PackedScene" path="res://{WP}" id="W"]\n[ext_resource type="PackedScene" path="res://{SW}" id="S"]\n'
for a in R['assets']:
 id=a['id'];name=a['name'];src=base/'work/map001/assets/01'/id/('r1-first-pass-'+name.lower())/'native';g=json.loads((src/'geometry.json').read_text());dest=host/'assets/map001/architecture'/id/name;dest.mkdir(parents=True)
 for tier,r in g['roles'].items():assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dest/r['file'])
 shutil.copy2(src/g['prefab'],dest/g['prefab'])
 path='res://'+str((dest/g['prefab']).relative_to(host));scene+=f'[ext_resource type="PackedScene" path="{path}" id="{id}"]\n';data[id]=g
scene+='[node name="FoundationDraftActualReceiver" type="Node3D"]\nmetadata/scope = "Detached original exact grade support diagnostic. No original asset modified."\n'
def instance(name,ext,pos,yaw=0):
 return f'[node name="{name}" parent="." instance=ExtResource("{ext}")]\nposition = Vector3({",".join(map(str,pos))})\nrotation = Vector3(0,{yaw},0)\n'
for rootname,ext,pos,yaw in [('StraightWall','R',[0,0,0],0),('EntryWall','W',[8,0,0],0),('CornerFront','R',[16,0,0],0),('CornerSide','R',[20,0,0],math.pi/2),('StraightWalk','S',[0,-.1,.05],-math.pi/2),('EntryWalk','S',[8,-.1,.05],-math.pi/2),('CornerWalk','S',[16,-.1,.05],-math.pi/2)]:
 scene+=instance(rootname,ext,pos,yaw)
for a in R['assets']:
 for i,pos in enumerate(a['installations']):scene+=instance(a['id'][-3:]+'_'+str(i),a['id'],pos)
f=host/'PF_FoundationDraftActualReceiver.tscn';f.write_text(scene);(D/'fixtures'/f.name).write_text(scene)
(host/'foundation-family-expected.json').write_text(json.dumps(data,indent=2)+'\n')
(D/'source/exact-original-support-lock.json').write_text(json.dumps({'scope':'Exact existing original actual native receiver, threshold, sidewalk, material sources. No old GLB or stock duplicated to new outputs; this is local isolated staging only.','required_identity_pins':pins,'exact_original_staged_files':lock},indent=2)+'\n')
print('Staged distinct new actual foundation prefabs, 6 new meshes, exact existing support source files',len(lock))
