from pathlib import Path
import json,hashlib,sys,shutil
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/floor-completion-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();data={};f=(H/'PF_FloorCompletionActualReceiver.tscn').read_text();diff={}
for a in R['assets']:
 id=a['id'];n=a['name'];old=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';src=old.parent.parent/('r11-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/(n+'R11');dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());og=json.loads((old/'geometry.json').read_text());g['runtime_name']=n+'R11';data[id]=g;diff[id]={}
 assert g['reused_original_source']==og['reused_original_source']
 for k,r in g['roles'].items():
  assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file']);eq=r['sha256']==og['roles'][k]['sha256'];assert eq==(k in ['DistantTile','Treads']);diff[id][k]={'old_sha':og['roles'][k]['sha256'],'new_sha':r['sha256'],'old_triangles':og['roles'][k]['triangles'],'new_triangles':r['triangles'],'exact_unchanged':eq}
 (src/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');shutil.copy2(src/g['prefab'],dst/g['prefab']);f=f.replace('/'+id+'/'+n+'/', '/'+id+'/'+n+'R11/')
p=H/'PF_FloorCompletionActualReceiverR11.tscn';p.write_text(f);(D/'fixtures'/p.name).write_text(f);(H/'floor-completion-expected-r11.json').write_text(json.dumps(data,indent=2)+'\n');(D/'checks/r11-actual-source-diff.json').write_text(json.dumps(diff,indent=2)+'\n')
