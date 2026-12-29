"""Assess actual partial archive recoverability using a fresh readback of compact checkpoint, verified exact CC0 supplier originals, and a new empty temporary build directory. No new durable binary or claim of exact Blender .blend identity."""
import tempfile,zipfile,json,hashlib,subprocess,sys,os,shutil
from pathlib import Path
r=Path(__file__).resolve().parents[1];p=r.parent;zpath=p/'westmere-compact-fresh-readback/Map001-Westmere-R1-Compact-Actual-Mesh-Recovery-Checkpoint.zip';assert hashlib.sha256(zpath.read_bytes()).hexdigest()=='56649aa282a69e22b9c4d5709587898953d96d2d4506341f3edc2510ef8552a2';rec=json.loads((r/'evidence/exact-source-custody-recovery.json').read_text());expected={q['path']:q for q in rec['all_expected_actual_files'] if q['path'].startswith('production/') and not q['path'].endswith('.import')};report={'scope':'Exact regenerated production bodies from fresh compact archived recipes and publicly sourced same exact original bytes currently retained locally. Actual Blender .blend original identity and all private source payloads remain unavailable in compact archive. No paid storage/new durable binary.','compact_id':'libfile_59399ebe18e4819196c879841a5d08a9','compact_sha256':hashlib.sha256(zpath.read_bytes()).hexdigest(),'checks':[]}
with tempfile.TemporaryDirectory(prefix='westmere-cold-source-rebuild-')as tmp:
 root=Path(tmp);(root/'source').mkdir();(root/'evidence').mkdir();(root/'licensed').mkdir();(root/'production').mkdir()
 with zipfile.ZipFile(zpath)as z:
  assert z.testzip()is None
  for name in z.namelist():
   if name.startswith('source/')or name in ['evidence/official-photography.json','evidence/official-photography-4k.json','README.md']:
    dst=root/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(z.read(name))
 for fn in ['official-photography.json','official-photography-4k.json']:
  d=json.loads((root/'evidence'/fn).read_text())
  for x in d['files'].values():
   orig=r/'licensed'/x['file'];assert hashlib.sha256(orig.read_bytes()).hexdigest()==x['sha256'];(root/'licensed'/orig.name).symlink_to(orig)
 # Do not copy ANY production body from archive or current folder. Generate again from actual supplier and recipe.
 run=subprocess.run([sys.executable,str(root/'source/build_westmere.py')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=240);print(run.stdout[-3500:],flush=True);assert run.returncode==0,run.stdout[-3000:]
 for q,v in sorted(expected.items()):
  f=root/q;data=f.read_bytes();s=hashlib.sha256(data).hexdigest();report['checks'].append({'path':q,'expected_sha256':v['sha256'],'actual_sha256':s,'expected_bytes':v['bytes'],'actual_bytes':len(data),'exact':s==v['sha256']and len(data)==v['bytes']})
report['expected_actual_bodies']=len(expected);report['exact_bodies']=sum(x['exact']for x in report['checks']);report['actual_bytes']=sum(x['actual_bytes']for x in report['checks']);report['exact_bytes']=sum(x['actual_bytes']for x in report['checks']if x['exact']);(r/'evidence/compact-source-cold-rebuild-actual.json').write_text(json.dumps(report,indent=2)+'\n');print('REBUILD',report['exact_bodies'], '/',len(expected),report['exact_bytes'],report['actual_bytes'],flush=True)
