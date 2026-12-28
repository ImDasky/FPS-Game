"""Detached receiver recheck; original Neris/stage_pair.py and all project sources unchanged.
Arguments: original Neris root, actual A-ROOF-002 root, Concrete040 host, Asphalt033 host, output.
Hashes every real native input. If the four archived Asphalt importer sidecars are absent, reports the four
differences instead of saying original-stage parity; uses the available import config as a clearly separate witness.
Original texture map and native asset bodies are always required to be exact.
"""
from pathlib import Path
import json,hashlib,os,shutil,tempfile,subprocess,sys
n,r,c,a,out=map(lambda p:Path(p).resolve(),sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest(); pin=json.loads((n/'evidence/fixture-external-hashes.json').read_text());actual=[];alt=[]
def promote(base,src,dst,h,allow=False):
 p=base/src; assert p.is_file(),p
 v=H(p);item=dict(source=str(src),fixture=str(dst),sha256=v,historical_sha256=h,bytes=p.stat().st_size)
 if v!=h:
  assert allow,(p,v,h);alt.append(item)
 actual.append((p,dst,item))
for f,h in pin['roof_native'].items():promote(r/'source/native',f,Path('receivers/cop')/f,h)
for f,h in json.loads((r/'source/shared-material.lock.json').read_text())['files'].items():
 s=Path(f.removeprefix('production/'));promote(c,s,s,h)
for f,h in pin['asphalt'].items():promote(a,f,Path(f),h,allow=f.endswith('.png.import'))
assert len(alt) in (0,4)
osource=n/'inspection/check_receivers.gd'
for lab,deep in [('primary','near/quiet/neris'),('relocated','room/engineering/cap/effect/neris')]:
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp);dest=d/deep;shutil.copytree(n/'production',dest/'production');shutil.copytree(n/'inspection',dest/'inspection')
  for f,p,row in actual:
   q=d/p;q.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,q);assert H(q)==row['sha256']
  (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Neris actual source-to-receiver replay"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n[threading]\nworker_pool/max_threads=2\n')
  env=os.environ|{'NERIS_HOME':'res://'+deep,'NERIS_RECEIPT':str(out/(lab+'-received.json')),'NERIS_EXPORT':str(out)if lab=='primary'else''}
  for k in ['CACHE','DATA','CONFIG','RUNTIME']:
   ss=d/('xdg-'+k.lower());ss.mkdir();env['XDG_'+k+('_DIR'if k=='RUNTIME'else'_HOME')]=str(ss)
  for flags in [['--editor','--import'],['--quit-after','480','--fixed-fps','60','--script','res://'+deep+'/inspection/check_receivers.gd']]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(d),*flags],text=True,capture_output=True,env=env,timeout=100);o=z.stdout+z.stderr
   if z.returncode or 'ERROR:'in o:raise RuntimeError(o[-4800:])
  original=n/'evidence'/(lab+'-attached-case.json');j=json.loads((out/(lab+'-received.json')).read_text());assert not j['failures']
  if original.is_file():assert original.read_bytes()==(out/(lab+'-received.json')).read_bytes()
assert (out/'primary-received.json').read_bytes()==(out/'relocated-received.json').read_bytes()
record={'scope':'Two new isolated source-level native Godot tests against unchanged historical receiver script. Not a historical-staging replay because separate recovery envelope was unavailable, and no original-import or engine-pixel claim.','original_extra_arch_recovery_envelope_sha256_expected':pin['roof_receipt_sha'],'original_extra_arch_recovery_envelope_available':(r/'source-recovery-pins.json').is_file(),'identical_runtime_inputs':len(actual)-len(alt),'all_runtime_inputs':len(actual),'input_inventories':[z[2]for z in actual],'nonoriginal_import_sidecars':alt,'independent_source_check_sha256':H(osource),'both_receipts_sha256':H(out/'primary-received.json'),'study_arrays_sha256':H(out/'native-source-receiver.json'),'receipt':j}
(out/'source-to-receiver-replay.json').write_text(json.dumps(record,indent=2)+'\n');print(j['checks'],j['minimum_water_depth_under_largest_crest_m'],H(out/'primary-received.json'),len(actual),len(alt),flush=True)
