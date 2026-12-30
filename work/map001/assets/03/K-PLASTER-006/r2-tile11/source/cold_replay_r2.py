from pathlib import Path
import os,sys,shutil,subprocess,tempfile,json,hashlib
r=Path(__file__).resolve().parents[1];p=r/'production';E=r/'evidence';r1=Path(sys.argv[1]).resolve();P1=r1/'production'; h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest(); expected=json.loads((r1/'evidence/true-physical-material.json').read_text()); revision=json.loads((E/'actual-native-revised-profile.json').read_text())['r2_actual_emitted_obj']; q=next(x for x in expected['patches']if x['cell']==[1,1]and x['tier']=='Near');q.update(triangles=revision['triangles'],y_mm=revision['actual_surface_bounds_mm']);original=P1/'SM_Rosewick_DryDash_1_1_Near.obj'; lines=original.read_text().splitlines(); xyz=[list(map(float,x.split()[1:]))for x in lines if x.startswith('v ')][256:858]; assert len(xyz)==602
for i,rel in enumerate(['sourcekit/rosewick','independent/repacked/deep/materials/dry-dash']):
 with tempfile.TemporaryDirectory()as td:
  w=Path(td);p1=w/rel/'r1/production';p2=w/rel/'r2-tile11/production';shutil.copytree(P1,p1);shutil.copytree(p,p2);(w/'expected.json').write_text(json.dumps(expected));(w/'fixed-centres.json').write_text(json.dumps({'centres':xyz}));shutil.copyfile(r/'source/verify_tile_r2.gd',w/'verify.gd');(w/'project.godot').write_text('[application]\nconfig/name="Rosewick single tile native check"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');env={**os.environ,**{k:str(w/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
  def go(args): return subprocess.run(['godot','--headless','--path',str(w),*args],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,text=True,timeout=120)
  x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout[-5000:]
  for folder in [p1,p2]:
   for f in folder.glob('*.import'):
    f.write_text(f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0'))
    if i==0 and folder==p2:shutil.copyfile(f,p/f.name)
  x=go(['--editor','--import','--quit']);assert x.returncode==0,x.stdout[-5000:]
  x=go(['-s','res://verify.gd','--','res://'+rel+'/r2-tile11/production']);print(x.stdout[-8000:],flush=True)
  if (w/'checked.json').exists():shutil.copyfile(w/'checked.json',E/f'actual-native-host-{i+1}.json')
  assert x.returncode==0,x.stdout[-5000:]
