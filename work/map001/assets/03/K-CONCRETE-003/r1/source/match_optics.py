"""Derive near/far *residual* tangent normals from actual source mesh shading normals.
A full apparent-flat normal on an already displaced surface double-counts shape. Also do
not silently omit small grain the display mesh does not resolve. Use each original
triangle's exact XY barycentric coordinates. Godot native import is checked separately."""
import numpy as np
from PIL import Image
from pathlib import Path
import hashlib
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-8)
def match(root,tier,X,Y,N):
 from PIL import Image
 out=root/'production';D=2*np.asarray(Image.open(out/'Serrin_NormalFlatGL.png'),dtype=np.float64)/255.-1;D=unit(D);hh,ww=D.shape[:2]
 height=float(Y[-1,0]);width=float(X[0,-1]);xs=(np.arange(ww)+.5)*width/ww;ys=(np.arange(hh)+.5)*height/hh
 nx=X.shape[1];ns=N.reshape(Y.shape+(3,));G=np.empty_like(D)
 for k,x in enumerate(xs):
  j=min(nx-2,int(x*(nx-1)/width));t=(x-X[0,j])/(X[0,j+1]-X[0,j]);l=Y[:,j];r=Y[:,j+1];p=(1.-t)*l+t*r;row=np.clip(np.searchsorted(p,ys,side='right')-1,0,len(l)-2)
  a=l[row];b=l[row+1];c=r[row];d=r[row+1];diag=(1.-t)*b+t*c
  if np.any(np.diff(p)<=0):raise ValueError('front fold')
  first=ys<=diag;wb=(ys-(1-t)*a-t*c)/(b-a);wd=(ys-(1-t)*b-t*c)/(d-c)
  g1=(1-t-wb)[:,None]*ns[row,j]+wb[:,None]*ns[row+1,j]+t*ns[row,j+1]
  g2=(1-t)*ns[row+1,j]+(t-wd)[:,None]*ns[row,j+1]+wd[:,None]*ns[row+1,j+1]
  G[:,k]=np.where(first[:,None],g1,g2)
 G=unit(G);T=unit(np.stack([np.ones(G.shape[:2]),np.zeros(G.shape[:2]),-G[:,:,0]/G[:,:,2]],2));B=unit(np.cross(G,T))
 f=lambda a,b:np.sum(a*b,axis=-1)
 R=np.stack([f(D,T),f(D,B),f(D,G)],2)
 assert R[:,:,2].min()>.25
 bytes_=np.uint8(np.rint(np.clip(R*.5+.5,0,1)*255));p=out/('Serrin_Normal'+tier+'MatchedGL.png');Image.fromarray(bytes_).save(p,compress_level=8)
 Q=unit(2.*bytes_.astype('f')/255.-1.); pred=unit(T*Q[:,:,0,None]+B*Q[:,:,1,None]+G*Q[:,:,2,None])
 direct=unit(T*D[:,:,0,None]+B*D[:,:,1,None]+G*D[:,:,2,None])
 deg=lambda v:np.rad2deg(np.arccos(np.clip(f(D,v),-1.,1.)))
 correct=np.percentile(deg(pred),[50,95,99,100]);wrong=np.percentile(deg(direct),[50,95,99,100]);assert correct[2]<.65 and wrong[2]>.9,(tier,correct,wrong)
 return {'tier':tier,'file':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'sampled_actual_triangular_surface_points':int(ww*hh),'p50_p95_p99_max_residual_reconstruction_error_degrees':correct.tolist(),'p50_p95_p99_max_wrong_full_normal_on_actual_geometry_degrees':wrong.tolist(),'native_transfer':'Analytical source TBN/geometry. Native Godot array correspondence checked separately; no claims about GPU pixels.'}

