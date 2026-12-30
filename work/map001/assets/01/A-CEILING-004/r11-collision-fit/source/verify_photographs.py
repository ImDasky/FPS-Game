"""Check matched cameras, optics, clamp-mode differences and nonempty frame bytes for the bounded CPU proof. Difference metrics describe source JPEGs in display encoding, not physical scene measurements or an art score."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image
import numpy as np
D=Path(sys.argv[1]);dest=Path(sys.argv[2]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
needs={'RoomEye':['beauty','clay'],'JointEye':['beauty','clay','clay-reverse'],'BeamEye':['beauty','clay','clay-flat-control'],'ContinuationEye':['beauty'],'AssemblyEye':['beauty','topology']}
report={};caps={};pairs={};errors=[];lr=None
for eye,modes in needs.items():
 for mode in modes:
  n=eye+'-'+mode;r=json.loads((D/(n+'.json')).read_text());p=D/(n+'.jpg');im=np.asarray(Image.open(p).convert('RGB'));caps[n]=(im,r)
  cfg=[r['camera'],r['raster'],r['source_lock_sha256']];ok=(im.shape==(486,768,3) and r['mode']==mode and r['view']==eye and sha(p)==r['sha256'] and im.std()>3)
  if lr is None:lr=r['source_lock_sha256']
  if not (ok and r['source_lock_sha256']==lr):errors.append(n)
  report[n]={'bytes':p.stat().st_size,'sha256':sha(p),'native_source_lock_sha256':lr,'verified_capture_bytes':bool(ok),'drawn_placements':r['actual_rendered_placements']}
 def check(a,b):
  n1,n2=eye+'-'+a,eye+'-'+b;i,ri=caps[n1];j,rj=caps[n2];same=ri['camera']==rj['camera'] and ri['raster']==rj['raster'] and ri['rig']==rj['rig'] and ri['source_lock_sha256']==rj['source_lock_sha256'];dif=np.abs(i.astype(float)-j.astype(float));frac=float(np.max(dif,axis=2).mean())
  pairs[n1+':'+n2]={'matched_camera_and_declared_base_rig':same,'max_channel_mean_abs_delta_8bit':frac,'fraction_pixels_any_channel_delta_over_12':float((dif.max(axis=2)>12).mean())}
  if not same or frac<.05:errors.append(n1+' versus '+n2)
 if 'clay' in modes:check('beauty','clay')
 if 'clay-reverse' in modes:check('clay','clay-reverse')
 if 'clay-flat-control'in modes:
  check('clay','clay-flat-control')
  if caps[eye+'-clay'][1]['actual_rendered_placements']-caps[eye+'-clay-flat-control'][1]['actual_rendered_placements']!=2:errors.append('control geometry accounting')
 if 'topology'in modes:check('beauty','topology')
dest.write_text(json.dumps({'scope':'11 actual CPU photographs of the true reopened Godot receiver, not produced by the game graphics pipeline. Matched exposure, camera, base geometry and imager per view; intentional source material, beam only, reverse-key and topology inspection controls explicitly identified in per-image receipts.','shots':report,'pairs':pairs,'failures':errors},indent=2)+'\n');print(len(report),'decoded images',len(pairs),'matched comparisons',errors);assert not errors
