"""Actually regenerate only the new R2 OBJ and native prefab in an empty temporary build from fresh exact delta and exact previously saved R1 source. No copied production outputs or new durable binary."""
from pathlib import Path
import tempfile,zipfile,hashlib,json,sys,subprocess
r=Path(__file__).resolve().parents[1];p=r.parent;src=p/'tallowick-r2-fresh-readback/Map001-Tallowick-R2-Localized-Actual-Lip-Source-Delta.zip';R1=p/'tallowick-r2-fresh-readback/canonical/K-BRICK-002/r1';sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();assert sha(src)=='ce9afbb779553bd967388a6587e899956b27eeee9ab118f39bbb1766df3a4736';original=p/'tallowick-source-fresh-readback/Map001-Tallowick-K-BRICK-002-R1-Compact-Complete-Actual-Buff-Brick-Source.zip';assert sha(original)=='cbcf756974aebd224eb6a9cd773587be3a3664a37c0035d4a886a11df4314a51';result=[]
with tempfile.TemporaryDirectory(prefix='tallowick-r2-cold-source-')as td:
 h=Path(td);(h/'source').mkdir();(h/'production').mkdir();(h/'evidence').mkdir()
 with zipfile.ZipFile(src)as z:
  assert z.testzip()is None;idx=json.loads(z.read('source-delta-index.json'));records={q['path']:q for q in idx['members']}
  for name in ['source/build_tallowick_r2_lip.py','source/build_r2_native_scene.py']:
   b=z.read(name);assert hashlib.sha256(b).hexdigest()==records[name]['sha256'];(h/name).write_bytes(b)
  expected={q:v for q,v in records.items()if q.startswith('production/')and not q.endswith('.import')}
 for script in ['build_tallowick_r2_lip.py','build_r2_native_scene.py']:
  a=subprocess.run([sys.executable,str(h/'source'/script),str(R1)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=180);print(a.stdout[-3500:],flush=True);assert a.returncode==0,a.stdout[-3000:]
 for name,q in expected.items():
  f=h/name;result.append({'path':name,'bytes':f.stat().st_size,'expected_sha256':q['sha256'],'regenerated_sha256':sha(f),'exact':sha(f)==q['sha256']and f.stat().st_size==q['bytes']})
 d={'scope':'Fresh exact R2 unique source + exact R1 required stock in empty temporary source build. No actual production bodies copied. Original R2 editable itself already exact preserved; not regenerated here.','checks':result,'exact':sum(q['exact']for q in result),'total':len(result),'exact_bytes':sum(q['bytes']for q in result if q['exact'])};(r/'evidence/actual-r2-cold-source-rebuild-exact.json').write_text(json.dumps(d,indent=2)+'\n');assert all(q['exact']for q in result),d;print('REBUILT',d['exact'],d['total'],d['exact_bytes'])
