from pathlib import Path
import hashlib,shutil,json,sys
B,H=map(lambda p:Path(p).resolve(),sys.argv[1:]);S=Path(__file__).resolve().parents[1];C=S/'checks';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=B/'work/map001/assets/01/A-FLOOR-004';old=a/'r1-first-pass-westerleighcutstoneslabfloor/native';new=a/'r11-first-pass-westerleighcutstoneslabfloor/native';g0=json.loads((old/'geometry.json').read_text());g=json.loads((new/'geometry.json').read_text());p=H/'assets/map001/architecture/A-FLOOR-004/WesterleighCutStoneSlabFloor'
assert len(g0['recipe']['rows'])==5 and len(g['recipe']['rows'])==4
for oldrole,r in g0['roles'].items():assert sha(p/r['file'])==r['sha256']
for role,r in g['roles'].items():
 assert sha(new/r['file'])==r['sha256'];shutil.copy2(new/r['file'],p/r['file'])
assert sha(p/g0['prefab'])==g0['prefab_sha256'];assert sha(new/g['prefab'])==g['prefab_sha256']==g0['prefab_sha256']
# Corrected source folder has its own actual standalone native prefab and meshes (no runtime path aliases).
shutil.copy2(new/g['prefab'],p/g['prefab'])
e=H/'floor-family-expected.json';d=json.loads(e.read_text());assert d['A-FLOOR-004']['prefab_sha256']==g0['prefab_sha256'];d['A-FLOOR-004']=g;e.write_text(json.dumps(d,indent=2)+'\n')
(C/'stone-r11-corrected-footprint-custody.json').write_text(json.dumps({'scope':'Correction removes unintended fifth .5m row. R1 physically failed strict footprint 1208/1229. No concrete/wood mutation, exact corrected independent native prefab present, no runtime alias. Old source remains for audit and deliberately not loaded in default fixture.','old_geometry_sha256':{k:v['sha256']for k,v in g0['roles'].items()},'new_geometry_sha256':{k:v['sha256']for k,v in g['roles'].items()},'prefab_sha256':g['prefab_sha256']},indent=2)+'\n')
