"""Clean Godot import, identity of R1.1 donor PBR, precise native 3D subtractive checks in an arbitrary nested asset layout. No native GPU claim."""
from pathlib import Path
import shutil,subprocess,tempfile,sys,os
r=Path(__file__).resolve().parents[1];orig=r.parents[1];rel=sys.argv[1];out=Path(sys.argv[2]);assert not Path(rel).is_absolute()and '..'not in Path(rel).parts
with tempfile.TemporaryDirectory()as tmp:
 h=Path(tmp);base=h/rel;shutil.copytree(r/'production',base/'corner-cleave/production');shutil.copytree(r.parent/'clean-course/production',base/'clean-course/production')
 (h/'project.godot').write_text('[application]\nconfig/name="Stone native one-chip audit"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');shutil.copyfile(orig/'source/validate_oriel.gd',h/'original_tests.gd');shutil.copyfile(r/'source/validate_cleave.gd',h/'validate_cleave.gd')
 env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(h/'state'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def go(cmd):
  a=subprocess.run(cmd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(a.stdout[-1050:],flush=True);return a.returncode
 def imp():assert go(['godot','--headless','--editor','--path',str(h),'--import','--quit'])==0
 imp()
 if '--seed' in sys.argv:
  for f in (base/'corner-cleave/production/A').glob('*.obj.import'):
   x=f.read_text().replace('generate_lods=true','generate_lods=false').replace('force_disable_mesh_compression=false','force_disable_mesh_compression=true');f.write_text(x);(r/'production/A'/f.name).write_text(x)
  imp()
 i=go(['godot','--headless','--path',str(h),'-s','res://validate_cleave.gd','--','res://'+rel,'res://result.json']);assert (h/'result.json').exists();shutil.copyfile(h/'result.json',out);assert i==0
