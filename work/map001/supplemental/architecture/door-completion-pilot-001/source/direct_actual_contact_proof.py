import numpy as np,json,sys
from pathlib import Path
d=json.loads(Path(sys.argv[1]).read_text());out={};fails=[]
def hits(tris,x,y):
 if not tris:return np.array([])
 a=np.asarray(tris,float);orig=np.array([x,y,-.08]);direction=np.array([0,0,.26]);ev=a[:,1]-a[:,0];ew=a[:,2]-a[:,0];c=np.cross(np.broadcast_to(direction,ev.shape),ew);det=np.einsum('ij,ij->i',ev,c);valid=np.abs(det)>1e-15;inv=np.divide(1.,det,out=np.zeros_like(det),where=valid);p=orig-a[:,0];u=np.einsum('ij,ij->i',p,c)*inv;q=np.cross(p,ev);v=np.einsum('j,ij->i',direction,q)*inv;t=np.einsum('ij,ij->i',ew,q)*inv;valid&=(u>=-1e-8)&(v>=-1e-8)&(u+v<=1+1e-8)&(t>=0)&(t<=1);return np.unique(np.round(orig[2]+direction[2]*t[valid],10))
for k,rs in d.items():
 out[k]=[]
 for row in rs:
  x,y=row['sample'];T={n:hits(tr,x,y)for n,tr in row['actual_indexed_native_triangles'].items()};R={}
  if k in ['Transom','LeafGlass']:
   v=T['Glass'];g=T['Gaskets'];ok=len(v)>=2 and len(g)>=4
   f=float(np.min(abs(g-v.min()))) if ok else 1.;r=float(np.min(abs(g-v.max()))) if ok else 1.
   R={'glass_depth_hits':v.tolist(),'gasket_depth_hits':g.tolist(),'front_contact_error_m':f,'rear_contact_error_m':r,'pass':bool(ok and f<.00010 and r<.00010)}
  else:
   leaf=np.unique(np.concatenate([a for n,a in T.items()if n in ['Core','Boards','Body']]));ok=len(leaf)>=2;R={'leaf_hits':leaf.tolist(),'tiers':{}}
   for tier in ['NearPull','FarPull']:
    h=T[tier];front=h[h<.020];rear=h[h>.038];q=ok and len(front)>0 and len(rear)>0;f=float(front.max()-leaf.min())if q else -1.;r=float(leaf.max()-rear.min())if q else -1.
    R['tiers'][tier]={'front_stem_embed_mm':f*1000,'rear_stem_embed_mm':r*1000,'actual_pull_hits':h.tolist(),'pass':bool(q and .00005<f<.00080 and .00005<r<.00080)}
   R['pass']=all(v['pass']for v in R['tiers'].values())
  R['sample']=[x,y];out[k].append(R)
  if not R['pass']:fails.append([k,[x,y]])
Path(sys.argv[2]).write_text(json.dumps({'scope':'Actual decoded native indexed geometry direct float64 source triangle intersection at actual glass edges/stem mount planes; original native PhysicsServer strict separate failure unchanged. Checks original exact plane tolerance, no optical or hardware operation claim.','checks':out,'failed':fails},indent=2)+'\n');print('direct',sum(len(v)for v in out.values())-len(fails),'/',sum(len(v)for v in out.values()),'failed',fails)
