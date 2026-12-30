from pathlib import Path
import tempfile,shutil,os,subprocess,json
r=Path(__file__).resolve().parents[1]; results=[]
for rel in ['skit/surfaces/tier','independent/native/assets/quarryfloor']:
 with tempfile.TemporaryDirectory(prefix="bramridge-far-bind-")as td:
  t=Path(td);shutil.copytree(r/'production',t/rel);shutil.copyfile(r/'source/check_native_tier_binding.gd',t/'verify.gd');(t/'project.godot').write_text('[application]\nconfig/name="Bramridge native Far optics"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
  env={**os.environ,**{k:str(t/'data'/k)for k in ['XDG_DATA_HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME']}}
  for a in [['--editor','--import','--quit'],['-s','res://verify.gd','--','res://'+rel]]:
   g=subprocess.run(['godot','--headless','--path',str(t),*a],env=env,capture_output=True,text=True,timeout=120);assert g.returncode==0,(g.stdout+g.stderr)[-2000:]
  d=json.loads((t/'opticalbind.json').read_text());print(d['passed'],d['total'],flush=True);results.append(d)
(r/'evidence/actual-native-optical-tier-binding.json').write_text(json.dumps({'scope':'Two cold native independent hosts. Existing Far mesh identity, dimensions, visibility, albedo, roughness and AO remain unchanged; only Far registered normal source differs. No GPU frame claim.','hosts':results},indent=2)+'\n')
