"""Strict replay from actual archived R2 art source, not regenerated textures.
Usage: BRACKEN_ORIGINAL=/.../r2/production blender -b -t 3 -P proof/render_from_frozen.py -- original fracture fracture-clay beauty
Use 'corrected' in place of 'original' to insert the two changed body meshes; original glaze and 8 PBR PNGs are used unchanged by both runs."""
from pathlib import Path
import os,tempfile,shutil,sys,runpy
P=Path(__file__).resolve().parents[1]; O=Path(os.environ.get('BRACKEN_ORIGINAL',str(P.parent/('r2'if(P.parent/'r2/production').is_dir()else'Bracken')/'production')))
a=sys.argv[sys.argv.index('--')+1:];mode=a.pop(0);assert mode in ('original','corrected');d=P/'proof'/('original-r2-visual'if mode=='original'else'corrected-visual');d.mkdir(exist_ok=True)
os.environ.setdefault('BRICK_SAMPLES','70');os.environ.setdefault('BRICK_SIZE','100')
with tempfile.TemporaryDirectory(prefix='bracken_matched_rig_') as folder:
 T=Path(folder);(T/'author').mkdir();(T/'proof').mkdir();src=O.parent/'author/render.py';shutil.copy2(src,T/'author/render.py')
 for leaf,pat in [('maps','*.png'),('meshes','*.obj')]:
  (T/'production'/leaf).mkdir(parents=True)
  for f in(O/leaf).glob(pat):shutil.copy2(f,T/'production'/leaf/f.name)
 if mode=='corrected':
  for tier in ('Near','Far'):shutil.copy2(P/'production/meshes'/(tier+'_Body.obj'),T/'production/meshes'/(tier+'_Body.obj'))
 sys.argv=['blender','--',*a];runpy.run_path(str(T/'author/render.py'),run_name='__main__')
 for dest in (T/'proof/visual').glob('*.png'):shutil.copy2(dest,d/dest.name)
