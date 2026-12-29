"""Eliminate two actual crossing lower returns and inverted fan triangles in the original Fenwick end faces. Only last 15 mm at each end changes. An affine contracting crown terminus preserves the already sculpted profile, rather than offsetting its tightly curved vertices past each other. Each simple end is ear-clipped with all actual side interface vertices retained."""
from pathlib import Path
import numpy as np,json,hashlib,argparse,sys
def c2(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def self_cross(P):
 d=np.roll(P,-1,axis=0)-P;delta=P[None]-P[:,None];den=c2(d[:,None],d[None]);mask=abs(den)>1.e-14;t=np.divide(c2(delta,d[None]),den,where=mask,out=np.zeros_like(den));u=np.divide(c2(delta,d[:,None]),den,where=mask,out=np.zeros_like(den));return int(np.triu(mask&(t>1e-5)&(t<1.-1e-5)&(u>1e-5)&(u<1.-1e-5)).sum())
def ears(p):
 n=len(p);ids=np.arange(n);area=c2(p,np.roll(p,-1,axis=0)).sum()/2;ids=ids if area>0 else ids[::-1];out=[]
 while len(ids)>3:
  best=None
  for j,ib in enumerate(ids):
   ia,ic=ids[j-1],ids[(j+1)%len(ids)];a,b,c=p[[ia,ib,ic]];normal=c2(b-a,c-a)
   if normal<=2.e-11:continue
   v=p[ids[(ids!=ia)&(ids!=ib)&(ids!=ic)]];tol=2.e-12
   if np.any((c2(b-a,v-a)>=-tol)&(c2(c-b,v-b)>=-tol)&(c2(a-c,v-c)>=-tol)):continue
   quality=normal/max(np.sum((a-b)**2),np.sum((a-c)**2),np.sum((c-b)**2))
   if best is None or quality>best[0]:best=(quality,j,[ia,ib,ic])
  assert best is not None,('could not make a physical ear',len(ids),n);out.append(best[2]);ids=np.delete(ids,best[1])
 out.append(ids.tolist());f=np.array(out);w=p[f];aa=c2(w[:,1]-w[:,0],w[:,2]-w[:,0]);assert aa.min()>1e-13 and abs(aa.sum()/2-abs(area))<1.e-7
 return f
def repair(inp,out,near):
 import form_hollis as H,author_fenwick as F
 H.MATS['FenwickConcrete']=(.26,.23,.19,0.,.82);src,allf=H.read(inp)[0];tri=src[allf,:3];sel=np.ptp(tri[:,:,0],axis=1)>1e-9;sf=allf[sel];caps=allf[~sel];U,idx,inv=np.unique(src[sf.ravel(),6:8],axis=0,return_index=True,return_inverse=True);P=src[sf.ravel()[idx],:3].copy();old=P.copy();faces=inv.reshape(-1,3);sec,norm=F.section(near);ar=np.r_[0,np.cumsum(np.linalg.norm(np.roll(sec,-1,axis=0)-sec,axis=1))];expected=1-(ar+.257)/1.4;ii=np.argmin(abs(U[:,1,None]-expected[None,:]),axis=1)%len(sec);b=.015*(1-np.sqrt(np.clip(1-(np.maximum(abs(P[:,0])-.985,0.)/.015)**2,0.,1.)));z0=P[:,2]+b*norm[ii,0];y0=P[:,1]+b*norm[ii,1];P[:,2]=z0*(1-b/.165);P[:,1]=.24+(y0-.24)*(1-b/.235);core=abs(P[:,0])<=.985;assert np.max(abs(P[core]-old[core]))<1e-15
 bad=np.cross(tri[~sel,1]-tri[~sel,0],tri[~sel,2]-tri[~sel,0])[:,0]*tri[~sel,0,0]<0;parts=[H.mesh(P,U,faces)];stats={}
 for end in [-1.,1.]:
  at=np.where(P[:,0]==end)[0];at=at[np.argsort(-U[at,1])];assert max(abs(P[at[0]]-P[at[-1]]))<1e-6;at=at[:-1];q=P[at];xy=q[:,1:];before=self_cross(old[at,1:]);after=self_cross(xy);assert after==0;ff=ears(xy);ff=ff if end>0 else ff[:,[1,0,2]];tb=q[ff];oriented=np.cross(tb[:,1]-tb[:,0],tb[:,2]-tb[:,0])[:,0]*end;assert np.min(oriented)>0
  # Two planar UV coordinates retained for fallback; native shared material uses world-space projection.
  uv=np.c_[(q[:,2]+.33)/1.4,1-(q[:,1]+.11)/1.4];parts.append(H.mesh(q,uv,ff));stats[str(end)]={'original_boundary_self_crossings':before,'corrected_boundary_self_crossings':after,'complete_ring_vertices':len(q),'all_real_ears':len(ff),'face_opposite_after':int(sum(oriented<0))}
 _,V,ff=H.merge('CastBody',parts);_,ids=np.unique(np.round(V[:,:3],7),axis=0,return_inverse=True);edges=np.sort(np.vstack([ids[ff[:,[0,1]]],ids[ff[:,[0,2]]],ids[ff[:,[1,2]]]]),axis=1);_,edgecounts=np.unique(edges,axis=0,return_counts=True);assert np.all(edgecounts==2)
 j=H.glb(out,[('CastBody','FenwickConcrete',V,ff)]);raw=F.finish_json(out);g=V[ff,:3];volume=np.einsum('ij,ij->i',g[:,0],np.cross(g[:,1],g[:,2])).sum()/6;assert .20<volume<.26
 v,ff2=H.read(out)[0];allq=v[ff2,:3];iscap=np.ptp(allq[:,:,0],axis=1)<1e-9;ori=np.cross(allq[iscap,1]-allq[iscap,0],allq[iscap,2]-allq[iscap,0])[:,0]*allq[iscap,0,0];vertexnorm=v[ff2[iscap],3]*allq[iscap,:,0];assert np.all(ori>0)and np.min(vertexnorm)>.999999
 j.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),enclosed_mesh_volume_m3=float(volume),closed_welded_boundary_or_nonmanifold_edges=0,terminal_check={'source':hashlib.sha256(inp.read_bytes()).hexdigest(),'both_ends':stats,'decoded_original_cap_reverse_winding_faces':int(bad.sum()),'actual_corrected_cap_reverse_winding_faces':int(sum(ori<=0)),'actual_native_min_outward_cap_vertex_normal':float(vertexnorm.min()),'total_corrected_swept_vertices':int(np.sum(np.linalg.norm(P-old,axis=1)>1e-8)),'whole_swept_vertices':len(P),'vertices_outside_last15mm_unchanged':int(core.sum()),'outside_15mm_largest_position_change_m':float(np.abs(P[core]-old[core]).max()),'max_local_revision_mm':float(np.linalg.norm(P-old,axis=1).max()*1000)})
 return j
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for name in ['kit','r1-source','r2-source','dense-original','sparse-original','dense-out','out','evidence']:p.add_argument('--'+name,required=True,type=Path)
 a=p.parse_args();sys.path[:0]=[str(x.resolve())for x in (a.kit,a.r1_source,a.r2_source)];import verify_entire_swept_surface as O;reg=json.loads((a.sparse_original/'physical-geometry-register.json').read_bytes());reg['revision']='R3.1 original actual end-cap optical geometry defects repaired, exact independently measured optimization compared with equivalently repaired full density reference.';report={}
 for t in ['Near','Far']:
  key='FenwickCourt-'+t+'.glb';dense=repair(a.dense_original/key,a.dense_out/key,t=='Near');sparse=repair(a.sparse_original/key,a.out/key,t=='Near');measure=O.run(a.dense_out/key,a.out/key);assert measure['entire_registered_swept_side_max_mm']<(.65 if t=='Near' else 1.55),(t,measure['entire_registered_swept_side_max_mm']);reg['tiers'][t].update(sparse,physical_registered_activation=measure['entire_registered_swept_side_max_mm']);report[t]={'dense_negative_to_positive':dense['terminal_check'],'production_positive':sparse['terminal_check'],'entire_bound_to_true_corrected_full_density':measure};print(t,sparse['total_triangles'],sparse['terminal_check']['decoded_original_cap_reverse_winding_faces'],sparse['terminal_check']['actual_corrected_cap_reverse_winding_faces'],measure['entire_registered_swept_side_max_mm'],flush=True)
 (a.out/'physical-geometry-register.json').write_text(json.dumps(reg,indent=2)+'\n');a.evidence.write_text(json.dumps(report,indent=2)+'\n')
