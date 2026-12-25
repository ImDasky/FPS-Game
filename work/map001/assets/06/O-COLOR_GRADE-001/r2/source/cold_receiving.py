"""Exercise the actual native 1D LUT and copy-only adapter at two fresh nested Godot paths."""
from pathlib import Path
import shutil,os,subprocess,tempfile,json
r=Path(__file__).resolve().parents[1];src=r/'production'
for tag,prefix in [('primary','world/grade'),('relocated','detached/map/materials/post/grade')]:
 with tempfile.TemporaryDirectory(dir=r/'fixture') as t:
  p=Path(t);m=p/prefix
  for f in ['ApplySdrGradeToCopy.gd','LUT_URB_NeutralCourtyard_SDR_001.tres','inspection/verify.gd']:
   d=m/f;d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/f,d)
  shutil.copyfile(src/'project.godot',p/'project.godot')
  env=os.environ|{'GRADE_DIR':'res://'+prefix,'GRADE_EVIDENCE':str(r/'evidence'/(tag+'-native'))}
  for k in ['CONFIG','DATA','RUNTIME','CACHE']:
   d=p/'local'/k;d.mkdir(parents=True);env['XDG_'+k+('_DIR'if k=='RUNTIME'else '_HOME')]=str(d)
  for step,args in [('import',['--editor','--import']),('test',['--script','res://'+prefix+'/inspection/verify.gd'])]:
   q=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(p),*args],capture_output=True,text=True,timeout=80,env=env)
   txt=q.stdout+'\n'+q.stderr;(r/'evidence'/(tag+'-'+step+'.log')).write_text(txt)
   if q.returncode or 'SCRIPT ERROR' in txt or 'ERROR:' in txt:raise RuntimeError(txt[-1700:])
  doc=json.loads((r/'evidence'/(tag+'-native.json')).read_text());assert doc['failed']==[];print(tag,doc['checks'],doc['native_source_image_SHA256'],doc['preserved_stored_nonadjustment_properties'])
a=(r/'evidence/primary-native-lut.json').read_bytes();b=(r/'evidence/relocated-native-lut.json').read_bytes();assert len(a)>15000 and a==b
