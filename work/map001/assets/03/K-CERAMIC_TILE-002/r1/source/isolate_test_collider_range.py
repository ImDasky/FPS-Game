"""Reproduce the short-ray diagnostic failures at actual metre scale and vary ONLY the test segment length. Product keeps a simple floor collider; these near-surface rendering meshes are never supplied as a game physics mesh. This is not permission to claim an unrelated at-scale gameplay pass."""
from pathlib import Path
import json,subprocess,tempfile,shutil,os
r=Path(__file__).resolve().parents[1];e=r/'evidence';base=(r/'source/verify_native_relief_rays.gd').read_text();out={'scope':'Same metre scale, exact same native diagnostic concave colliders/points and layer masks. Only the vertical query segment length changes. Raw failing 8cm-ray run retained separately.','cases':[]}
baseline=json.loads((e/'actual-godot-physics-all-relief-probes-raw-failure.json').read_text())
def stat(data,length):
 r={'half_length_m':length,'segment_length_m':2*length,'attempted':data['attempted_rays'],'misses':data['missing'],'max_flat_recess_mm':data['flat_max_mm'],'complete_per_tier':{},'source_positive_near_far':{}}
 for tier in ['Near','Far','Flat']:
  actual=[x for x in data['rows']if x[tier] is not None];p=[x for x in actual if x['source_group']=='rows'];r['complete_per_tier'][tier]=len(actual);r['source_positive_near_far'][tier]={'readable':len(p),'positive':sum(1 for x in p if x[tier]['recess_mm']>0)}
 return r
out['cases'].append(stat(baseline,.04))
with tempfile.TemporaryDirectory(prefix='bramridge-actual-physics-ray-length-only-')as td:
 t=Path(td);folder='recheck/actualnative/physics';shutil.copytree(r/'production',t/folder);shutil.copyfile(e/'actual-registered-native-grout-probes.json',t/'probes.json');(t/'project.godot').write_text('[application]\nconfig/name="Bramridge physical query sensitivity"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(t/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def go(args):return subprocess.run(['godot','--headless','--path',str(t),*args],env=env,capture_output=True,text=True,timeout=120)
 assert go(['--editor','--import','--quit']).returncode==0
 for i,half in enumerate([1.,4.]):
  script=base.replace('Vector3.UP*.04','Vector3.UP*'+str(half)).replace('Vector3.DOWN*.04','Vector3.DOWN*'+str(half));assert script!=base; gg=t/f'range{i}.gd';gg.write_text(script);q=go(['-s','res://'+gg.name,'--','res://'+folder]);report=json.loads((t/'native_actual_relief.json').read_text());print((q.stdout+q.stderr)[-260:],flush=True);out['cases'].append(stat(report,half))
(e/'actual-test-collider-ray-length-sensitivity.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out['cases']),flush=True)
