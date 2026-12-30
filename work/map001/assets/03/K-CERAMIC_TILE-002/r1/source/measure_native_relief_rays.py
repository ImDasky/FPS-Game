"""Cold Godot 4.x real triangle physics fit; normalized source points include all positives and explicitly ambiguous/rejected donor sites. A separate flat actual collider is a geometric negative. No production collision changes."""
from pathlib import Path
import tempfile,shutil,subprocess,os,numpy as np,json
r=Path(__file__).resolve().parents[1]; P=r/'production'; E=r/'evidence'
with tempfile.TemporaryDirectory(prefix='bramridge-native-surface-') as tmp:
 t=Path(tmp);rel='coldactual/urban/ceramic';p=t/rel;shutil.copytree(P,p)
 shutil.copyfile(r/'source/verify_native_relief_rays.gd',t/'verify.gd');shutil.copyfile(E/'actual-registered-native-grout-probes.json',t/'probes.json')
 (t/'project.godot').write_text('[application]\nconfig/name="Bramridge physical native readback"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 env={**os.environ,**{k:str(t/'roots'/k)for k in ['XDG_CONFIG_HOME','XDG_DATA_HOME','XDG_CACHE_HOME']}}
 def run(args):return subprocess.run(['godot','--headless','--path',str(t),*args],capture_output=True,text=True,env=env,timeout=115)
 a=run(['--editor','--import','--quit']);assert a.returncode==0,(a.stdout+a.stderr)[-5000:]
 g=run(['-s','res://verify.gd','--','res://'+rel]);print(g.stdout[-1000:],g.stderr[-700:],flush=True); f=t/'native_actual_relief.json';assert f.is_file(),g.stderr[-2200:]; data=json.loads(f.read_text())
 for group in ['rows','rejected_actual_source']:
  w=[x for x in data['rows']if x['source_group']==group];stat={}
  for tier in ['Near','Far','Flat']:
   q=[(a[tier]['recess_mm'],a['source_recess_mm'],a[tier]['both_shoulder_min_mm'])for a in w if a[tier] is not None]; stat[tier]={'readable':len(q),'missing_stations':len(w)-len(q)}
   if not q:continue
   measured,target,both=np.array(q).T
   stat[tier]={'readable':len(q),'positive_recess_count':int((measured>0).sum()),'significant_both_recess_count':int(((measured>.3)&(both>.1)).sum()),'recess_mm_p05_p50_p95':np.percentile(measured,[5,50,95]).tolist(),'abs_fit_source_error_p95_mm':float(np.percentile(abs(measured-target),95))}
  data[group+'_summary']=stat
 print({k:data[k]for k in ['attempted_rays','missing','flat_max_mm','rows_summary','rejected_actual_source_summary']},flush=True)
 (E/('actual-godot-physics-all-relief-probes.json' if g.returncode==0 else 'actual-godot-physics-all-relief-probes-raw-failure.json')).write_text(json.dumps(data,separators=(',',':'))+'\n');assert g.returncode==0,(g.stdout+g.stderr)[-1000:]
