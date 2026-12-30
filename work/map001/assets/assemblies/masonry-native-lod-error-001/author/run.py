"""Exact original archive-only cold native imports; raw native export remains disposable fixture, not copied into package."""
from pathlib import Path
import json,hashlib,zipfile,os,subprocess,tempfile,shutil
P=Path(__file__).resolve().parents[1]; pair=P.parent/'masonry-pair-001'; pin=pair/'author/original-runtime-closure-pins.json'; pins=json.loads(pin.read_text()); arc=Path(os.environ['MASONRY_ORIGINAL_ARCHIVES']); sha=lambda b:hashlib.sha256(b).hexdigest(); out=Path(os.environ['MASONRY_LOD_SCRATCH']);out.mkdir(parents=True,exist_ok=True)
zips={}
for q in pins['archive_ids']:
 f=arc/q['name'];assert f.stat().st_size==q['size']and hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==q['whole_sha256'];zips[q['name']]=zipfile.ZipFile(f);assert zips[q['name']].testzip()is None
source={}
for r in pins['files']:
 b=zips[r['source_archive']].read(r['path']);assert len(b)==r['bytes'] and sha(b)==r['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['git_blob'];source[r['path']]=b
for z in zips.values():z.close()
assert len(source)==28
expected_sources={'Veynor':'04/F-CONCRETE-004/r3/production','Kilnmere':'04/F-BRICK-005/r2/production'}
for n,base in expected_sources.items():
 h=f'work/map001/assets/{base}/maps/{n}_HeightSource16.png'; assert h in source;(out/f'{n}_HeightSource16.png').write_bytes(source[h])
report={'original_pair_runtime_pin_sha256':sha(pin.read_bytes()),'exact_original_bodies_count':len(source),'exact_original_bodies_bytes':sum(map(len,source.values())),'archive_ids':pins['archive_ids'],'source_height_maps':{name:{'bytes':len(source[f'work/map001/assets/{base}/maps/{name}_HeightSource16.png']),'sha256':sha(source[f'work/map001/assets/{base}/maps/{name}_HeightSource16.png'])}for name,base in expected_sources.items()},'fixture_native_exports':{}}
for label,prefix in [('canonical','work/map001/assets'),('relocated','independent/cold/assets')]:
 root=Path(tempfile.mkdtemp(prefix='masonry-lod-native-'));home=root/'home';home.mkdir();(root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Exact source native masonry LOD error"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for path,body in source.items():
  f=root/path.replace('work/map001/assets/',prefix+'/');f.parent.mkdir(parents=True,exist_ok=True)
  if f.suffix=='.import' and label=='relocated':body=body.decode().replace('res://work/map001/assets/','res://'+prefix+'/').encode()
  f.write_bytes(body)
 settings={'assets':{n:f'{prefix}/{base}/{base.split("/")[1]}.tscn'for n,base in expected_sources.items()}};(root/'config.json').write_text(json.dumps(settings));shutil.copyfile(P/'author/export_native.gd',root/'export_native.gd');export=out/f'{label}-native-arrays.json'
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1',MASONRY_LOD_NATIVE_EXPORT=str(export))
 for cmd in [['--editor','--import','--quit'],['--script','res://export_native.gd']]:
  r=subprocess.run(['godot','--headless','--path',str(root),*cmd],env=env,capture_output=True,text=True,timeout=240)
  assert r.returncode==0 and 'ERROR:'not in r.stderr,(r.returncode,(r.stdout+r.stderr)[-4000:])
 d=json.loads(export.read_bytes());assert not d['errors'] and len(d['assets'])==2
 report['fixture_native_exports'][label]={'bytes':export.stat().st_size,'sha256':sha(export.read_bytes()),'actual_native_assets':{name:{tier:{k:v for k,v in mesh.items()if k not in ('positions','uv','normals','indices')}for tier,mesh in a.items()}for name,a in d['assets'].items()}};print(label,export.stat().st_size,sha(export.read_bytes()),flush=True)
# All exact arrays independently reimported from source under new root; compare raw numerical content after normalizing only source paths.
a=json.loads((out/'canonical-native-arrays.json').read_bytes());b=json.loads((out/'relocated-native-arrays.json').read_text().replace('res://independent/cold/assets/','res://work/map001/assets/'));assert a==b
report['actual_native_export_arrays_identical_after_relocation']=True;report['native_engine']=a['engine'];(P/'proof/native-source-import.json').write_text(json.dumps(report,indent=2)+'\n')
