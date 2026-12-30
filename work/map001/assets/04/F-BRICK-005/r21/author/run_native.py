"""Cold native validation using the exact retained original production source bodies and generated candidate. Native array exports remain scratch evidence, not supplemental source duplicates."""
from pathlib import Path
import os,json,hashlib,zipfile,tempfile,subprocess,shutil
P=Path(__file__).resolve().parents[1];W=P.parents[2];pin=W/'assemblies/masonry-pair-001/author/original-runtime-closure-pins.json';sha=lambda b:hashlib.sha256(b).hexdigest();pins=json.loads(pin.read_text());arc=Path(os.environ['KILNMERE_ORIGINAL_ARCHIVE']);assert hashlib.file_digest(arc.open('rb'),'sha256').hexdigest()=='3550995636f183a868889bc0a3fd2fd9586f804e2f589c8a1c2d2191654eaa6a';proof=json.loads((P/'proof/source-revision.json').read_text());scratch=Path(os.environ['KILNMERE_R21_SCRATCH']);scratch.mkdir(parents=True,exist_ok=True)
source={}
with zipfile.ZipFile(arc)as z:
 assert z.testzip()is None
 for r in pins['files']:
  if '/F-BRICK-005/r2/'not in r['path']:continue
  b=z.read(r['path']);assert len(b)==r['bytes'] and sha(b)==r['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'];source[r['path']]=b
assert len(source)==14
for f,sha0 in [('production/F-BRICK-005.tscn',proof['new_scene_sha256']),('production/meshes/SM_URB_Kilnmere_Far_BackFacetR21.obj',proof['new_obj_sha256'])]:
 b=(P/f).read_bytes();assert sha(b)==sha0;source['work/map001/assets/04/F-BRICK-005/r21/'+f]=b
res={}
for label,prefix in [('canonical','work/map001/assets'),('relocated','independent/moved/assets')]:
 root=Path(tempfile.mkdtemp(prefix='kilnmere-r21-native-'));home=root/'home';home.mkdir();(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Kilnmere original vs exact-source R21 Far refinement"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for path,body in source.items():
  f=root/path.replace('work/map001/assets/',prefix+'/');f.parent.mkdir(parents=True,exist_ok=True)
  if f.suffix=='.import' and label!='canonical':body=body.decode().replace('res://work/map001/assets/','res://'+prefix+'/').encode()
  f.write_bytes(body)
 (root/'config.json').write_text(json.dumps({'original':prefix+'/04/F-BRICK-005/r2/production/F-BRICK-005.tscn','candidate':prefix+'/04/F-BRICK-005/r21/production/F-BRICK-005.tscn','cand_count':proof['new_far_triangles']}));shutil.copyfile(P/'author/native_probe.gd',root/'native_probe.gd');export=scratch/f'{label}-native-arrays.json'
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',KILNMERE_R21_NATIVE_ARRAYS=str(export))
 for cmd in [['--editor','--import','--quit'],['--script','res://native_probe.gd']]:
  r=subprocess.run(['godot','--headless','--path',str(root),*cmd],env=env,capture_output=True,text=True,timeout=240)
  assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,(r.stdout+r.stderr)[-4000:])
 b=export.read_bytes();d=json.loads(b);assert not d['failed'];res[label]={'actual_native_array_export_sha256':sha(b),'actual_native_array_export_bytes':len(b),'checks':d['checks'],'failed':d['failed'],'engine':d['engine'],'actual_native_resource_info':{k:{n:v for n,v in x.items()if n not in ['positions','normals','uv','indices']}for k,x in d['arrays'].items()}};print(label,len(d['checks']),len(d['failed']),flush=True)
a=json.loads((scratch/'canonical-native-arrays.json').read_bytes());b=json.loads((scratch/'relocated-native-arrays.json').read_text().replace('res://independent/moved/assets/','res://work/map001/assets/'));assert a==b
(P/'proof/native-actual-import.json').write_text(json.dumps({'source':'Exact original archive runtime/authoring bodies, same original material and Near resource object in fixture, distinct actual new Far, canonical and relocated native arrays exact after paths normalized. No GPU render, no visual claim.','original_pinned_production_bodies':14,'new_candidate_bodies':2,'original_archive_sha256':sha(arc.read_bytes()),'native_arrays_exact_after_relocation':True,'native_fixtures':res},indent=2)+'\n')
