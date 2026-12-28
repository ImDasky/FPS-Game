"""Recoverable R2 cold native replay. Reuse full fixed R1 validation contract on new real geometry/materials; additionally compare two actual installed surfaces using an independent original/candidate test."""
from pathlib import Path
import os,sys,json,shutil,tempfile,subprocess
r=Path(__file__).resolve().parents[1];root=r.parents[1];recv=Path(sys.argv[1]).resolve();rel=sys.argv[2];results=Path(sys.argv[3]).resolve();results.mkdir(parents=True,exist_ok=True);seed='--seed'in sys.argv
with tempfile.TemporaryDirectory()as temp:
 t=Path(temp);(t/'source').mkdir();(t/'evidence').mkdir();shutil.copytree(r/'production',t/'production')
 for k in ['genuine-construction.json','independent-height-controls.json','true-authored-silt.json']:shutil.copyfile(r/'evidence'/k,t/'evidence'/k)
 for n in ['cold_grade.py','validate_ashdown.gd']:shutil.copyfile(root/'source'/n,t/'source'/n)
 cm=[sys.executable,str(t/'source/cold_grade.py'),str(recv),rel,str(results/'standalone.json')]
 if seed:cm+=['--seed']
 subprocess.run(cm,check=True)
 if seed:
  for f in(t/'production').glob('*.import'):shutil.copyfile(f,r/'production'/f.name)
# A second *new project* for the actual before/after two-surface comparison. Keep root and variants unrelated so any hard-coded resources fail the test.
with tempfile.TemporaryDirectory() as temp:
 t=Path(temp);(t/'project.godot').write_text('[application]\nconfig/name="Ashdown independent double surface\"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n');a=t/'r11';b=t/'other/deposit';a.parent.mkdir(exist_ok=True);b.parent.mkdir();shutil.copytree(root/'production',a);shutil.copytree(r/'production',b);shutil.copyfile(root/'source/validate_ashdown.gd',t/'original.gd');shutil.copyfile(r/'source/paired_fan_check.gd',t/'paired.gd');shutil.copyfile(r/'evidence/paired-actual-source-stations.json',t/'reference.json')
 env={**os.environ,'GODOT_SILENCE_ROOT_WARNING':'1',**{k:str(t/'userdata'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def go(a):
  q=subprocess.run(a,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(q.stdout[-700:],flush=True);return q.returncode
 assert go(['godot','--headless','--editor','--path',str(t),'--import','--quit'])==0
 rc=go(['godot','--headless','--path',str(t),'-s','res://paired.gd']);assert (t/'paired-result.json').is_file();shutil.copyfile(t/'paired-result.json',results/'paired.json');assert not rc
