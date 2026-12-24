"""Develop the 90-degree returned *single continuous* UV shell from actual Godot section measurements. No new mesh/texture. Editable script. Requires NumPy/SciPy, used offline, not runtime."""
import numpy as np,json,sys
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import factorized
from pathlib import Path
P=Path(sys.argv[1]);out={}; charts={}
for lod,sec in json.loads(P.read_text()).items():
 sec=np.asarray(sec); steps=3 if lod=='Far' else 8
 lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(sec,axis=0),axis=1))];v=[];u=[];ids={};rows={};tris=[]
 def vi(i,j):
  if sec[i][0]<1e-8:j=0
  if (i,j) not in ids:
   r,h=sec[i];t=j*np.pi/2/steps;ids[i,j]=len(v);v.append([r*np.sin(t),h,r*np.cos(t)]);u.append([r*t,lens[i]]);rows[i,j]=ids[i,j]
  return ids[i,j]
 for i in range(len(sec)-1):
  for j in range(steps):
   a,b,c,d=vi(i,j),vi(i,j+1),vi(i+1,j+1),vi(i+1,j)
   for f in ([a,b,c],[a,c,d]):
    if len(set(f))==3:tris.append(f)
 v=np.asarray(v);u=np.asarray(u);tri=np.asarray(tris);px=v[tri]
 ea=px[:,1]-px[:,0];eb=px[:,2]-px[:,0];l=np.linalg.norm(ea,axis=1);x=np.sum(ea*eb,axis=1)/l;h=np.linalg.norm(eb-(x/l)[:,None]*ea,axis=1);area=l*h*.5;sq=np.sqrt(area)
 g1=np.stack([1/l,-x/(l*h)],axis=1);g2=np.stack([0*h,1/h],axis=1);grad=np.stack([-g1-g2,g1,g2],axis=2)
 D=coo_matrix(((grad*sq[:,None,None]).ravel(),(np.broadcast_to(np.arange(len(tri)*2).reshape(-1,2,1),grad.shape).ravel(),np.broadcast_to(tri[:,None,:],grad.shape).ravel())),shape=(len(tri)*2,len(v))).tocsr()
 lock=np.array(sorted({vi(i,0) for i in range(len(sec))}));free=np.array(sorted(set(range(len(v)))-set(lock)));A=D[:,free];H=factorized((A.T@A).tocsc());f=(D[:,lock]@u[lock]);op=A.T
 # Alternate local chart rotations/global positions; the entire first meridian is fixed to the original 2m straight-run phase, including the two invisible rear endpoints.
 for t in range(250):
  F=(D@u).reshape(-1,2,2)/sq[:,None,None];U,S,V=np.linalg.svd(F);UV=U@V;sel=np.linalg.det(UV)<0
  if sel.any():U[sel,:,-1]*=-1
  R=U@V;b=(R*sq[:,None,None]).reshape(-1,2)-f;n=np.column_stack((H(op@b[:,0]),H(op@b[:,1])));delta=np.max(abs(n-u[free]));u[free]=n
  if delta<3e-11:break
 F=(D@u).reshape(-1,2,2)/sq[:,None,None];S=np.linalg.svd(F,compute_uv=False);ratio=S[:,0]/S[:,1];order=np.argsort(ratio);w=area[order];ww=(np.cumsum(w)-.5*w)/sum(w);u95=float(np.interp(.95,ww,ratio[order]));print(lod,'tri',len(tri),'p95',round(u95,3),'max',round(float(ratio.max()),3),'scale',round(float(S.min()),4),round(float(S.max()),4),'inverted',int(np.sum(np.linalg.det(F)<=0)), 'iterations',t)
 charts[lod]=[[[round(float(x),7) for x in u[vi(i,j)]] for j in range(steps+1)] for i in range(len(sec))]
 out[lod]={'p95':u95,'max':float(ratio.max()),'min_scale':float(S.min()),'max_scale':float(S.max()),'nonpositive':int(np.sum(np.linalg.det(F)<=0)),'iterations':t+1}
def flat(mat):return ',\n'.join('  '+','.join(f'{a:.7f},{b:.7f}' for a,b in row) for row in mat)
if len(sys.argv)>2:
 dest=Path(sys.argv[2]);dest.write_text('# Original continuous area-weighted chart, from cook_stop_uv.py and actual Godot section(). Units: metres.\nextends RefCounted\n'+''.join(f'const {k.upper()} = [\n'+flat(v)+'\n]\n' for k,v in charts.items()))
if len(sys.argv)>3:Path(sys.argv[3]).write_text(json.dumps(out,indent=2)+'\n')
