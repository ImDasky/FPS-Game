"""Three closed distance tiers of physically displacing bounded source silt. No triangulation of the full 2.3M pixel photo; adapt to true measured height error on a documented fine reference grid."""
from pathlib import Path
from collections import Counter
import numpy as np,json,hashlib
from PIL import Image
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates
from scipy.stats import qmc
r=Path(__file__).resolve().parents[1];P=r/'production';E=r/'evidence';data=np.asarray(Image.open(P/'Ashdown_InstalledY16.png'),float);dry=np.asarray(Image.open(P/'Ashdown_UnfilledControlY16.png'),float);h,w=data.shape
def field(x,t,photo=data):
 a,b=np.broadcast_arrays(x,t);uv=[np.asarray(b).ravel()*h/970-.5,np.asarray(a).ravel()*w/570-.5];return (50+35*map_coordinates(photo,uv,order=1,mode='nearest')/65535).reshape(a.shape)
levels=[('Near',3.8,.30,7),('Far',10.,.81,5),('Distant',23.,1.48,3)]
def half(t,s):
 q=np.linspace(0,t,max(3,int(np.ceil(t/s))+1));return q
def build(tier,step,tol,stride):
 xs=half(570,step);ts=half(970,step);X,T=np.meshgrid(xs,ts);Z=field(X,T);ny,nx=Z.shape;coords=np.column_stack([X.ravel(),T.ravel()]);yy=Z.ravel();idx=np.arange(len(yy)).reshape(ny,nx)
 def edge_pick(ss,spacing):
  return sorted({0,len(ss)-1,*[int(np.argmin(np.abs(ss-i))) for i in np.arange(0,float(ss[-1]),spacing)]})
 e=20 if tier=='Near'else(36 if tier=='Far'else 64);ee=edge_pick(xs,e);ff=edge_pick(ts,e)
 perimeter=[*(idx[0,i]for i in ee[:-1]),*(idx[i,-1]for i in ff[:-1]),*(idx[-1,i]for i in ee[:0:-1]),*(idx[i,0]for i in ff[:0:-1])];interior=np.ones_like(idx,dtype=bool);interior[[0,-1]]=False;interior[:,[0,-1]]=False;interior=interior.ravel()
 selected=np.unique(np.r_[perimeter,idx[1:-1:stride,1:-1:stride].ravel()]);log=[]
 for iteration in range(32):
  D=Delaunay(coords[selected]);ids=D.find_simplex(coords);good=(ids>=0)&interior;tri=ids.clip(min=0);mat=D.transform[tri];u=np.einsum('ijk,ik->ij',mat[:,:2,:],coords-mat[:,2,:]);u=np.c_[u,1-u.sum(1)];proj=np.einsum('ij,ij->i',u,yy[selected[D.simplices[tri]]]);err=np.abs(proj-yy);err[~good]=0;err[selected]=0;order=np.flatnonzero(err>tol+1.e-6);log.append([len(selected),float(err.max()),len(order)])
  if len(order)==0:break
  order=order[np.argsort(-err[order])];_,first=np.unique(ids[order],return_index=True);selected=np.unique(np.r_[selected,order[first]])
 assert not len(order)
 # Y-up native, t -> -Z. Cross of +x then +t points +Y. Top triangles use photographic UV [x,1-t] in native indexed OBJ.
 C=coords[selected];v=np.c_[C[:,0],yy[selected],-C[:,1]].tolist();f=D.simplices.copy();A=C[f[:,1]]-C[f[:,0]];B=C[f[:,2]]-C[f[:,0]];flip=A[:,0]*B[:,1]-A[:,1]*B[:,0]<0;f[flip]=f[flip][:,[0,2,1]];top_count=len(f);faces=list(map(list,f));groups=['top']*len(f);uv=np.c_[C[:,0]/570,1.-C[:,1]/970];charts=list(uv[f]);pindex={s:n for n,s in enumerate(selected)};per=[pindex[k]for k in perimeter]
 back=[]
 for i in per:
  x,y,z=v[i];back.append(len(v));v.append([x,41.0,z])
 centre=len(v);v.append([285.,41.,-485.])
 def uvq(q,kind):
  x,y,nz=q
  if kind=='t0':return [x/570,1-(75.5-y)/970]
  if kind=='t1':return [x/570,(75.5-y)/970]
  if kind=='x0':return [(75.5-y)/570,1+nz/970]
  if kind=='x1':return [1-(75.5-y)/570,1+nz/970]
  return [x/570,1+nz/970]
 for i,a in enumerate(per):
  k=(i+1)%len(per);b=per[k];aa=back[i];bb=back[k];p1,p2=v[a],v[b]
  if abs(p1[2])+abs(p2[2])<1.e-6:kind='t0'
  elif abs(p1[2]+970)+abs(p2[2]+970)<1.e-6:kind='t1'
  elif abs(p1[0])+abs(p2[0])<1.e-6:kind='x0'
  else:kind='x1'
  for tri,g in [([a,aa,bb],kind),([a,bb,b],kind),([centre,bb,aa],'base')]:
   faces.append(tri);groups.append(g);charts.append([uvq(v[ii],g)for ii in tri])
 V=np.array(v);F=np.asarray(faces,dtype=int);TT=V[F];nr=np.cross(TT[:,1]-TT[:,0],TT[:,2]-TT[:,0]);area=np.linalg.norm(nr,axis=1)*.5;volume=float(np.einsum('ij,ij->i',TT[:,0],np.cross(TT[:,1],TT[:,2])).sum()/6);assert min(area)>1e-8 and volume>8e6,(min(area),volume)
 d=Counter();c=Counter()
 for a,b,c_ in F:
  for pair in [(a,b),(b,c_),(c_,a)]:d[pair]+=1;c[tuple(sorted(pair))]+=1
 assert all(v_==2 and d[k]==1 and d[k[::-1]]==1 for k,v_ in c.items())
 keys={g:i for i,g in enumerate(sorted(set(groups)))};groupidx=np.array([keys[t] for t in groups]);uni,ri=np.unique((F+len(V)*groupidx[:,None]).ravel(),return_inverse=True);ri=ri.reshape(F.shape);norms=np.zeros((len(uni),3))
 for i in range(3):np.add.at(norms,ri[:,i],nr)
 norms/=np.linalg.norm(norms,axis=1,keepdims=True);uv_array=np.round(charts,9);A=uv_array[:,1]-uv_array[:,0];B=uv_array[:,2]-uv_array[:,0];uvarea=np.abs(A[:,0]*B[:,1]-A[:,1]*B[:,0]);assert uvarea.min()>1e-15
 U,ui=np.unique(uv_array.reshape(-1,2),axis=0,return_inverse=True);ui=ui.reshape(F.shape);fp=P/('SM_URB_Ashdown_Sediment_'+tier+'.obj')
 with fp.open('w')as dst:
  dst.write('# Ground in metres, Godot +Y up and -Z towards rear of 0.57 x 0.97m decorative urban garden. Closed solid, no game collision.\no Ashdown'+tier+'\ns on\n');np.savetxt(dst,V*.001,'v %.9f %.9f %.9f');np.savetxt(dst,U,'vt %.9f %.9f');np.savetxt(dst,norms,'vn %.8f %.8f %.8f');np.savetxt(dst,np.stack([F+1,ui+1,ri+1],axis=-1).reshape(-1,9),'f %d/%d/%d %d/%d/%d %d/%d/%d')
 return dict(tier=tier,grid_spacing_mm=step,accuracy_gate_mm=tol,registered_grid_points=interior.sum().item(),max_remaining_grid_error=log[-1][1],refinement_history=log,triangles=len(F),top_triangles=top_count,triangles_uniform_grid_equivalent=2*(nx-1)*(ny-1),vertices=len(V),zero_uv_areas=(uvarea<=1e-15).sum().item(),open_edges=0,signed_enclosed_volume_mm3=volume,source_bytes=fp.stat().st_size,source_SHA256=hashlib.sha256(fp.read_bytes()).hexdigest())
result={L:build(L,g,err,st)for L,g,err,st in levels};E.joinpath('genuine-construction.json').write_text(json.dumps(result,indent=2)+'\n')
# Independent Halton high-bit reader, plus deliberately target physical fissure throats using original stock low sample positions.
uv=qmc.Halton(d=2,scramble=False).random(800)[1:];xx=3+(570-6)*uv[:,0];tt=3+(970-6)*uv[:,1];old=field(xx,tt,dry);new=field(xx,tt);rows=[[float(a),float(b),float(c),float(d)]for a,b,c,d in zip(xx,tt,new,old)]
yy,cc=np.nonzero((data-dry)>3000)
if len(cc):
 for i in np.linspace(0,len(cc)-1,101).astype(int):
  x=(cc[i]+.5)*570/w;t=(yy[i]+.5)*970/h;rows.append([float(x),float(t),float(field(x,t)),float(field(x,t,dry))])
(E/'independent-height-controls.json').write_text(json.dumps(dict(role='Seed independently over actual full map after building geometry; extra low active silt positions are deliberately included to challenge the motion-free infill control. Last value is pre-silt height for a deliberate negative.',count=len(rows),stations=rows),separators=(',',':'))+'\n');print([(k,v['triangles'],v['registered_grid_points'],v['max_remaining_grid_error'])for k,v in result.items()])
