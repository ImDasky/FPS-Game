"""Cold source rebuild from independently fetched exact source archive. Copy only original four supplier bodies, scripts and metadata; regenerate all authored production bodies in temporary directory. No new durable binaries."""
from pathlib import Path
import tempfile,zipfile,hashlib,json,subprocess,sys
r=Path(__file__).resolve().parents[1];p=r.parent;zfile=p/'tallowick-source-fresh-readback/Map001-Tallowick-K-BRICK-002-R1-Compact-Complete-Actual-Buff-Brick-Source.zip';assert hashlib.sha256(zfile.read_bytes()).hexdigest()=='cbcf756974aebd224eb6a9cd773587be3a3664a37c0035d4a886a11df4314a51';results=[]
with tempfile.TemporaryDirectory(prefix='tallowick-source-cold-')as td:
 h=Path(td);(h/'production').mkdir();(h/'evidence').mkdir();(h/'source').mkdir()
 with zipfile.ZipFile(zfile)as z:
  assert z.testzip()is None;idx=json.loads(z.read('source-index.json'));records={q['path']:q for q in idx['members']};proof=json.loads(z.read('evidence/official-photography.json'));originals={'production/'+q['file']for q in proof['files'].values()};wanted=originals|{'source/build_tallowick.py','evidence/official-photography.json','README.md'}
  for name in wanted:
   data=z.read(name);assert hashlib.sha256(data).hexdigest()==records[name]['sha256'];(h/name).write_bytes(data)
  expected={name:q for name,q in records.items()if name.startswith('production/') and not name.endswith('.import')}
 n=subprocess.run([sys.executable,str(h/'source/build_tallowick.py')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=180);print(n.stdout[-2500:],flush=True);assert n.returncode==0,n.stdout[-3000:]
 for name,q in sorted(expected.items()):
  data=(h/name).read_bytes();a=hashlib.sha256(data).hexdigest();results.append({'path':name,'original_supplier_body':name in originals,'bytes':len(data),'actual_sha256':a,'expected_sha256':q['sha256'],'exact':a==q['sha256']and len(data)==q['bytes']})
 report={'scope':'Actual empty temporary recovery from independently fetched compact complete ZIP, exact source originals and real authored body recipes. Existing production meshes/materials not copied. Original .blend also preserved byte-exact in zip, not regenerated here.','source_archive_sha256':hashlib.sha256(zfile.read_bytes()).hexdigest(),'exact_all_runtime_and_source_bodies':sum(q['exact']for q in results),'total_bodies':len(results),'actual_exact_body_bytes':sum(q['bytes']for q in results if q['exact']),'regenerated_body_count':sum(q['exact']and not q['original_supplier_body']for q in results),'checks':results};(r/'evidence/actual-cold-source-rebuild-from-fresh-archive.json').write_text(json.dumps(report,indent=2)+'\n');assert all(q['exact']for q in results),report;print('REBUILD',report['exact_all_runtime_and_source_bodies'],report['total_bodies'],report['actual_exact_body_bytes'],report['regenerated_body_count'])
