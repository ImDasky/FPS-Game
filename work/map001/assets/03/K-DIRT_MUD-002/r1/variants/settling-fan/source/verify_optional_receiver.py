"""Stable nested Godot integration proof. Receives the original existing world project's intact source directory, does not write to it."""
from pathlib import Path
import shutil,tempfile,subprocess,os,sys
r=Path(__file__).resolve().parents[1];f=Path(sys.argv[1]);rel=sys.argv[2];out=Path(sys.argv[3])
with tempfile.TemporaryDirectory() as tmp:
 h=Path(tmp);p=h/rel;p.parent.mkdir(parents=True);shutil.copytree(r/'production',p);shutil.copytree(f/'art',h/'art');shutil.copytree(f/'textures',h/'textures');shutil.copytree(r/'fixture',h/'adapter')
 for n in ['MAT_URB_Sidewalk_ConcreteShared.tres','MAT_URB_Curb_Limestone.tres','MAT_URB_Sidewalk_Joint.tres']:shutil.copyfile(f/n,h/n)
 shutil.copyfile(f/'project.godot',h/'project.godot');shutil.copyfile(r/'source/validate_install.gd',h/'test.gd');env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(h/'userdata'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def run(q):
  p=subprocess.run(q,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(p.stdout[-1400:],flush=True);return p.returncode
 assert run(['godot','--headless','--editor','--path',str(h),'--import','--quit'])==0
 code=run(['godot','--headless','--path',str(h),'-s','res://test.gd','--','res://'+rel]);assert (h/'actual-install-report.json').is_file();shutil.copyfile(h/'actual-install-report.json',out);assert code==0
