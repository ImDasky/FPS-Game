"""Two fresh independent Godot hosts; only pre-existing shared helper and optional control profile are borrowed (verified hashes). No real map or Git writes."""
from pathlib import Path
import shutil,hashlib,json,os,subprocess,tempfile
r=Path(__file__).resolve().parents[1];s=r/'production';up=r.parent/'O-FOG-001/production'
files=['AtCourtyardGrade.gd','ENV_URB_CourtGroundVeil_002.tres','inspection/verify.gd'];deps=['ApplyFogToCopy.gd','ENV_URB_HazeExterior_001.tres']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(up/deps[0])=='53ae85be6404c689c24a3f84b93ade51422c62cc7064d9a4303f536777e2876f'
for release,prefix in [('primary','world/ground-study'),('relocated','objects/shared/light/court')]:
 with tempfile.TemporaryDirectory(dir=r/'fixture')as t:
  root=Path(t);shutil.copy(s/'project.godot',root/'project.godot');p=root/prefix
  for f in files:
   dest=p/f;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(s/f,dest)
  share=root/'upstream/fog';share.mkdir(parents=True)
  for f in deps:shutil.copyfile(up/f,share/f)
  env=os.environ|{'GROUND_PREFIX':'res://'+prefix,'FOG_SHARED_HELPER':'res://upstream/fog/'+deps[0],'FOG_SHARED_PRIOR':'res://upstream/fog/'+deps[1],'GROUND_EVIDENCE':str(r/'evidence'/(release+'-native.json'))}
  for a in ['CACHE','DATA','CONFIG','RUNTIME']:
   path=root/'local'/a;path.mkdir(parents=True);env['XDG_'+a+('_DIR'if a=='RUNTIME'else '_HOME')]=str(path)
  for tag,args in [('import',['--editor','--import']),('test',['--script','res://'+prefix+'/inspection/verify.gd'])]:
   z=subprocess.run(['godot','--headless','--audio-driver','Dummy','--path',str(root),*args],env=env,capture_output=True,text=True,timeout=70)
   log=z.stdout+'\n'+z.stderr;(r/'evidence'/(release+'-'+tag+'.log')).write_text(log)
   if z.returncode or 'SCRIPT ERROR' in log or 'ERROR:' in log:print(log[-1800:]);raise SystemExit('native '+tag+' failed')
  j=json.loads(Path(env['GROUND_EVIDENCE']).read_text());assert j['failed']==[];print(release,j['checks'],j['measurements']['actual_preserved_nonfog_properties'])
