from pathlib import Path
import tempfile,shutil,json,os,subprocess
r=Path(__file__).resolve().parents[1];rel='budget/actual/formal'
with tempfile.TemporaryDirectory(prefix='bramridge-resource-census-')as td:
 t=Path(td);shutil.copytree(r/'production',t/rel);shutil.copyfile(r/'source/read_native_resource_budget.gd',t/'budget.gd');(t/'project.godot').write_text('[application]\nconfig/name="Bramridge native resource accounting"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(t/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 for a in [['--editor','--import','--quit'],['-s','res://budget.gd','--','res://'+rel]]:
  g=subprocess.run(['godot','--headless','--path',str(t),*a],env=env,capture_output=True,text=True,timeout=80);assert g.returncode==0,(g.stdout+g.stderr)[-1200:]
 j=json.loads((t/'native_resource_budget.json').read_text());print(j['actual_decoded_image_mip_bytes_including_both_optical_tiers'],j['mesh_tiers'],flush=True);(r/'evidence/actual-native-resource-budget.json').write_text(json.dumps(j,indent=2)+'\n')
