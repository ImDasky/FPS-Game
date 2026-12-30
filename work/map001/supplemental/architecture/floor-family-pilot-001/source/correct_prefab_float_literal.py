from pathlib import Path
import sys,json,hashlib
B=Path(sys.argv[1]);S=Path(__file__).resolve().parents[1];H=B/'host';C=S/'checks';pins={}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for p in (B/'work/map001/assets/01').rglob('geometry.json'):
 g=json.loads(p.read_text());id=g['recipe']['id'];name=g['recipe']['name'];pf=p.parent/g['prefab'];old=sha(pf);assert old==g['prefab_sha256']
 q=C/(id+'-original-failed-prefab.tscn.txt');assert not q.exists();q.write_bytes(pf.read_bytes());assert sha(q)==old
 s=pf.read_text();assert s.count('Vector3(2,.15,2)')==1
 uf=s.replace('Vector3(2,.15,2)','Vector3(2,0.15,2)')
 pf.write_text(uf)
 host=H/'assets/map001/architecture'/id/name/pf.name
 assert sha(host)==old;host.write_bytes(pf.read_bytes());assert sha(host)==sha(pf)
 g['prefab_sha256']=sha(pf);g['preserved_original_failed_prefab_sha256']=old
 p.write_text(json.dumps(g,indent=2)+'\n');pins[id]={'failed_prefab_sha256':old,'corrected_prefab_sha256':sha(pf),'geometry_unchanged_sha256':[r['sha256']for r in g['roles'].values()]}
e={json.loads(p.read_text())['recipe']['id']:json.loads(p.read_text())for p in (B/'work/map001/assets/01').rglob('geometry.json')};(H/'floor-family-expected.json').write_text(json.dumps(e,indent=2)+'\n')
(C/'prefab-serialization-correction.json').write_text(json.dumps({'scope':'Godot requires 0.15 in scene constructor, not .15. Original native runtime parse failure preserved, old exact scene bodies retained in .txt evidence (never engine-loaded). No geometry/UV/material/collision dimensions changed; no raw alias risk.','pins':pins},indent=2)+'\n')
