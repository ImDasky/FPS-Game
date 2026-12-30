#!/usr/bin/env python3
"""Compare actual already-imported Godot cache bodies and importer params from batch/separate cold source runs.
Reads actual generated cache files; never changes source or publishes caches. Not geometry/collision/visual validation.
"""
import argparse,hashlib,json,re
from pathlib import Path,PurePosixPath
H=lambda b:hashlib.sha256(b).hexdigest()
def get_import(h,n):
 p=h/(n+'.import')
 if not p.is_file():raise ValueError(f'missing actual importer sidecar {h.name}/{n}')
 t=p.read_text()
 params=t.split('[params]',1)[-1] if '[params]' in t else ''
 names=set(re.findall(r'"res://(\.godot/imported/[^"]+)"',t))
 if not names:raise ValueError(f'no generated cache files referenced by {n}')
 bodies={}
 for s in sorted(names):
  p=PurePosixPath(s)
  if p.is_absolute() or '..' in p.parts:raise ValueError('unsafe cache path')
  f=h/p
  if not f.is_file():raise ValueError(f'actual generated cache body missing: {h.name}/{s}')
  bodies[s]={'bytes':f.stat().st_size,'sha256':H(f.read_bytes())}
 return {'importer_params_sha256':H(params.encode()),'generated_imported_bodies':bodies}
def main():
 a=argparse.ArgumentParser(__doc__);a.add_argument('--manifest',type=Path,required=True);a.add_argument('--benchmark-dir',type=Path,required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args();m=json.loads(x.manifest.read_text());r=json.loads((x.benchmark_dir/'report.json').read_text());assert r['all_runs_success'] and r['comparison']['all_assets_native_records_exact']
 rows=[];errors=[]
 for asset in m['assets']:
  individual=next(q['host'] for q in r['runs'][1:] if asset['asset_id'] in q['asset_slots'])
  for n in asset['expected_native_resources']:
   if Path(n).suffix.lower() not in {'.obj','.png','.jpg','.jpeg','.webp','.glb','.gltf','.wav','.ogg','.mp3'}:continue
   try:
    batch=get_import(x.benchmark_dir/'batch',n);single=get_import(x.benchmark_dir/individual,n)
    q={'asset_id':asset['asset_id'],'native_source_path':n,'actual_batch_importer_params_sha256':batch['importer_params_sha256'],'actual_batch_generated_cache_bodies':batch['generated_imported_bodies'],'actual_independent_params_exact':batch['importer_params_sha256']==single['importer_params_sha256'],'actual_independent_generated_cache_bodies_exact':batch['generated_imported_bodies']==single['generated_imported_bodies']}
    if not q['actual_independent_params_exact'] or not q['actual_independent_generated_cache_bodies_exact']:q['actual_independent_details']=single;errors.append('import difference '+asset['asset_id']+' '+n)
    rows.append(q)
   except Exception as e:errors.append(str(e))
 report={'scope':'Actual cache bytes and declared importer parameter body equality after the independent cold source runs. No GPU/native raster/geometry quality claim; never publish generated caches.','original_benchmark_report_sha256':H((x.benchmark_dir/'report.json').read_bytes()),'source_manifest_sha256':H(x.manifest.read_bytes()),'actual_imported_source_uses':len(rows),'identical_params':sum(q['actual_independent_params_exact'] for q in rows),'identical_generated_cache_bodies':sum(q['actual_independent_generated_cache_bodies_exact'] for q in rows),'errors':errors,'rows':rows}
 x.output.write_text(json.dumps(report,indent=2)+'\n');print('ACTUAL_IMPORTED_CACHE_IDENTITY',report['actual_imported_source_uses'],'params',report['identical_params'],'cache bytes',report['identical_generated_cache_bodies'],'failures',len(errors));return int(bool(errors))
if __name__=='__main__':raise SystemExit(main())
