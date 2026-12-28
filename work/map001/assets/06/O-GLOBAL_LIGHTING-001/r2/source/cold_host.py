"""Cold native validation in two independently reconstructed project roots using exact existing receiver bytes. Pass architecture donor runtime dir, its original native Ashcombe dir, original street host."""
from pathlib import Path
import hashlib,sys,os,json,tempfile,shutil,subprocess
r=Path(__file__).resolve().parents[1];base=Path(sys.argv[1]).resolve();atlas,wall,street=map(lambda s:Path(s).resolve(),sys.argv[2:5]);pins={}
def copy(f,d,origin):
 raw=f.read_bytes();rel=d.relative_to(host).as_posix();e=hashlib.sha256(raw).hexdigest()
 if d.exists():assert hashlib.sha256(d.read_bytes()).hexdigest()==e,(f,d)
 else:d.parent.mkdir(parents=True,exist_ok=True);d.write_bytes(raw)
 pins[rel]={'source_role':origin,'bytes':len(raw),'sha256':e}
for kind,location in [('primary','work/map001/assets/06/O-GLOBAL_LIGHTING-001/r2'),('relocated','staging/independent/asset_profile/r2')]:
 with tempfile.TemporaryDirectory() as root:
  host=Path(root);names={}
  for f in sorted(atlas.rglob('*')):
   if not f.is_file() or '.godot' in f.parts or f.suffix not in ['.tres','.png','.import'] and not f.name.endswith('.gd.uid'):continue
   if f.suffix=='.import' and not Path(str(f)[:-7]).exists():continue
   copy(f,host/f.relative_to(atlas),'original shared architecture material')
  for f in sorted(wall.iterdir()):
   if f.is_file() and f.suffix in ['.obj','.import','.tres','.tscn']:copy(f,host/'assets/map001/architecture/A-WALL-006'/f.name,'original Ashcombe receiver')
  for name in ['D-ROAD-001','D-CURB-001','D-SIDEWALK-001']:
   for tag in ['.tscn','-Near.glb','-Far.glb','-Near.glb.import','-Far.glb.import']:
    f=street/(name+tag)
    if f.is_file():copy(f,host/f.name,'original road/curb/walk foundation mesh or prefab')
  for f in sorted(street.iterdir()):
   if f.is_file() and (f.name.startswith('MAT_URB_') or f.name in ['curb_lod.gd','curb_lod.gd.uid','road_lod.gd','road_lod.gd.uid','sidewalk_lod.gd','sidewalk_lod.gd.uid']) and f.name!='MAT_URB_Zinc_Weathered_001.tres':copy(f,host/f.name,'original street runtime script/material')
  for f in sorted((street/'textures').iterdir()):
   if not f.name.startswith(('Asphalt033','TEX_URB_Concrete_Cast_001','TEX_URB_Curb_Limestone_001')) or f.suffix not in ['.png','.import']:continue
   # Old .import metadata can differ across original foundation roots; prefer the historical architecture texture's own exact settings if byte-identical body.
   d=host/'textures'/f.name
   if d.exists() and f.suffix=='.import':continue
   copy(f,d,'original licensed street/vertical material')
  shutil.copyfile(r/'inspection/native.gd',host/'verify.gd');shutil.copyfile(base/'inspection/receiver-fixture.tscn',host/'receiver-fixture.tscn');shutil.copytree(r/'production',host/location/'production');shutil.copytree(base/'production',(host/location).parent/'r1/production')
  (host/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Overcourt detached original receiver validation"\n[threading]\nworker_pool/max_threads=2\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env=os.environ.copy()
  for e in ['CACHE','DATA','CONFIG','RUNTIME']:
   d=host/('local-'+e);d.mkdir(0o700);env['XDG_'+e+('_DIR' if e=='RUNTIME' else '_HOME')]=str(d)
  env.update({'COURT_REG':str(base/'source/courtyard-assembly.json'),'COURT_ASSET':'res://'+location,'COURT_OUT':str(r/'evidence'/(kind+'-native.json'))})
  for cmd in [['--editor','--import'],['--script','res://verify.gd','--quit-after','80']]:
   a=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(host),*cmd],env=env,capture_output=True,text=True,timeout=120);s=a.stdout+a.stderr
   if a.returncode or 'ERROR:'in s:raise RuntimeError(s[-6000:])
  print(kind,Path(env['COURT_OUT']).read_text(),flush=True)
(r/'evidence/native-original-receiver-pins.json').write_text(json.dumps({'snapshot_scope':'Actual original dependency bodies repeated in the two isolated hosts; no production donor copied into new project archive','files':pins},indent=2)+'\n')
