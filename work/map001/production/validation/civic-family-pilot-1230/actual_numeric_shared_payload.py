"""Existing exact same shared stock data, read-only temporary native CPU import comparison. No runtime import policy changed or graphical result claimed."""
from pathlib import Path
import tempfile,os,subprocess,json,hashlib,shutil
r=Path(__file__).resolve().parent;d=json.loads((r/'pilot-material-source-identity-and-usage.json').read_text());usage=d['actual_registered_runtime_path_usage']
stock=[q for q in d['registered_donors']if usage.get(q['godot_path'],0)>1];assert len(stock)==6
out={}
for mode in ['existing_host_no_mips','candidate_lossless_mips_QA_only']:
 with tempfile.TemporaryDirectory(prefix='map001-civic-shared-image-qa-')as td:
  root=Path(td);dest=root/'shared';dest.mkdir();names=[];freq={}
  for q in stock:
   p=Path(q['exact_local_path']);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256'];(dest/p.name).write_bytes(b);names.append(p.name);freq[p.name]=usage[q['godot_path']]
   s=Path(q['local_host_import_metadata']).read_text();assert 'compress/mode=0'in s and 'mipmaps/generate=false'in s
   if mode=='candidate_lossless_mips_QA_only':s=s.replace('mipmaps/generate=false','mipmaps/generate=true')
   (dest/(p.name+'.import')).write_text(s)
  (root/'names.json').write_text(json.dumps(names));shutil.copyfile(r/'measure_shared_texture_payload.gd',root/'measure.gd')
  (root/'project.godot').write_text('[application]\nconfig/name="Map001 shared stock payload QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
  def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=120)
  for _ in range(2):
   x=go(['--editor','--import','--quit']);log=x.stdout+x.stderr;assert x.returncode==0 and 'ERROR:'not in log,log[-3000:]
  x=go(['--quit-after','180','-s','res://measure.gd']);log=x.stdout+x.stderr;assert x.returncode==0 and 'ERROR:'not in log and (root/'output.json').exists(),log;print(mode,log,flush=True)
  rows=json.loads((root/'output.json').read_text())
  for q in rows:
   expect=mode=='candidate_lossless_mips_QA_only';assert (q['mipmap_count']>0)==expect and q['native_level_zero_rgb_exact'];q['actual_registered_scene_source_usage_count']=freq[q['name']];q['counterfactual_one_separate_texture_resource_per_using_asset_bytes']=q['decoded_image_data_bytes']*freq[q['name']]
  unique=sum(q['decoded_image_data_bytes']for q in rows);dup=sum(q['counterfactual_one_separate_texture_resource_per_using_asset_bytes']for q in rows)
  out[mode]={'rows':rows,'shared_unique_decoded_image_data_bytes':unique,'per_asset_duplicate_resource_counterfactual_bytes':dup,'avoided_counterfactual_duplicate_bytes':dup-unique,'avoidance_fraction':1-unique/dup}
  (r/(mode+'.log')).write_text(log)
report={'scope':'Actual Godot4.8 dummy/headless Image payload import. Baseline uses exact observed retained local host policy; proposed lossless mip policy modified ONLY disposable copy. Canonical shared source images are remote exact, common .import paths absent at pin. Counterfactual one separately installed identical resource per using asset contrasted with one shared canonical path; no observed runtime VRAM/frame-time, rendering or asset edits.','engine':'Godot4.8','modes':out}
(r/'actual-shared-texture-payload.json').write_text(json.dumps(report,indent=2)+'\n')
print(out['existing_host_no_mips']['shared_unique_decoded_image_data_bytes'],out['existing_host_no_mips']['per_asset_duplicate_resource_counterfactual_bytes'],out['candidate_lossless_mips_QA_only']['shared_unique_decoded_image_data_bytes'],out['candidate_lossless_mips_QA_only']['per_asset_duplicate_resource_counterfactual_bytes'])
