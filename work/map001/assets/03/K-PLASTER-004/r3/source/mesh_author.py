"""Original editable mineral, primer and thin-film solid geometry. OBJ is in metres, +Y up / +Z toward viewer."""
from pathlib import Path
import sys,hashlib,json
from collections import defaultdict
import numpy as np
import profile as g
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def make(tier,N,radial,flatten=False):
 t=np.linspace(0,g.TWOPI,143 if tier=='far' else N,endpoint=False);K=g.C;W,H_=g.W,g.H
 corners=np.array([[0,0],[0,H_],[W,H_],[W,0]])
 t=np.sort(np.unique(np.round(np.r_[t,np.mod(np.arctan2(corners[:,1]-K[1],corners[:,0]-K[0]),g.TWOPI)],12)))
 if tier=='far':
  # Preserve physically significant tears (including primer shelf) and detached lip Z in the close
  # contour, before simplifying only the radial relief. Uniform angles had moved three shelf tests into paint.
  angles=np.r_[t,t[0]+g.TWOPI];u0=np.stack((np.cos(angles),np.sin(angles)),axis=1);rr=g.ring(angles);pr=g.primer_r(angles)
  rr3=lambda r,z:np.column_stack((K+r[:,None]*u0,z))
  curves=[rr3(rr,g.pth(angles)+g.lift(rr,angles)+g.sth(angles,rr)),rr3(pr,g.pth(angles)),rr3(rr,g.pth(angles))]
  required={0,len(t)};ct=np.mod(np.arctan2(corners[:,1]-K[1],corners[:,0]-K[0]),g.TWOPI)
  for angle in np.r_[np.arange(0,g.TWOPI,.19),ct]:required.add(int(np.argmin(np.abs(angles-angle))))
  keep=set(required)
  def split(lo,hi):
   if hi<=lo+1:return
   errors=np.zeros(hi-lo-1);frac=(angles[lo+1:hi]-angles[lo])/(angles[hi]-angles[lo])
   for c in curves:errors=np.maximum(errors,np.linalg.norm(c[lo+1:hi]-(c[lo]+frac[:,None]*(c[hi]-c[lo])),axis=1))
   k=int(np.argmax(errors))
   if errors[k]>.102:j=lo+1+k;keep.add(j);split(lo,j);split(j,hi)
  must=sorted(required)
  for lo,hi in zip(must[:-1],must[1:]):split(lo,hi)
  t=t[sorted(i for i in keep if i<len(t))]
 nn=len(t);unit=np.stack((np.cos(t),np.sin(t)),axis=-1);limit=np.min(np.where(unit>0,(np.array([W,H_])-K)/np.maximum(unit,1e-12),-K/np.minimum(unit,-1e-12)),axis=1)
 ri=g.ring(t);rp=g.primer_r(t);v=[];f=[];ro=[]; groups=['LimeBody','MineralCut','PrimerField','PrimerRim','PaintFace','PaintFilmEdge','PaintReverse'];group_parts={}
 def verts(R,Z):
  R=np.broadcast_to(R,(nn,));Z=np.broadcast_to(Z,(nn,));xx=K+unit*R[:,None];idx=len(v);v.extend(np.column_stack((xx,Z)).tolist());return np.arange(idx,idx+nn)
 def face(idx,expected,role):
  a,b,c=np.asarray([v[j] for j in idx]);n=np.cross(b-a,c-a)
  if np.linalg.norm(n)<1e-12:raise ArithmeticError(('degenerate',tier,role,idx))
  if n@expected<0:idx=idx[0],idx[2],idx[1]
  f.append(idx);ro.append(role)
 def ann(a,b,e,role):
  for j in range(nn):
   k=(j+1)%nn;normal=e if np.ndim(e)==1 else (e[j]+e[k])*.5
   face((a[j],b[j],b[k]),normal,role);face((a[j],b[k],a[k]),normal,role)
 up=np.array([0,0,1]);dn=-up;outer=np.column_stack((unit,np.zeros(nn)))
 def center_cap(ii,cen,zexp,role):
  i=len(v);v.append(cen)
  for j in range(nn):face((i,ii[j],ii[(j+1)%nn]),zexp,role)
 def grid(rs,zf,role,normal):
  sets=[]
  for r in rs:
   q=verts(r,zf(r))
   if sets:ann(sets[-1],q,normal,role)
   sets.append(q)
  return sets
 # Closed mineral support. Geometry between the coats is exactly planar, intentionally bonded;
 # exposed mineral is displaced only where it surfaces, leaving the coating's different radial sample rates harmless.
 sr=[rp*j/radial for j in range(1,radial+1)]+[rp+(limit-rp)*j/4 for j in range(1,5)]
 ss=grid(sr,lambda r:g.substrate(r,t),'LimeBody',up);cz=float(g.substrate(0.,0.));center_cap(ss[0],[*K,cz],up,'LimeBody');sb=verts(limit,-7.5);ann(ss[-1],sb,outer,'MineralCut');center_cap(sb,[*K,-7.5],dn,'MineralCut')
 # Thin primer physically remains proud of exposed white lime and below the separate colored finish.
 def prich(r):return g.pth(t)
 def zero(r):return np.zeros_like(r)
 def rings(inner,steps):
  rs=[inner*(1.)+s for s in steps];last=rs[-1]
  for j in [1,2,3,4]:rs.append(last+(limit-last)*j/4)
  return rs
 pr=rings(rp,[0,.42,1.3,3.2,7.0,12.]) if tier=='near' or flatten else rings(rp,[0,1.3,4.0,12.])
 def shell(rs,topfun,botfun,rim,toprole,bottomrole):
  hi=grid(rs,topfun,toprole,up);lo=grid(rs,botfun,bottomrole,dn);ann(hi[0],lo[0],-outer,rim);ann(hi[-1],lo[-1],outer,rim)
 shell(pr,prich,zero,'PrimerRim','PrimerField','PrimerRim')
 steps=[0,.25,.6,1.2,2.0,3.,4.4,6.,8.,10.5,14] if not tier=='far' else [0,.7,2.4,5.,8.5,14.]
 skinrows=rings(ri,steps)
 def bottom(r):return g.pth(t)+(0. if flatten else g.lift(r,t))
 shell(skinrows,lambda r:bottom(r)+g.sth(t,r),bottom,'PaintFilmEdge','PaintFace','PaintReverse')
 V=np.array(v);F=np.array(f);tri=V[F];Nraw=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);assert np.all(np.linalg.norm(Nraw,axis=1)>1e-12)
 # Split vertex normals by physical face material role, preventing a paint edge from shading like a tube.
 normals=defaultdict(lambda:np.zeros(3))
 for fi,ro0,n in zip(F,ro,Nraw):
  for j in fi:normals[ro0,int(j)]+=n
 ni={};ns=[]
 for k,n in normals.items():
  n/=np.linalg.norm(n);ni[k]=len(ns);ns.append(n)
 # The previous projection onto XY made genuine vertical material cuts have zero UV area.
 # Unwrap each actual cut's arc-length coordinate against its thickness (both measured in mm).
 # Preserve planar UV and normals on every front/back; each brittle rim segment gets its true
 # flat geometric fracture normal, never a tube shaded around an acute broken corner.
 xys=V[:,:2]-K; rr_all=np.linalg.norm(xys,axis=1)
 aa=np.mod(np.arctan2(xys[:,1],xys[:,0]),g.TWOPI);neigh=np.argmin(abs(np.angle(np.exp(1j*(aa[:,None]-t[None,:])))),axis=1)
 curve_uv={}
 for typ,R in [('outer',limit),('paint',ri),('prime',rp)]:
  pts=K+unit*R[:,None];d=np.linalg.norm(np.roll(pts,-1,axis=0)-pts,axis=1);curve_uv[typ]=(np.r_[0,np.cumsum(d)[:-1]],d.sum())
 tv=list(map(tuple,V[:,:2]/np.array([W,H_])));fv=[];fn=[];ts={};en={};zero_uv=0;side_uvs=0
 for j,(idx,role,no) in enumerate(zip(F,ro,Nraw)):
  no=no/np.linalg.norm(no);side=(abs(no[2])<.0003 and role in ['MineralCut','PrimerRim','PaintFilmEdge']);uu=[];vv=[]
  if side:
   style='outer' if np.max(abs(limit[neigh[idx]]-rr_all[idx]))<.001 else ('paint' if role=='PaintFilmEdge' else 'prime')
   cum,total=curve_uv[style];us=cum[neigh[idx]].copy()
   if max(us)-min(us)>total*.5:us[us<total*.5]+=total
   nk=tuple(np.round(no,7))
   if nk not in en:en[nk]=len(ns);ns.append(no)
   for i,u in zip(idx,us):
    # The tiny side is deliberately mapped to its true fraction of optical texel size.
    uv=(float(u/W),float(V[i,2]/H_+.5));key=(style,round(uv[0],10),round(uv[1],10))
    if key not in ts:ts[key]=len(tv);tv.append(uv)
    uu.append(ts[key]);vv.append(en[nk])
   side_uvs+=1
  else:
   uu=list(map(int,idx));vv=[ni[role,int(i)] for i in idx]
  uvtri=np.array([tv[i] for i in uu]);ua=uvtri[1]-uvtri[0];ub=uvtri[2]-uvtri[0]
  if abs(ua[0]*ub[1]-ua[1]*ub[0])<1.e-13:zero_uv+=1
  fv.append(uu);fn.append(vv)
 assert zero_uv==0,(tier,zero_uv)
 p=out/('SM_URB_LedaLime_'+tier+'.obj')
 with p.open('w') as w:
  w.write('# Leda / angular three-layer lime render in metres; original source; cut and backside retained.\nmtllib Leda.mtl\n')
  for x,y,z in V:w.write('v %.9f %.9f %.9f\n'%(x/1000,y/1000,z/1000))
  for u,v0 in tv:w.write('vt %.9f %.9f\n'%(u,v0))
  for n in ns:w.write('vn %.7f %.7f %.7f\n'%tuple(n))
  for name in groups:
   w.write('g '+name+'\nusemtl '+name+'\n')
   for face0,role,ui,normal_i in zip(F,ro,fv,fn):
    if role==name:w.write('f '+' '.join('%s/%s/%s'%(int(i)+1,int(u)+1,int(n)+1) for i,u,n in zip(face0,ui,normal_i))+'\n')
 summary={'mesh':p.name,'sha256':H(p),'bytes':p.stat().st_size,'triangles':len(f),'vertices':len(V),'physically_unwrapped_cut_triangles':side_uvs,'zero_area_source_uv_triangles':zero_uv,'physical_components':3,'bbox_mm':[V.min(0).tolist(),V.max(0).tolist()],'tier':tier,'face_groups':{k:ro.count(k) for k in groups},'intended_contact':'3 closed bodies including intentionally bonded mineral/primer and contacted underside outside peeled area. No gameplay collision. Flattened control changes only folded air gap, leaves original outer tear and paint thickness.','grid_angles':nn,'finite_source_grains':len(g.coarse_grains)};return summary
mats={'LimeBody':[.72,.69,.61],'MineralCut':[.57,.55,.47],'PrimerField':[.82,.78,.67],'PrimerRim':[.75,.71,.60],'PaintFace':[.37,.51,.46],'PaintFilmEdge':[.49,.58,.49],'PaintReverse':[.55,.63,.54]}
(out/'Leda.mtl').write_text('# Original fallback colors only. Native optical material resources are assigned after import.\n'+''.join('newmtl '+k+'\nKd '+' '.join(str(v) for v in c)+'\nKs 0.12 0.12 0.12\nNs 28\n\n' for k,c in mats.items()))
j=[make('near',143,17),make('far',62,7),make('bonded_control',143,17,True)]
p=out.parent/'evidence/mesh-source.json';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps({'id':'K-PLASTER-004','status':'Editable source and original manufactured geometry only. Full functional material/evidence not yet accepted.','files':j},indent=2)+'\n')
print([(x['tier'],x['triangles'],x['bytes']) for x in j])
