"""Isolate the photo-edge variable at identical refined topology; output diagnostic only, NOT a shipped asset."""
from pathlib import Path
import tempfile,sys,json,numpy as np,hashlib,runpy
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'author'));import form as m
with tempfile.TemporaryDirectory(prefix='harrow-r4-rag-negative-') as td:
 td=Path(td);m.out=td;m.real_rag=lambda u:0.;m.build('Near');negative=td/'Near_Inner.obj'
 # Reference geometry from emitted UV/face data. Use metric ray placement, no expected visual inference.
 s=(P/'proof/actual_paper_gate.py').read_text();src=s[s.index('def read(p):'):s.index('G={};')];scope={'np':np};exec(src,scope);raysrc=s[s.index('def ray(ts,'):s.index('tests=[]')];exec(raysrc,scope);read,ray=scope['read'],scope['ray']
 fs={}
 for k,f in [('real',P/'production/meshes/Near_Inner.obj'),('neutral',negative)]:
  v,idx,groups,uv=read(f);tr=v[idx[groups=='Inner_blank_0']];fs[k]=tr[(tr[:,:,0].max(1)>.035)&(tr[:,:,0].min(1)<.15)]
 ref=[]
 for lo in [.673,.675,.68,*m.CUTU[1:-2:4],.832,.838,.843]:
  # Probe a dense 5.6mm physical band about the known macro tear. Find true shared-mesh support boundary
  # by coarse scan then bisection; classification from actual faces only. Source epsilon <0.001mm.
  u=float(lo)+.000014;t0=2-m.seam_tear(u)/m.tip(0,u);shape=m.tip(0,u)
  def inside(which,ds):
   t=t0+ds/shape;n=m.nor(0,u,t);p=m.pos(0,u,t)-n*m.thick(0,u,t)*.5;return ray(fs[which],p-n*.001,p+n*.0008)>0
  vals={}
  for s0 in fs:
   low=-.0030;high=.0030;assert inside(s0,low) and not inside(s0,high),(u,s0)
   for j in range(17):
    mid=(low+high)/2
    if inside(s0,mid):low=mid
    else:high=mid
   vals[s0]=(low+high)/2
  exp=float(np.interp(u,m.CUTU,m.CUTD,left=0,right=0))*1000;act=(vals['real']-vals['neutral'])*1000
  ref.append({'u':round(u,7),'registered_input_mm':round(exp,4),'actual_only_new_vs_same_topology_neutral_mm':round(act,4),'scan_direction_correct':bool(np.sign(act)==np.sign(exp)) if abs(exp)>.1 else None})
 scores=[a for a in ref if a['scan_direction_correct'] is not None];err=[abs(a['registered_input_mm']-a['actual_only_new_vs_same_topology_neutral_mm']) for a in ref];out={'scope':'Actual original curved liner source; deactivating only the supplier tear residual, same vertices and topology, no texture or screen render. Positive/negative shape changes measured by finite true triangle rays and bisection, not the design function. Tiny residual differences expected on estimated folded direction and near 1μm OBJ quantization.','negative_near_inner_sha256':hashlib.sha256(negative.read_bytes()).hexdigest(),'production_near_inner_sha256':hashlib.sha256((P/'production/meshes/Near_Inner.obj').read_bytes()).hexdigest(),'sites':len(ref),'significant_above_0p1mm':len(scores),'same_sign':sum(z['scan_direction_correct'] for z in scores),'median_abs_difference_mm':float(np.median(err)),'max_abs_difference_mm':max(err),'detail':ref};(P/'proof/actual-same-topology-rag-negative.json').write_text(json.dumps(out,indent=2)+'\n');print({k:v for k,v in out.items() if k!='detail'})
