#!/usr/bin/env python3
"""Exact cold source staging plus standard Godot resource closure, batch or separate.
The caller supplies a pinned input manifest. All hosts are new, never edit existing stock.
No renderer override, gameplay, mesh/visual QA, or native graphical budget claim.
"""
from pathlib import Path,PurePosixPath
import argparse,hashlib,json,re,subprocess,time,shutil,sys
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
HERE=Path(__file__).resolve().parent
def safe(path):
 p=PurePosixPath(path)
 if p.is_absolute() or '..' in p.parts or not p.parts or path.startswith('res://'):raise ValueError(f'unsafe relative path: {path}')
 return p
def source_bytes(row,root):
 # Prefer a canonical actual checkout file with exact bytes; a verified local archive reconstruction is an alternate.
 choices=[row.get('canonical_repository_path'),row.get('source_local_path')]
 for q in choices:
  if not q:continue
  p=(root/safe(q)).resolve()
  if not p.is_relative_to(root) or not p.is_file():continue
  b=p.read_bytes()
  if len(b)==row['bytes'] and H(b)==row['sha256'] and G(b)==row['git_blob_sha1']:return b,str(p.relative_to(root))
 raise ValueError(f"no exact pinned body in approved source root: {row['native_path']} ({choices})")
def run(cmd,log):
 tic=time.perf_counter()
 p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=False,check=False)
 log.write_bytes(p.stdout)
 t=time.perf_counter()-tic
 # Preserve actual diagnostics; ANSI editor codes are harmless, explicit errors are not.
 lines=p.stdout.decode(errors="replace").splitlines()
 errors=[x for x in lines if re.search(r'\b(?:SCRIPT )?ERROR:',x)]
 return {'exit_code':p.returncode,'wall_s':round(t,6),'error_lines':errors,'log_sha256':H(p.stdout)}
def main():
 p=argparse.ArgumentParser(__doc__);p.add_argument('--manifest',type=Path,required=True);p.add_argument('--source-root',type=Path,required=True);p.add_argument('--run-dir',type=Path,required=True);p.add_argument('--mode',choices=['batch','separate','both'],default='both');p.add_argument('--godot',default='godot');a=p.parse_args()
 root=a.source_root.resolve();dest=a.run_dir.resolve()
 if not dest.is_relative_to(root):raise SystemExit('run-dir must be under approved source workspace')
 if dest.exists():raise SystemExit('new isolated run-dir required; existing folders never overwritten')
 data=json.loads(a.manifest.read_text());assets=data['assets'];body_rows=data['files']
 ids=[x['asset_id'] for x in assets]
 if len(ids)!=len(set(ids)):raise SystemExit('duplicate candidate slot')
 tic=time.perf_counter()
 cfg=data['project_config']['exact_text'].encode('utf-8')
 assert H(cfg)==data['project_config']['sha256'] and G(cfg)==data['project_config']['git_blob_sha1']
 by_native={};body_cache={};source_paths={}
 for row in body_rows:
  n=str(safe(row['native_path']))
  if n in by_native and by_native[n]['sha256']!=row['sha256']:raise SystemExit(f"conflicting native destination {n}")
  if n in by_native:continue
  by_native[n]=row
  body_cache[n],source_paths[n]=source_bytes(row,root)
 for x in assets:
  if x['root_scene'] not in x['required_source_files'] or x['root_scene'] not in by_native:raise SystemExit(f"no pinned root {x['asset_id']}")
  if any(n not in by_native for n in x['required_source_files']):raise SystemExit(f"missing preflight source {x['asset_id']}")
  if any(n not in x['required_source_files'] for n in x['expected_native_resources']):raise SystemExit(f"missing explicit expected resource source {x['asset_id']}")
 preflight=round(time.perf_counter()-tic,6)
 dest.mkdir(parents=True)
 version=subprocess.check_output([a.godot,'--version'],text=True).strip()
 probe=(HERE/'native_resource_closure.gd').read_bytes()
 def host(label,slots):
  s=time.perf_counter();h=dest/label;h.mkdir()
  paths=sorted({p for x in slots for p in x['required_source_files']})
  for n in paths:
   target=h/safe(n);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(body_cache[n])
  (h/'project.godot').write_bytes(cfg)
  (h/'native_resource_closure.gd').write_bytes(probe)
  payload={'assets':[{'asset_id':x['asset_id'],'revision':x['revision'],'root_scene':'res://'+x['root_scene'],'expected_native_resources':['res://'+n for n in x['expected_native_resources']]} for x in slots]}
  (h/'input.json').write_text(json.dumps(payload,indent=2)+'\n')
  assert not (h/'.godot').exists()
  stage=round(time.perf_counter()-s,6)
  imp=run([a.godot,'--headless','--path',str(h),'--editor','--import','res://'+slots[0]['root_scene']],h/'import.log')
  call=run([a.godot,'--headless','--path',str(h),'--script','res://native_resource_closure.gd','--',str(h/'input.json'),str(h/'native.json')],h/'native.log')
  actual=json.loads((h/'native.json').read_text()) if (h/'native.json').is_file() else {'assets':[],'failure_count':1}
  raw_diffs=[];sidecar_diffs=[]
  for n in paths:
   f=h/safe(n);actual_sha=H(f.read_bytes()) if f.is_file() else None
   if actual_sha!=by_native[n]['sha256']:
    row={'native_path':n,'expected':by_native[n]['sha256'],'post_import':actual_sha}
    (sidecar_diffs if n.endswith('.import') else raw_diffs).append(row)
  ok=(imp['exit_code']==call['exit_code']==0 and not imp['error_lines'] and not call['error_lines'] and not raw_diffs and actual['failure_count']==0 and len(actual['assets'])==len(slots) and all(x['source_resource_check_status']=='PASS' for x in actual['assets']))
  return {'host':label,'asset_slots':[x['asset_id'] for x in slots],'cold_staged_source_files':len(paths),'cold_staged_source_bytes':sum(by_native[n]['bytes'] for n in paths),'stage_wall_s':stage,'standard_editor_import':imp,'standard_native_resource_probe':call,'actual_source_raw_body_changes':raw_diffs,'actual_import_metadata_rewrites':sidecar_diffs,'native':actual,'success':ok,'host_total_wall_s':round(time.perf_counter()-s,6)}
 runs=[]
 if a.mode in ('batch','both'):runs.append(host('batch',assets))
 if a.mode in ('separate','both'):
  for n,x in enumerate(assets):runs.append(host(f"separate-{n+1:02d}-{x['asset_id']}",[x]))
 cmp={}
 if a.mode=='both':
  batch=runs[0];ind=runs[1:]
  batch_assets={v['asset_id']:v for v in batch['native'].get('assets',[])}
  cmp['per_asset_native_records_exact']={v['asset_id']:v==batch_assets.get(v['asset_id']) for q in ind for v in q['native'].get('assets',[])}
  cmp['all_assets_native_records_exact']=len(cmp['per_asset_native_records_exact'])==len(assets) and all(cmp['per_asset_native_records_exact'].values())
  for k in ['stage_wall_s','host_total_wall_s','cold_staged_source_files','cold_staged_source_bytes']:
   cmp[k]={'batch':batch[k],'separate_total':round(sum(x[k] for x in ind),6)}
  for k in ['standard_editor_import','standard_native_resource_probe']:
   cmp[k+'_wall_s']={'batch':batch[k]['wall_s'],'separate_total':round(sum(x[k]['wall_s'] for x in ind),6)}
  cmp['batch_vs_separate_wall_time_ratio']=round(sum(x['host_total_wall_s'] for x in ind)/batch['host_total_wall_s'],4)
 report={'scope':'Exact original candidate source cold standard Godot editor imports and native resource closure only. Actual observed wall times, not frame time or AAA. Cold fresh .godot per host; OS page cache not controlled; batch then independent separate in same environment. No hardware raster. Reusing exact raw stock avoids changing asset decisions.','input_manifest_sha256':H(a.manifest.read_bytes()),'native_probe_sha256':H(probe),'config_source_path':data['project_config']['canonical_repository_path'],'config_sha256':H(cfg),'native_binary':version,'actual_preflight_unique_native_paths':len(by_native),'actual_preflight_wall_s':preflight,'source_resolution':source_paths,'run_order':a.mode,'runs':runs,'comparison':cmp,'all_runs_success':all(x['success'] for x in runs) and (a.mode!='both' or cmp['all_assets_native_records_exact'])}
 (dest/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({'run_count':len(runs),'success':report['all_runs_success'],'comparison':cmp,'report':str(dest/'report.json')},indent=2))
 return 0 if report['all_runs_success'] else 2
if __name__=='__main__':sys.exit(main())
