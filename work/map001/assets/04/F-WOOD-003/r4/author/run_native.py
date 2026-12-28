"""Two independent cold native Godot boots. No GPU claim. Real existing sidewalk receiver. 
python run_native.py r1_root r3_root threshold_real_root
"""
from pathlib import Path
import sys,shutil,tempfile,subprocess,os,json
here=Path(__file__).resolve().parents[1];r1,r3,receiver=map(lambda p: Path(p).resolve(),sys.argv[1:4]);canon=Path('work/map001/assets/04/F-WOOD-003')
for phase in ('discover','cold_a','cold_b'):
 with tempfile.TemporaryDirectory(prefix='Avenwood-R4-'+phase+'-') as t:
  root=Path(t); d=root/'project' if phase!='cold_b' else root/'different/nested/root';d.mkdir(parents=True);h=root/'home';h.mkdir();env=dict(os.environ,HOME=str(h),XDG_CACHE_HOME=str(h/'cache'),XDG_CONFIG_HOME=str(h/'config'),XDG_DATA_HOME=str(h/'data'))
  (d/'project.godot').write_text('config_version=5\n[application]\nconfig/name="Avenwood R4 standalone native verification"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  shutil.copytree(r1/'production',d/canon/'r1/production');shutil.copytree(r3/'production',d/canon/'r3/production',ignore=shutil.ignore_patterns('maps','MAT_Avenwood.tres'));shutil.copytree(here/'production',d/canon/'r4/production')
  shutil.copytree(receiver/'threshold',d/'host',ignore=shutil.ignore_patterns('*.b64part'));shutil.copytree(receiver/'donors',d,dirs_exist_ok=True,ignore=shutil.ignore_patterns('*.b64part'))
  for f in ('form-metrics','sections'):shutil.copyfile(r3/'proof'/f'{f}.json',d/f'{f}.json')
  shutil.copyfile(here/'author/verify.gd',d/'verify.gd')
  cmd=['godot','--headless','--path',str(d)]
  def run(c):
   r=subprocess.run(cmd+c,env=env,capture_output=True,text=True,timeout=180)
   if r.returncode or 'ERROR:' in r.stderr:raise RuntimeError(r.stdout+'\n'+r.stderr)
   return r.stdout
  run(['--editor','--import','--quit'])
  if phase=='discover':
   for f in (d/canon/'r4/production/maps').glob('*.png.import'):
    metadata=f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('compress/mode=2','compress/mode=0')
    (here/'production/maps'/f.name).write_text(metadata)
   continue
  output=run(['--script','res://verify.gd'])
  report=json.loads(next(line.split(' ',1)[1] for line in output.splitlines() if line.startswith('AVENWOOD_RESULT ')))
  assert report['count']>=32 and not report['failed']
  (here/'proof'/f'{phase}-native.json').write_text(json.dumps(report,indent=2)+'\n'); print(phase,report['count'],report['failed'])
