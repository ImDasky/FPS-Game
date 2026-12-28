from pathlib import Path
from tempfile import TemporaryDirectory
import sys,os,json,subprocess,shutil,hashlib
from PIL import Image
P=Path(__file__).resolve().parents[1]
with TemporaryDirectory(prefix='Avenwood-glb-')as t:
 d=Path(t);h=d/'home';h.mkdir();env=dict(os.environ,HOME=str(h),XDG_CACHE_HOME=str(h/'cache'),XDG_CONFIG_HOME=str(h/'config'),XDG_DATA_HOME=str(h/'data'))
 (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Avenwood glTF fixture"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for q in (P/'author/interchange').glob('*.glb'):shutil.copyfile(q,d/q.name)
 shutil.copyfile(P/'author/test_glb.gd',d/'test_glb.gd')
 r=subprocess.run(['godot','--headless','--path',str(d),'--script','res://test_glb.gd'],env=env,text=True,capture_output=True,timeout=90);(P/'proof/glb-reopen.log').write_text(r.stdout+'\n'+r.stderr);assert r.returncode==0 and 'ERROR:'not in r.stderr,r.stdout+r.stderr
 result=json.loads(next(q.split(' ',1)[1]for q in r.stdout.splitlines()if q.startswith('AV_GLTF ')))
 for t in ['Near','Far']:
  for role,file in [('albedo','Color'),('roughness','Roughness'),('normal','NormalGL')]:
   ref=hashlib.sha256(Image.open(Path(sys.argv[1])/f'Avenwood_{file}.png').convert('RGBA').tobytes()).hexdigest()
   result[t][role+'_canonical_rgba8_sha256']=ref
   result[t][role+'_equal']=result[t][role+'_rgba8_sha256']==ref
 assert all(result[t][k+'_equal'] for t in ('Near','Far') for k in ('albedo','roughness','normal'))
 (P/'proof/glb-native-reopen.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
