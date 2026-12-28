"""Build three actual editable native-source OBJ tiers for two independently closed drafted masonry pieces. Dark joints exist as space between meshes, never as a painted line."""
from pathlib import Path
import numpy as np,json,hashlib
from collections import Counter,defaultdict
from scipy.ndimage import map_coordinates
from PIL import Image
r=Path(__file__).resolve().parents[1];P=r/'production'
height=np.asarray(Image.open(P/'Oriel_TrueFaceZ16.png'),np.float64)/65535*12+16
def zf(x,y):
 a,b=np.broadcast_arrays(np.asarray(x),np.asarray(y));flat=map_coordinates(height,[(240-b.ravel())*height.shape[0]/240-.5,a.ravel()*height.shape[1]/800-.5],order=1,mode='nearest')
 return flat.reshape(a.shape)
def axis(a,b,step,l):
 base=np.linspace(a+.82,b-.82,max(3,int(np.ceil((b-a-1.64)/step))+1))
 extras=[1.50,3.25,6.0,8.6,9.65,10.6,11.7,12.9,14.1] if l=='Near' else ([2.5,8.8,11.,13.]if l=='Far' else[8.5,12.8])
 xs=np.sort(np.r_[base,[a+i for i in extras],[b-i for i in extras]])
 # avoid nearly coincident cross-grain grid lines
 out=[xs[0]]
 for x in xs[1:]:
  if x-out[-1]>.47:out.append(x)
 if abs(out[-1]-(b-.82))>.01:out[-1]=b-.82
 return np.array(out)
class M:
 def __init__(self):self.v=[];self.tr=[];self.uv=[];self.g=[]
 def add(self,pts):
  off=len(self.v);self.v+=np.asarray(pts).reshape(-1,3).tolist();return np.arange(off,len(self.v)).reshape(np.asarray(pts).shape[:-1])
 def face(self,ids,corners,group):self.tr.append(ids);self.uv.append(corners);self.g.append(group)
 def quad(self,ids,u,g):
  a,b,c,d=ids
  for j,k,l in [(0,1,2),(0,2,3)]:self.face([ids[j],ids[k],ids[l]],[u[j],u[k],u[l]],g)
def physical(m,left,right,step,l):
 lo,hi=3,237;X,Y=np.meshgrid(axis(left,right,step,l),axis(lo,hi,step,l)); ny,nx=X.shape
 def corners(X,Y):
  X,Y=np.broadcast_arrays(X.copy(),Y.copy());distx=np.minimum(X-left,right-X);disty=np.minimum(Y-lo,hi-Y)
  c=np.maximum(0,1-distx/2.5)*np.maximum(0,1-disty/2.5)
  dx=np.where(X<(left+right)/2,1,-1)*.52*c;dy=np.where(Y<(lo+hi)/2,1,-1)*.52*c
  return X+dx,Y+dy
 x,y=corners(X,Y);z=zf(x,y);v=m.add(np.stack([x,y,z],axis=-1));charts=np.stack([x/800.,y/240.],-1)
 import scipy.spatial
 from scipy.spatial import Delaunay
 nxn=native=nx*ny
 # Retain every change in the rounded corners, but don't triangulate a full micromesh along a flat 0.5m sawn side.
 def side_picks(values,ste):
  values=np.asarray(values);targets=[values[0],values[-1],*(values[0]+k for k in [1,2.3,5]),*(values[-1]-k for k in [1,2.3,5]),*np.arange(values[0],values[-1],ste)]
  return sorted(set(int(np.abs(values-k).argmin()) for k in targets))
 edge_step={'Near':11.,'Far':24.,'Distant':45.}[l];ixs=side_picks(X[0],edge_step);iys=side_picks(Y[:,0],edge_step)
 ij=[*((0,j)for j in ixs[:-1]),*((i,nx-1)for i in iys[:-1]),*((ny-1,j)for j in ixs[:0:-1]),*((i,0)for i in iys[:0:-1])]
 sides=['bottom']*(len(ixs)-1)+['right']*(len(iys)-1)+['top']*(len(ixs)-1)+['left']*(len(iys)-1)
 zz=z.ravel();pts=np.column_stack([x.ravel(),y.ravel()]);inds=np.arange(len(zz)).reshape(ny,nx);boundary=inds[[i for i,j in ij],[j for i,j in ij]]
 delta={'Near':.33,'Far':.65,'Distant':1.20}[l];stride={'Near':5,'Far':5,'Distant':4}[l];sel=np.unique(np.r_[boundary,inds[1:-1:stride,1:-1:stride].ravel()])
 interior=np.zeros_like(X,dtype=bool);interior[1:-1,1:-1]=True;interior=interior.ravel();history=[]
 for iteration in range(20):
  tri=Delaunay(pts[sel]);simplex=tri.find_simplex(pts);valid=(simplex>=0)&interior;sid=simplex.clip(min=0)
  tf=tri.transform[sid];dif=pts-tf[:,2,:];w=np.einsum('ijk,ik->ij',tf[:,:2,:],dif);w=np.c_[w,1-w.sum(1)]
  pred=np.einsum('ij,ij->i',w,zz[sel[tri.simplices[sid]]]);error=np.abs(pred-zz);error[~valid]=0;error[sel]=0
  order=np.flatnonzero(error>delta+.00003);history.append([len(sel),round(float(error.max()),4),len(order)])
  if not len(order):break
  order=order[np.argsort(-error[order])];first=np.unique(simplex[order],return_index=True)[1];sel=np.unique(np.r_[sel,order[first]])
 if len(order):raise ValueError('Adaptive pass failed at its stated threshold')
 # Receipt quantifies only registered grid probes, not unsampled arbitrary terrain.
 check={'tolerance_mm':delta,'max_residual_at_unselected_registered_samples_mm':float(error.max()),'p95_residual_all_valid_mm':float(np.quantile(error[valid],.95)),'valid_internal_accuracy_probes':int(valid.sum()),'discarded_perimeter_samples_not_used_as_fit_evidence':int((~interior).sum()-len(boundary)),'refinement_history':history}
 for t in tri.simplices:
  idx=sel[t];ind=np.unravel_index(idx,(ny,nx));vv=v[ind];u=charts[ind];p2=pts[idx]
  if (p2[1,0]-p2[0,0])*(p2[2,1]-p2[0,1])-(p2[1,1]-p2[0,1])*(p2[2,0]-p2[0,0])<0:vv=vv[::-1];u=u[::-1]
  m.face(vv,u,'face')
 raw=np.array([[X[i,j],Y[i,j]]for i,j in ij]);ex=raw[:,0];ey=raw[:,1]
 def level(inset,zv):
  tx=(ex-(left+.82))/(right-left-1.64);ty=(ey-(lo+.82))/(hi-lo-1.64)
  lx=left+inset+tx*(right-left-2*inset);ly=lo+inset+ty*(hi-lo-2*inset);lx,ly=corners(lx,ly)
  lz=zf(lx,ly)+zv[1] if zv[0]=='d'else np.full_like(lx,zv[1]);return np.column_stack([lx,ly,lz])
 ids0=np.array([v[i,j]for i,j in ij]);seq=[(ids0,np.array([m.v[k]for k in ids0]))]
 for inset,zz in [(.26,('d',-.17)),(.00,('d',-.70)),(.0,('p',.7)),(.45,('p',0))]:
  v3=level(inset,zz);seq.append((m.add(v3),v3))
 for leveli,((ua,ap),(ub,bp)) in enumerate(zip(seq,seq[1:])):
  for i,side in enumerate(sides):
   j=(i+1)%len(sides);ii=[ua[i],ub[i],ub[j],ua[j]];pp=[ap[i],bp[i],bp[j],ap[j]]
   def uv(q):
    X,Y,Z=q
    if leveli<2:return (X/800,Y/240)
    if side=='left':return ((left+20-Z)/800,Y/240)
    if side=='right':return ((right-20+Z)/800,Y/240)
    if side=='bottom':return (X/800,(lo+20-Z)/240)
    return (X/800,(hi-20+Z)/240)
   m.quad(ii,[uv(q)for q in pp],side+('wall' if leveli>=2 else 'roll'))
 bot,bb=seq[-1];center=m.add([[(left+right)/2,(lo+hi)/2,0]])[0]
 for i in range(len(bot)):
  j=(i+1)%len(bot);ids=[center,bot[j],bot[i]]
  m.face(ids,[(m.v[k][0]/800.,m.v[k][1]/240.)for k in ids],'rear')
 return {'x_bounds_mm':[left,right],'height_mm':234,'front_grid':[nx,ny],'dense_reference_points':nx*ny,'retained_face_points':len(sel),'measured_adaptation':check}
def output(l,step):
 m=M();units=[physical(m,3,511,step,l),physical(m,517,797,step,l)]
 v=np.asarray(m.v);f=np.asarray(m.tr);used,iv=np.unique(f.ravel(),return_inverse=True);v=v[used];f=iv.reshape(f.shape);t=v[f];cr=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(cr,axis=1);assert area.min()>1.e-8
 # Actual closed directed-edge identity for both independent solids. No open rims.
 cc=Counter();direct=Counter()
 for a,b,c in f:
  for i,j in ((a,b),(b,c),(c,a)):cc[tuple(sorted((i,j)))]+=1;direct[(i,j)]+=1
 bad=[k for k,n in cc.items() if n!=2 or direct[k]!=1 or direct[(k[1],k[0])]!=1];assert not bad
 volume=float(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6);assert 3e6<volume<5e6
 # Area weights preserve authored source broad planes and keep sharp sides separate.
 gmap={g:i for i,g in enumerate(sorted(set(m.g)))};groups=np.array([gmap[g]for g in m.g]);keys=f+groups[:,None]*len(v);ids,inv=np.unique(keys.ravel(),return_inverse=True);inv=inv.reshape(-1,3);normals=np.zeros((len(ids),3),float)
 for k in range(3):np.add.at(normals,inv[:,k],cr)
 normals/=np.linalg.norm(normals,axis=1,keepdims=True)
 uv=np.asarray(m.uv).round(9);A=uv[:,1]-uv[:,0];B=uv[:,2]-uv[:,0];c=np.abs(A[:,0]*B[:,1]-A[:,1]*B[:,0]);assert min(c)>1e-16,(l,min(c))
 used,ui=np.unique(uv.reshape(-1,2),axis=0,return_inverse=True);ui=ui.reshape(-1,3)
 path=P/('SM_URB_Oriel_DraftedStone_'+l+'.obj')
 with path.open('w')as o:
  o.write('# Oriel architectural finish witness; two individually closed physical units, metre +Y up, +Z outward.\no Oriel_Drafted_'+l+'\ns on\n')
  np.savetxt(o,v*.001,'v %.9f %.9f %.9f');np.savetxt(o,used,'vt %.9f %.9f');np.savetxt(o,normals,'vn %.8f %.8f %.8f')
  q=np.stack([f+1,ui+1,inv+1],axis=-1).reshape(-1,9);np.savetxt(o,q,'f %d/%d/%d %d/%d/%d %d/%d/%d')
 return {'lod':l,'grid_target_spacing_mm':step,'units':units,'triangles':len(f),'vertices':len(v),'boundary_or_nonmanifold_edges':len(bad),'zero_uv_area':int((c<=1e-16).sum()),'minimum_triangle_area_mm2':float(area.min()/2),'signed_volume_mm3':volume,'surface_to_back_extent_mm':[float(v[:,2].min()),float(v[:,2].max())],'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
d={l:output(l,s)for l,s in [('Near',3.25),('Far',7.5),('Distant',20.)]}
(E:=r/'evidence'/'actual-geometric-construction.json').write_text(json.dumps(d,indent=2)+'\n');print([(l,x['triangles'],x['surface_to_back_extent_mm'])for l,x in d.items()])
