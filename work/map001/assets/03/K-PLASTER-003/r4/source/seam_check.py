"""Compare a real one-pixel sample step over each repeat edge with same-distance interior samples, not an artificial last==first test."""
from pathlib import Path
import sys,numpy as np,json,hashlib
from PIL import Image
p,o=map(Path,sys.argv[1:]);res={};reject=[]
for role in ['BaseColor','AO_Rough_Wear','NormalPhysical','NormalFlat','MeshHeight']:
 f=p/('Farrow_'+role+'.png');im=np.array(Image.open(f)).astype('f');im=im[:,:,None] if im.ndim==2 else im
 if 'Normal' in role:
  im=im/127.5-1;im/=np.maximum(1e-8,np.linalg.norm(im,axis=2,keepdims=True));diff=lambda a,b:np.rad2deg(np.arccos(np.clip(np.sum(a*b,axis=-1),-1,1)))
 else:diff=lambda a,b:np.mean(abs(a-b),axis=-1)
 r={}
 for ax in (0,1):
  a=np.moveaxis(im,ax,0);edge=diff(a[0],a[-1]);inter=diff(a[1:],a[:-1])
  eq=np.percentile(edge,[50,95,99,100]);iq=np.percentile(inter,[50,95,99,100]);ratio=(edge.mean()+.05)/(inter.mean()+.05)
  r[str(ax)]={'seam_mean':float(edge.mean()),'interior_mean':float(inter.mean()),'seam_p50_p95_p99_max':eq.tolist(),'interior_p50_p95_p99_max':iq.tolist(),'mean_ratio_including_stability_epsilon':float(ratio)}
  if ratio>1.85 and eq[1]>1.7*iq[1]+.9:reject.append([role,ax,float(ratio)])
 res[role]=r
out={'id':'K-PLASTER-003 R3 boundary continuity','source_roles_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in p.glob('Farrow_*.png')},'scope':'Finite numerical seam-screen at true adjacent texel centers; not a visual approval.','roles':res,'new_seam_outliers':reject,'pass':not reject};o.write_text(json.dumps(out,indent=2)+'\n');print('seam screen',out['pass'],reject)
