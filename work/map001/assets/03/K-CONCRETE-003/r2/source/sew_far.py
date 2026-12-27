"""Serrin R2 far-only sewing operation. R1 near+material remain byte-identical controls.
Read the original editable near/far OBJ; inherit complete inset coarse geometry and bridge
only the outer margin to the exact actual near perimeter at identical millimetre samples.
No additional map inventory slot and no new near geometry or pigment."""
from pathlib import Path
import os,sys,json,hashlib,collections
import numpy as np
from PIL import Image
from matplotlib.tri import Triangulation
base=Path(sys.argv[1]).resolve();r2=Path(sys.argv[2]).resolve();out=r2/'production';ev=r2/'evidence';out.mkdir(exist_ok=True,parents=True);ev.mkdir(exist_ok=True,parents=True)
W,H=768.,512.;h=lambda b:hashlib.sha256(b).hexdigest()
def parse(p):
 v=[];uv=[];front=[];fi=False
 with p.open() as rd:
  for ln in rd:
   a=ln.split()
   if not a:continue
   if a[0]=='v':v.append([float(t)*1000 for t in a[1:4]])
   elif a[0]=='usemtl':fi=' '.join(a[1:])=='Registered mineral face'
   elif a[0]=='f' and fi:front.append([int(t.split('/')[0])-1 for t in a[1:4]])
 return np.array(v),np.array(front,dtype=int)
nv,nf=parse(base/'production/SM_URB_Serrin_Near.obj');fv,ff=parse(base/'production/SM_URB_Serrin_Far.obj')
def boundary(v):return ((abs(v[:,0])<.0001)|(abs(v[:,0]-W)<.0001)|(abs(v[:,1])<.0001)|(abs(v[:,1]-H)<.0001))
# Only front indexed vertices are relevant. The cut-slab rear/source remains a neutral return.
outer_ids=np.intersect1d(np.unique(nf),np.where(boundary(nv))[0]);old_front=np.unique(ff);inner_ids=np.intersect1d(old_front,np.where(~boundary(fv))[0]);v=np.vstack([fv[inner_ids],nv[outer_ids]]);nl=len(inner_ids)
old_to_new=dict(zip(inner_ids,np.arange(nl)));keep=np.all(np.isin(ff,inner_ids),axis=1)
faces=[tuple(old_to_new[x] for x in tri) for tri in ff[keep]]
A=v[:nl];O=v[nl:]
def rims(A):
 # Walk CCW seen from +Z: bottom L→R, right B→T, top R→L, left T→B.
 x=A[:,0];y=A[:,1];tol=.00015;out=[]
 for sel,sort,rev in [(abs(y-y.min())<tol,x,False),(abs(x-x.max())<tol,y,False),(abs(y-y.max())<tol,x,True),(abs(x-x.min())<tol,y,True)]:
  ix=np.where(sel)[0];ix=ix[np.argsort(sort[ix])];out.append(ix[::-1] if rev else ix)
 assert all(out[i][-1]==out[(i+1)%4][0] for i in range(4))
 return out
ir=rims(A);orr=[z+nl for z in rims(O)]
assert len(np.unique(np.concatenate(orr)))==len(O)
def par(q):
 d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v[q,:2],axis=0),axis=1))];return d/d[-1]
for inside,outside in zip(ir,orr):
 u=par(inside);w=par(outside);i=j=0
 while i<len(inside)-1 or j<len(outside)-1:
  if j==len(outside)-1 or (i<len(inside)-1 and u[i+1]<=w[j+1]):
   q=[int(inside[i]),int(outside[j]),int(inside[i+1])];i+=1
  else:q=[int(inside[i]),int(outside[j]),int(outside[j+1])];j+=1
  a,b,c=v[q];area=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);assert abs(area)>.0001;faces.append(tuple(q if area>0 else q[::-1]))
F=np.array(faces);xyz=v[F];fn=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);assert fn[:,2].min()>0
N=np.zeros_like(v)
for k in range(3):np.add.at(N,F[:,k],fn)
N/=np.linalg.norm(N,axis=1)[:,None];UV=v[:,:2]/[W,H];perimeter=np.concatenate([q[:-1] for q in orr]);B=np.arange(len(v),len(v)+len(perimeter));back=v[perimeter].copy();back[:,2]=-8.;V=np.vstack([v,back,[W/2,H/2,-8.]])
edgeuv=[];edge_n=[];side=[];side_uv=[];side_n=[];dist=0.;o=len(UV);ni=len(N)
for j,k in enumerate(np.roll(np.arange(len(B)),-1)):
 a,c=perimeter[j],perimeter[k];b,e=B[j],B[k];dv=np.linalg.norm(V[c,:2]-V[a,:2]);u0,u1=dist/W,(dist+dv)/W;dist+=dv
 edgeuv.extend([(u0,(V[a,2]+8)/H),(u1,(V[c,2]+8)/H),(u0,0.),(u1,0.)])
 for tt,tu in [([c,a,b],[1,0,2]),([c,b,e],[1,2,3])]:
  pp=V[tt];n=np.cross(pp[1]-pp[0],pp[2]-pp[0]);n/=np.linalg.norm(n);edge_n.append(n);side.append(tt);side_uv.append(o+np.array(tu));side_n.append([ni]*3);ni+=1
 o+=4
cn=len(V)-1;capuv=V[np.r_[B,cn],:2]/[W,H];cix=np.arange(len(B))+o;cup=o+len(B);edge_n.append([0,0,-1])
for j,k in enumerate(np.roll(np.arange(len(B)),-1)):
 side.append([cn,B[k],B[j]]);side_uv.append([cup,cix[k],cix[j]]);side_n.append([ni]*3)
uv=np.vstack([UV,edgeuv,capuv]);norm=np.vstack([N,edge_n]);allf=np.vstack([F,side]);EE=np.vstack([allf[:,[0,1]],allf[:,[1,2]],allf[:,[2,0]]]);e,idx,ct=np.unique(np.sort(EE,axis=1),axis=0,return_inverse=True,return_counts=True);assert np.all(ct==2) and not np.any(np.bincount(idx,weights=np.where(EE[:,0]>EE[:,1],1,-1)))
file=out/'SM_URB_Serrin_Far.obj'
with file.open('w') as w:
 w.write('# Serrin R2, original molded concrete: reduced actual interior, exact near-compatible rim. Metres.\nmtllib Serrin.mtl\no Serrin\n')
 for pt in V*.001:w.write('v %.8f %.8f %.8f\n'%tuple(pt))
 for tu in uv:w.write('vt %.7f %.7f\n'%tuple(tu))
 for n in norm:w.write('vn %.7f %.7f %.7f\n'%tuple(n))
 w.write('usemtl Registered mineral face\n')
 for q in F:w.write('f '+' '.join('%d/%d/%d'%(j+1,j+1,j+1) for j in q)+'\n')
 w.write('usemtl Undecorated cut return\n')
 for a,b,c in zip(side,side_uv,side_n):w.write('f '+' '.join('%d/%d/%d'%(i+1,j+1,k+1) for i,j,k in zip(a,b,c))+'\n')
# Face compensation must be recomputed for the *actual* complete topology, not the obsolete rectangular blend.
D=2*np.asarray(Image.open(base/'production/Serrin_NormalFlatGL.png'),dtype=float)/255.-1
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
D=unit(D);hh,ww=D.shape[:2];Xp,Yp=np.meshgrid((np.arange(ww)+.5)*W/ww,H-(np.arange(hh)+.5)*H/hh);tri=Triangulation(v[:,0],v[:,1],triangles=F);ids=tri.get_trifinder()(Xp,Yp);assert ids.min()>=0
a=v[F[ids][:,:,0],:2];b=v[F[ids][:,:,1],:2];c=v[F[ids][:,:,2],:2];ba=b-a;ca=c-a;pa=np.stack([Xp,Yp],2)-a;k=lambda m,n: m[:,:,0]*n[:,:,1]-m[:,:,1]*n[:,:,0]
den=k(ba,ca);beta=k(pa,ca)/den;gamma=k(ba,pa)/den;alpha=1-beta-gamma;G=unit(N[F[ids][:,:,0]]*alpha[:,:,None]+N[F[ids][:,:,1]]*beta[:,:,None]+N[F[ids][:,:,2]]*gamma[:,:,None]);T=unit(np.stack([np.ones((hh,ww)),np.zeros((hh,ww)),-G[:,:,0]/G[:,:,2]],2));B0=unit(np.cross(G,T));dot=lambda a,b:np.sum(a*b,axis=-1);R=np.stack([dot(D,T),dot(D,B0),dot(D,G)],2);assert R[:,:,2].min()>.25
Q=np.uint8(np.rint(np.clip(R*.5+.5,0,1)*255));qpath=out/'Serrin_NormalFarMatchedGL.png';Image.fromarray(Q).save(qpath,compress_level=8)
q=unit(2*Q.astype('f')/255.-1);pred=unit(T*q[:,:,0,None]+B0*q[:,:,1,None]+G*q[:,:,2,None]);wrong=unit(T*D[:,:,0,None]+B0*D[:,:,1,None]+G*D[:,:,2,None]);deg=lambda a:np.rad2deg(np.arccos(np.clip(dot(D,a),-1,1)));recon=np.percentile(deg(pred),[50,95,99,100]);bad=np.percentile(deg(wrong),[50,95,99,100]);assert recon[2]<.65 and bad[2]>.9
orig=json.loads((base/'evidence/true-native-shape.json').read_text());tin=next(x for x in orig['tiers'] if x['tier']=='Far')
# Restore expected native probes from every surface quadrant, including new transition ring and extremum.
probes=np.unique(np.r_[np.argmin(v[:,2]),np.argmax(v[:,2]),np.rint(np.linspace(0,len(v)-1,65)).astype(int)]);probe=v[probes]
tin.update({'sha256':h(file.read_bytes()),'bytes':file.stat().st_size,'triangles':len(allf),'front_triangles':len(F),'unique_position_indices':len(V),'closed_consistently_wound_edges':len(e),'front_range_mm':[float(v[:,2].min()),float(v[:,2].max())],'minimum_doubled_area_mm2':None,'front_vertex_probes_xyz_mm':probe.tolist()})
(ev/'true-native-shape.json').write_text(json.dumps(orig,indent=2)+'\n')
op=json.loads((base/'evidence/residual-optical-registration.json').read_text());far=next(x for x in op if x['tier']=='Far');far.update({'sha256':h(qpath.read_bytes()),'bytes':qpath.stat().st_size,'p50_p95_p99_max_residual_reconstruction_error_degrees':recon.tolist(),'p50_p95_p99_max_wrong_full_normal_on_actual_geometry_degrees':bad.tolist(),'actual_triangle_raster_samples':hh*ww})
(ev/'residual-optical-registration.json').write_text(json.dumps(op,indent=2)+'\n')
outrec={'id':'K-CONCRETE-003 R2, not a new slot','change':'Only the reduced mesh perimeter and corresponding far-only tangent normal field. Near and pigments are immutable R1 inputs.','near_original_sha256':h((base/'production/SM_URB_Serrin_Near.obj').read_bytes()),'r1_frozen_far_sha256':h((base/'production/SM_URB_Serrin_Far.obj').read_bytes()),'new_far_sha256':h(file.read_bytes()),'signed_volume_test':'Closed; every undirected edge has two opposite-wound users','retained_inset_original_vertices':len(inner_ids),'retained_inset_original_triangles':int(np.sum(keep)),'identical_full_detail_rim_positions':len(outer_ids),'far_original_triangles':int(next(x for x in json.loads((base/'evidence/true-native-shape.json').read_text())['tiers'] if x['tier']=='Far')['triangles']),'far_r2_triangles':len(allf),'reduced_versus_near':len(allf)/next(x for x in orig['tiers'] if x['tier']=='Near')['triangles'],'native_received_edge_proof':'Pending actual native import/retest; do not call integrated.'}
(ev/'far-sewn-source.json').write_text(json.dumps(outrec,indent=2)+'\n');print(outrec['far_r2_triangles'],outrec['identical_full_detail_rim_positions'],recon,bad)

