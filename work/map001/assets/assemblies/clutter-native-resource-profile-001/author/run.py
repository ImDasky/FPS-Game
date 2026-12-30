"""Exact retained source profile. Set CLUTTER_SOURCE_MAP to JSON repo destination -> actual original local file. No source modifications or package/resource duplicates."""
from pathlib import Path
import hashlib,json,os,tempfile,subprocess,shutil
p=Path(__file__).resolve().parents[1];pins=json.loads((p/'author/source-pins.json').read_text()); paths=json.loads(Path(os.environ['CLUTTER_SOURCE_MAP']).read_text())
sha=lambda b:hashlib.sha256(b).hexdigest()
assert len(pins['assets'])==4
for item in pins['files']:
 b=Path(paths[item['repository_destination']]).read_bytes();assert len(b)==item['bytes'] and sha(b)==item['sha256'] and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==item['git_blob']
for label,prefix in [('canonical','work/map001/assets'),('relocated','cold/another/assets')]:
 root=Path(tempfile.mkdtemp(prefix='clutter-native-profile-')); home=root/'home';home.mkdir(); (root/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Source-pinned clutter resource reuse profile"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 local_paths={}
 for item in pins['files']:
  path=item['repository_destination'];f=root/path.replace('work/map001/assets/',prefix+'/');f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(paths[path],f);local_paths[path]=f
  if f.suffix in ['.png','.jpg']:
   rel=f.relative_to(root).as_posix();f.with_suffix(f.suffix+'.import').write_text('[remap]\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\nsource_file="res://'+rel+'"\n\n[params]\ncompress/mode=0\ncompress/normal_map=2\nmipmaps/generate=true\nprocess/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
 shutil.copyfile(p/'author/profile.gd',root/'profile.gd');(root/'profile_settings.json').write_text(json.dumps({'assets':pins['assets'],'texture_parameters':pins['texture_parameters'],'root_prefix':prefix}))
 env=dict(os.environ,HOME=str(home),XDG_CONFIG_HOME=str(home/'config'),XDG_DATA_HOME=str(home/'data'),XDG_CACHE_HOME=str(home/'cache'),GODOT_SILENCE_ROOT_WARNING='1')
 for command in [['--editor','--import','--quit'],['--script','res://profile.gd']]:
  proc=subprocess.run(['godot','--headless','--path',str(root),*command],env=env,capture_output=True,text=True,timeout=300)
  if 'CLUTTER_PROFILE ' in proc.stdout:
   info=json.loads(next(l.removeprefix('CLUTTER_PROFILE ')for l in proc.stdout.splitlines()if l.startswith('CLUTTER_PROFILE ')))
   imported=[]
   for r in pins['files']:
    raw=local_paths[r['repository_destination']];sidecar=raw.with_suffix(raw.suffix+'.import'); dest=[]
    if sidecar.is_file():
     import re
     for uri in re.findall(r'^path(?:\.\w+)?="res://([^\"]+)"',sidecar.read_text(),re.M):
      body=root/uri
      if body.is_file():dest.append({'cache_file':uri,'bytes':body.stat().st_size,'sha256':sha(body.read_bytes())})
    imported.append({'repository_destination':r['repository_destination'],'raw_source_bytes':r['bytes'],'imported_cache':dest})
   info['imported_payloads']=imported
   info['scope']='Cold exact source bodies, Godot 4.8 headless with lossless import mode 0 and mipmaps as existing source fixtures. Measured decoded array element payload and image data sizes only; actual GPU residency, VRAM, frames, culling, draw calls and production import policy not measured.'
   info['total_source_dependency_bytes']=sum(r['bytes']for r in pins['files'])
   info['actual_imported_cache_total_bytes']=sum(x['bytes']for r in imported for x in r['imported_cache'])
   info['unique_decoded_mesh_array_element_bytes']=sum(v['decoded_element_payload_bytes']for v in info['unique_meshes'].values())
   info['unique_decoded_image_payload_bytes']=sum(v.get('decoded_image_data_bytes',0)for v in info['unique_textures'].values())
   info['isolated_no_texture_sharing_one_of_each_candidate_raw_image_bytes']=sum(info['unique_textures'][t]['decoded_image_data_bytes']for m in info['unique_materials'].values()for t in set(m['texture_parameters'].values()))
   info['per_asset_geometric_Lod_budgets']={a:{'near_triangle_count_x64':r['near_triangles']*64,'far_triangle_count_x64':r['far_triangles']*64,'note':'Potential selected-tier triangle totals; no actual draw or visibility capture.'}for a,r in info['assets'].items()}
   (p/'proof'/f'{label}.json').write_text(json.dumps(info,indent=2)+'\n'); print(label,info['check_count'],len(info['failures']),info['total_instances'],info['unique_decoded_mesh_array_element_bytes'],info['unique_decoded_image_payload_bytes'],flush=True)
  if proc.returncode or 'ERROR:' in proc.stderr:print(proc.returncode,(proc.stdout+proc.stderr)[-4000:],flush=True);raise SystemExit(3)
