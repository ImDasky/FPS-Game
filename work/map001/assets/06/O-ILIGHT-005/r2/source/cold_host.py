"""Fresh/native IDs and original peer sources only; no donor edits or external delivery. Donor native mesh OBJ exports are temporary render inputs, not shipping copies."""
from pathlib import Path
import hashlib,tempfile,shutil,json,subprocess,os
r=Path(__file__).resolve().parents[1];maps=r.parents[1];s=r/'production';arch=maps/'recovery-arch';mats=maps/'recovery-materials';rec=arch/'A-INT-003/fixture/frozen-reopen';dirname='assets/map001/architecture/A-INT-003';files=[]
def add(src,rel):files.append((src,rel))
for p in (arch/'A-INT-003/source/native').glob('*'):
 if p.suffix in {'.gd','.tres','.tscn'}:add(p,dirname+'/'+p.name)
for p in rec.glob('MAT_*.tres'):add(p,p.name)
for p in (rec/'textures').glob('*.png*'):add(p,'textures/'+p.name)
for name in ['TEX_Frame_Powder_BaseColor.png','TEX_Frame_Powder_Roughness.png','TEX_Frame_Powder_NormalGL.png']:
 for q in [name,name+'.import']:add(arch/'A-DOOR_FRAME-002/source/native/material'/q,'01/A-DOOR_FRAME-002/source/native/material/'+q)
for name in ['MAT_URB_ArchitecturalPowder_UV0_004.tres','MAT_URB_Powder_MetricUV_004.gdshader','powder_profile.gdshaderinc']:add(mats/'K-PAINTED_SURFACE-004/production'/name,'03/K-PAINTED_SURFACE-004/production/'+name)
for p in (mats/'K-PLASTIC-003/production').glob('*'):
 if p.suffix in {'.tres','.png','.import'}:add(p,'03/K-PLASTIC-003/production/'+p.name)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(r/'evidence/original-peer-dependencies.json').write_text(json.dumps([{'donor':str(p.relative_to(maps)),'sha256':sha(p),'scope':'optional receiving bench only'if rel.startswith('MAT_')or rel.startswith('textures/')or rel.startswith('assets/')else 'reusable shared material (not duplicated for production)'}for p,rel in files],indent=2)+'\n')
for tag,prefix in [('primary','work/map001/assets'),('relocated','alternate/kit/assets')]:
 with tempfile.TemporaryDirectory(dir=r/'fixture')as tm:
  base=Path(tm);dest=base/prefix/'06/O-ILIGHT-005/production'
  def cp(src,d):d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,d)
  for p,rel in files:
   base_=(base/prefix if rel.startswith(('01/','03/'))else base);cp(p,base_/rel)
  for p in [s/'O-ILIGHT-005.tscn',s/'ScopeShelfWash.gd',s/'inspection/verify.gd',s/'inspection/real_service_recess.gd',s/'inspection/real_service_recess.tscn',*sorted((s/'meshes').glob('*.obj'))]:cp(p,dest/p.relative_to(s))
  cp(s/'project.godot',base/'project.godot');dstr='res://'+prefix+'/06/O-ILIGHT-005/production'
  env=os.environ|{'SHELF_DIR':dstr,'RECESS_SCENE':'res://'+dirname+'/PF_URB_ServiceRoom_Logbook_Alcove_003.tscn','SHELF_RESULT':str(r/'evidence'/(tag+'-native.json')),'SHELF_DONOR_OBJ':str(r/'fixture/evaluated-wall')if tag=='primary'else ''}
  for k in ['CONFIG','RUNTIME','DATA','CACHE']:
   d=base/'local'/k;d.mkdir(parents=True);env['XDG_'+k+('_DIR'if k=='RUNTIME'else '_HOME')]=str(d)
  for step,cmd in [('import',['--editor','--import']),('test',['--script',dstr+'/inspection/verify.gd'])]:
   p=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(base),*cmd],env=env,capture_output=True,text=True,timeout=170);line=p.stdout+'\n'+p.stderr;(r/'evidence'/(tag+'-'+step+'.log')).write_text(line)
   if p.returncode or 'SCRIPT ERROR' in line or 'ERROR:' in line:print(line[-2300:]);raise SystemExit('native '+step+' failed')
  print(tag,json.loads(Path(env['SHELF_RESULT']).read_text())['measurements'])
