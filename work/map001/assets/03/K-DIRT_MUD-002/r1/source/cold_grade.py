"""Clean scene replay with only actual donor inputs, no godot import caches. Optionally extract existing renderer source for genuine scene checks."""
from pathlib import Path
import sys,tempfile,json,shutil,os,subprocess
r=Path(__file__).resolve().parents[1];fixture=Path(sys.argv[1]);rel=sys.argv[2];out=Path(sys.argv[3]);assert not Path(rel).is_absolute() and '..'not in Path(rel).parts
def replay(h):
 d=h/rel;d.parent.mkdir(parents=True);shutil.copytree(r/'production',d);src=fixture/'art';shutil.copytree(src,h/'art',ignore=shutil.ignore_patterns('*.uid'));shutil.copytree(fixture/'textures',h/'textures')
 for n in ['MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Curb_Limestone.tres','MAT_URB_Sidewalk_Joint.tres']:shutil.copyfile(fixture/n,h/n)
 (h/'project.godot').write_text('[application]\nconfig/name="Native Ashdown garden assay"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 for n,t in [('true-authored-silt.json','expected_silt.json'),('genuine-construction.json','source_counts.json'),('independent-height-controls.json','stations.json')]:shutil.copyfile(r/'evidence'/n,h/t)
 shutil.copyfile(r/'source/validate_ashdown.gd',h/'validate.gd');env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(h/'userdata'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def run(a):
  q=subprocess.run(a,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(q.stdout[-1450:],flush=True);return q.returncode
 def imp():assert run(['godot','--headless','--editor','--path',str(h),'--import','--quit'])==0
 imp()
 if '--seed'in sys.argv:
  for f in d.glob('*.import'):
   if f.name.endswith('.png.import')and not any(s in f.name for s in ('ClayPhotograph','MineralGL','ORM')):continue
   s=f.read_text().replace('mipmaps/generate=false','mipmaps/generate=true').replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true').replace('detect_3d/compress_to=1','detect_3d/compress_to=0');f.write_text(s);(r/'production'/f.name).write_text(s)
  imp()
 code=run(['godot','--headless','--path',str(h),'-s','res://validate.gd','--','res://'+rel,'res://result.json']);assert(h/'result.json').exists();shutil.copyfile(h/'result.json',out);assert not code
with tempfile.TemporaryDirectory() as work:replay(Path(work))
