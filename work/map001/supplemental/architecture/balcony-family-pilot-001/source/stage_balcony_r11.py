from pathlib import Path
import json,sys,hashlib,shutil
B=Path(sys.argv[1]).resolve();H=B/'host';D=Path(__file__).resolve().parents[1];R=json.loads((D/'source/balcony-family-recipe.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();data={};f=(H/'PF_BalconyFamilyActualReceiver.tscn').read_text();revisions={}
for a in R['assets']:
 n=a['name'];id=a['id'];orig=B/'work/map001/assets/01'/id/('r1-first-pass-'+n.lower())/'native';src=orig.parent.parent/('r11-first-pass-'+n.lower())/'native';dst=H/'assets/map001/architecture'/id/(n+'R11');dst.mkdir(parents=True);g=json.loads((src/'geometry.json').read_text());old=json.loads((orig/'geometry.json').read_text());g['runtime_name']=n+'R11';data[id]=g;rows={}
 for rec,oldrec in [(g,old)]+([(g['terminal'],old['terminal'])]if 'terminal'in g else []):
  for k,r in rec['roles'].items():
   assert sha(src/r['file'])==r['sha256'];shutil.copy2(src/r['file'],dst/r['file']);eq=r['sha256']==oldrec['roles'][k]['sha256'];rows[k]={'old_sha':oldrec['roles'][k]['sha256'],'new_sha':r['sha256'],'unchanged':eq}
   assert eq==(k not in ['Rail','TerminalCap'])
  shutil.copy2(src/rec['prefab'],dst/rec['prefab']);assert sha(src/rec['prefab'])==rec['prefab_sha256']
 (src/'geometry.json').write_text(json.dumps(g,indent=2)+'\n');revisions[id]=rows;f=f.replace('/'+id+'/'+n+'/', '/'+id+'/'+n+'R11/')
p=H/'PF_BalconyFamilyActualReceiverR11.tscn';p.write_text(f);(D/'fixtures'/p.name).write_text(f);(H/'balcony-family-expected-r11.json').write_text(json.dumps(data,indent=2)+'\n');(D/'checks/r11-exact-source-revision-diff.json').write_text(json.dumps(revisions,indent=2)+'\n')
