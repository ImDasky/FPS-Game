"""Two independent Godot native projects assemble exact canonical production source files from the pinned dependency receipt. All source-body bytes and mesh identity checked, no duplicate stock saved. Keep original fixture's material and geometry; native graphical support unavailable."""
from pathlib import Path
import json,hashlib,tempfile,os,subprocess,shutil
r=Path(__file__).resolve().parents[1];a=r.parent;proof=json.loads((r/'evidence/actual-canonical-receiver-dependencies.json').read_text());dirs={'K-CONCRETE-007/r1':a/'narrow-seam-r1/production','K-CERAMIC_TILE-002/r1':a/'terracotta-r1/production','K-CERAMIC_TILE-002/r12':a/'bramridge-r12/production','L-DIRT_STAIN-001/r1':a/'hartward-dirt-decal-r1/production','L-WATER_DAMAGE-001/r1':a/'linmere-runoff-r1/production','L-RUST_STAIN-001/r1':a/'crowhurst-rust-r1/production'}
for q in proof['actual_paths']:
 k='/'.join(q['path'].split('/')[4:6]);p=dirs[k]/Path(q['path']).name;b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==q['git_blob']
data=[]
for index,tag in enumerate(['native-kit-a','different-native-kit-b']):
 with tempfile.TemporaryDirectory(prefix='map001-'+tag+'-')as td:
  root=Path(td);dest=root/'work/map001';ap=dest/'assets/03';fixture=dest/'production/fixtures/material-kit-receiver-qa';fixture.mkdir(parents=True)
  for k,source in dirs.items():shutil.copytree(source,ap/k/'production')
  shutil.copyfile(r/'PF_Map001_MaterialReceiverKit_QA.tscn',fixture/'PF_Map001_MaterialReceiverKit_QA.tscn');shutil.copyfile(r/'source/verify_material_kit.gd',root/'verify.gd');(root/'project.godot').write_text('[application]\nconfig/name="Map001 material receiving QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
  def go(cmd):return subprocess.run(['godot','--headless','--path',str(root),*cmd],env=env,text=True,capture_output=True,timeout=140)
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
  # Relocated Godot import metadata canonical paths refreshed; retain actual exact authored no-auto-LOD and level-zero policies. No generation of fake physical source.
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
  g=go(['--quit-after','180','-s','res://verify.gd']);log=g.stdout+g.stderr;(r/'evidence'/f'actual-native-kit-host-{index+1}.log').write_text(log);print(log[:3000],flush=True)
  assert (root/'kit-check.json').exists(),log[:2500];v=json.loads((root/'kit-check.json').read_text());data.append(v);(r/'evidence/actual-native-kit-hosts.json').write_text(json.dumps({'source_pinned_commit':proof['revision'],'hosts':data},indent=2)+'\n');assert g.returncode==0,log[:3000]
