"""Accept original staged file root laid out per Overcourt pins and exact original Overcourt light resources.
Authorize a new isolated native import; never edit project/live game. Allow Godot to regenerate only
missing importer bookkeeping .import and .gd.uid. Record every deviation from earlier archival import metadata."""
import sys,hashlib,json,os,subprocess,shutil,tempfile
from pathlib import Path
r=Path(__file__).resolve().parents[1];r1=r.parent/'r1';inp,donor=map(lambda v:Path(v).resolve(),sys.argv[1:3])
pin=json.loads((inp/'overcourt/r2/evidence/native-original-receiver-pins.json').read_text())['files']
with tempfile.TemporaryDirectory(prefix='marshbank-dressed-') as td:
 h=Path(td);original=[];deferred=[]
 for key,rec in pin.items():
  f=donor/key
  if not f.exists():
   assert key.endswith(('.import','.gd.uid')),('missing actual original asset',key);deferred.append(key);continue
  b=f.read_bytes();assert len(b)==rec['bytes'] and hashlib.sha256(b).hexdigest()==rec['sha256'],key
  d=h/key;d.parent.mkdir(exist_ok=True,parents=True);d.write_bytes(b);original.append(key)
 for tag in ['r1','r2']:
  shutil.copytree(inp/'overcourt'/tag/'production',h/'profiles'/tag/'production')
 for asset in [r1,r]:shutil.copytree(asset/'production',h/'work/map001/assets/06/M-HAZE-002'/asset.name/'production')
 shutil.copy(inp/'overcourt/r1/inspection/receiver-fixture.tscn',h/'receiver-fixture.tscn');shutil.copy(r/'inspection/in_original_prefabs.gd',h/'probe.gd')
 (h/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Detached full original registered courtyard plus Marshbank"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 e=os.environ.copy();e.update({'DRESSED_ROOT':'res://work/map001/assets/06/M-HAZE-002','DRESSED_OUT':str(r/'evidence/full-original-instances.json')})
 for v in ['CACHE','DATA','CONFIG','RUNTIME']:
  d=h/v;d.mkdir(0o700);e['XDG_'+v+('_DIR' if v=='RUNTIME' else '_HOME')]=str(d)
 for opt in [['--editor','--import'],['--script','res://probe.gd','--quit-after','240']]:
  z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',td,*opt],env=e,capture_output=True,text=True,timeout=240);full=z.stdout+z.stderr
  if z.returncode or 'ERROR:' in full:raise RuntimeError(full[-8500:])
 regenerated=[]
 for key in deferred:
  p=h/key;regenerated.append({'path':key,'was_regenerated':p.is_file(),'matches_historical_metadata':p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==pin[key]['sha256']})
 (r/'evidence/dressed-donor-import-custody.json').write_text(json.dumps({'actual_project_bodies_copied_byte_for_byte':original,'original_file_count':len(original),'missing_originals_were_only_editable_importer_bookkeeping':True,'importer_bookkeeping':regenerated,'scope':'Actual original authored assets, frames, colliders, runtime scripts and materials were required at exact pinned bytes. Only original .import/.gd.uid entries reported separately may be locally reimported instead of matching old editor-cache metadata.'},indent=2)+'\n')
 print((r/'evidence/full-original-instances.json').read_text(),flush=True)
