"""Independent relocatable clean validation of each 0.8m stone asset and separately the staggered 1.6m pair. Files are never downloaded by this test. Run root/receiver/path folder receipt-directory [--seed-imports] after building included registered stock."""
from pathlib import Path
import json,hashlib,sys,os,shutil,tempfile,subprocess,re,argparse
r=Path(__file__).resolve().parents[1];orig=r.parents[1];p=argparse.ArgumentParser();p.add_argument('receiver',type=Path);p.add_argument('target');p.add_argument('output',type=Path);p.add_argument('--seed-imports',action='store_true');args=p.parse_args()
assert not Path(args.target).is_absolute() and '..'not in Path(args.target).parts;args.output.mkdir(parents=True,exist_ok=True)
def run(cmd):
 proc=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(proc.stdout[-950:],flush=True);return proc.returncode
with tempfile.TemporaryDirectory()as tmp:
 h=Path(tmp);D=h/args.target;D.parent.mkdir(parents=True);shutil.copytree(r/'production',D);(h/'project.godot').write_text('[application]\nconfig/name="Oriel Four Stone Test"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 fix=h/'fixture';fix.mkdir()
 for n in ['SM_URB_ThroughRibbonWall_006.obj','SM_URB_ThreeCastWeatherSills_006.obj']:shutil.copyfile(args.receiver/n,fix/n)
 env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(h/'userdata'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 for k in ('A','B'):
  pred=json.loads((r/'evidence'/k/'physical-source.json').read_text());gd=(orig/'source/validate_oriel.gd').read_text()
  # The native validator uses the held R1 implementation: exact expected values are offline source-side bytes/triangles, NOT inferred from the running Godot import.
  expect={key:pred['actual_maps'][key]['pixel_sha256']for key in ['Oriel_CutStock.png','Oriel_MicroGL.png','Oriel_ORM.png']}
  gd=re.sub(r'var expected=\{[^\n]*\}',lambda m:'var expected='+json.dumps(expect),gd,count=1);gd=re.sub(r'var tri:=\{[^\n]*\}',lambda m:'var tri:='+json.dumps(pred['triangle_counts']),gd,count=1).replace('res://stations.json','res://stations_'+k+'.json').replace('K-STONE-003 Oriel Reach","engine','K-STONE-003 Oriel Reach R1.1 '+k+'","engine')
  (h/('validate_'+k+'.gd')).write_text(gd);shutil.copyfile(r/'evidence'/k/'actual-independent-depth-stations.json',h/('stations_'+k+'.json'))
 shutil.copyfile(r/'source/validate_complete_pair.gd',h/'pair.gd')
 assert run(['godot','--headless','--editor','--path',str(h),'--import','--quit'])==0
 if args.seed_imports:
  for k in ['A','B']:
   for f in (D/k).glob('*.import'):
    if f.name.endswith('.png.import')and not any(x in f.name for x in ['CutStock','MicroGL','ORM']):continue
    s=f.read_text().replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('mipmaps/generate=false','mipmaps/generate=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0');f.write_text(s);(r/'production'/k/f.name).write_text(s)
  assert run(['godot','--headless','--editor','--path',str(h),'--import','--quit'])==0
 failures=0
 for k in ['A','B','pair']:
  script='validate_'+k+'.gd' if k!='pair'else'pair.gd';dst='res://'+args.target+('/'+k if k!='pair'else'');n=k+'-native.json'
  code=run(['godot','--headless','--path',str(h),'-s','res://'+script,'--',dst,'res://'+n]);failures+=int(code!=0)
  assert (h/n).is_file();shutil.copyfile(h/n,args.output/n)
 assert failures==0
