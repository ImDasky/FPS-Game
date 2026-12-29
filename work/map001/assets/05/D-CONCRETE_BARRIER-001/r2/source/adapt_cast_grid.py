"""Adaptive physical retopology for the actual R1 original. RDP on a complete x section, then each real closed profile, with explicit monotone triangle stitch. No visual-only deletion of its back, true feet, rounded ends, form marks or underside."""
from pathlib import Path
import argparse,sys,json,hashlib
import numpy as np
from PIL import Image
import matplotlib.tri as mtri
def split_poly(p,lo,hi,eps):
 if hi-lo<=1:return [lo,hi]
 a=p[lo];d=p[hi]-a;dot=np.sum(d*d)
 z=p[lo+1:hi]-a;u=np.clip((z*d).sum(1)/max(dot,1e-30),0,1);err=np.linalg.norm(z-u[:,None]*d,axis=1);k=int(np.argmax(err))+lo+1
 if err[k-lo-1]<=eps:return[lo,hi]
 return split_poly(p,lo,k,eps)[:-1]+split_poly(p,k,hi,eps)
def split_full(geom,x,l,h,eps):
 if h-l<=1:return[l,h]
 frac=(x[l+1:h]-x[l])/(x[h]-x[l]);interp=geom[l][None,:,:]*(1-frac[:,None,None])+geom[h][None,:,:]*frac[:,None,None];err=np.sqrt(np.sum((geom[l+1:h]-interp)**2,axis=2)).max(1);k=l+1+int(np.argmax(err))
 return [l,h]if err[k-l-1]<=eps else split_full(geom,x,l,k,eps)[:-1]+split_full(geom,x,k,h,eps)
def measured(oldp,uv,q,qt,ff,bound):
 tri=mtri.Triangulation(qt[:,0],qt[:,1],ff);which=tri.get_trifinder()(uv[:,0],uv[:,1]);assert (which>=0).all(),int((which<0).sum());v=qt[ff[which]];e=np.stack([v[:,1]-v[:,0],v[:,2]-v[:,0]],axis=2);w=np.linalg.solve(e,(uv-v[:,0])[...,None])[...,0];qq=q[ff[which]];got=qq[:,0]*(1-w.sum(1))[:,None]+qq[:,1]*w[:,0,None]+qq[:,2]*w[:,1,None];err=np.linalg.norm(got-oldp,axis=1);return np.nonzero(err>bound)[0],{'exact_R1_skin_vertices_against_new_actual_fans':len(err),'max_mm':float(err.max()*1000),'p99_mm':float(np.quantile(err,.99)*1000),'rms_mm':float(np.sqrt(np.mean(err*err))*1000)}
def retopo(opt,reg,epsx,epsp,bound,protect=None,it=0):
 if protect is None:protect={}
 body,uv,original=opt[0];nx=reg['axis_stations'];nr=reg['perimeter_stations'];p=body.reshape(nx,nr+1,3);t=uv.reshape(nx,nr+1,2);x=p[:,0,0];xi=split_full(p,x,0,nx-1,epsx);pins=[-.715,-.49,0,.53,.715]
 xi=sorted(set(xi+[int(np.argmin(abs(x-z)))for z in pins]+list(protect)));pos=[];tex=[];faces=[];rows=[]
 for i in xi:
  # First and last coordinate at the UV seam coincide; split at most distant corner before simplifying closed profile. Keep extrema/lowest contact point and crown independent.
  k=int(np.argmax(np.linalg.norm(p[i]-p[i,0],axis=1)));anchors=sorted(set([0,nr,k,int(np.argmax(p[i,:,1])),int(np.argmin(p[i,:,1])),int(np.argmax(p[i,:,2])),int(np.argmin(p[i,:,2]))]));rr=[]
  for l,h in zip(anchors,anchors[1:]):rr.extend(split_poly(p[i],l,h,epsp)[:-1])
  rr.append(nr);rr=sorted(set(rr)|protect.get(i,set()));indexes=np.arange(len(pos),len(pos)+len(rr));pos.extend(p[i,rr]);tex.extend(t[i,rr]);rows.append((rr,indexes))
 for l,r in zip(rows,rows[1:]):
  ll,li=l;rr,ri=r;ia=ib=0
  while ia<len(ll)-1 or ib<len(rr)-1:
   aa=ll[ia+1]if ia+1<len(ll)else 1e9;bb=rr[ib+1]if ib+1<len(rr)else 1e9
   if aa==bb:
    faces.extend([(li[ia],ri[ib],ri[ib+1]),(li[ia],ri[ib+1],li[ia+1])]);ia+=1;ib+=1
   elif aa<bb:faces.append((li[ia],ri[ib],li[ia+1]));ia+=1
   else:faces.append((li[ia],ri[ib],ri[ib+1]));ib+=1
 q=np.asarray(pos);qt=np.asarray(tex);ff=np.asarray(faces);a=q[ff];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);j=np.argmax(a.mean(1)[:,2]);ff=ff[:,[0,2,1]]if fn[j,2]<0 else ff;slices=[(q,qt,ff)]
 for idx,sign in [(0,-1),(-1,1)]:
  js=rows[idx][1][:-1];ring=q[js];center=ring.mean(0);vv=np.vstack([center[None],ring]);uv2=np.c_[(vv[:,2]+.33)/1.4,1-(vv[:,1]+.11)/1.4];nn=len(ring);fc=np.asarray([(0,k+1,(k+1)%nn+1)for k in range(nn)]);ab=vv[fc];normal=np.cross(ab[:,1]-ab[:,0],ab[:,2]-ab[:,0]);fc=fc[:,[0,2,1]]if np.sign(np.median(normal[:,0]))!=sign else fc;slices.append((vv,uv2,fc))
 off,diag=measured(body,uv,q,qt,ff,bound)
 if len(off) and it<4:
  for oid in off:
   col,k=divmod(int(oid),nr+1)
   for a in [col]:protect.setdefault(a,set()).update(max(0,min(nr,k+d))for d in [-1,0,1])
  return retopo(opt,reg,epsx,epsp,bound,protect,it+1)
 diag.update(corrective_refine_iterations=it,remaining_samples_over_target=int(len(off)),sweep_sections=len(xi),smallest_profile_sample_count=min(len(r[0])for r in rows),largest_profile_sample_count=max(len(r[0])for r in rows),r1_original_samples_per_profile=nr,r1_original_sections=nx,near_field_target_mm=epsx*1000,cross_profile_target_mm=epsp*1000)
 return slices,diag
def main():
 p=argparse.ArgumentParser()
 for k in ['kit','r1-source','r1-production','source-height','out']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();sys.path[:0]=[str(a.kit.resolve()),str(a.r1_source.resolve())];import form_hollis as H,author_fenwick as F
 assert hashlib.sha256(a.source_height.read_bytes()).hexdigest()=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508';scan=np.asarray(Image.open(a.source_height),float)/65535;r=json.loads((a.r1_production/'physical-geometry-register.json').read_bytes());r['revision']='R2 explicit adaptive watertight geometry; independently bound against every decoded original sample at fixed physical UV (not an image-space optimization claim)';H.MATS['FenwickConcrete']=(.26,.23,.19,0.,.82)
 for n in ['Near','Far']:
  ref=r['tiers'][n];raw,reg=F.build(n=='Near',scan);d,diag=retopo(raw,reg,*( (.00025,.00022,.00060)if n=='Near'else(.00070,.00065,.00145)));assert diag['max_mm']<(1.25 if n=='Near'else 3.5),(n,diag);parts=[H.mesh(pp,tt,ff)for pp,tt,ff in d];_,v,ff=H.merge('CastBody',parts);_,idx=np.unique(np.round(v[:,:3],7),axis=0,return_inverse=True);edges=np.sort(np.vstack([idx[ff[:,[0,1]]],idx[ff[:,[1,2]]],idx[ff[:,[2,0]]]]),axis=1);_,cnt=np.unique(edges,axis=0,return_counts=True);assert np.all(cnt==2),(n,np.unique(cnt,return_counts=True));file=a.out/('FenwickCourt-'+n+'.glb');q=H.glb(file,[('CastBody','FenwickConcrete',v,ff)]);native=F.finish_json(file);tri=v[:,:3][ff];vol=np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6;assert abs(vol-ref['enclosed_mesh_volume_m3'])<.002;r['tiers'][n]=dict(q,**reg,bytes=len(native),sha256=hashlib.sha256(native).hexdigest(),r1_native_triangles=ref['total_triangles'],enclosed_mesh_volume_m3=float(vol),closed_welded_boundary_or_nonmanifold_edges=0,physical_registered_error=diag);print(n,ref['total_triangles'],q['total_triangles'],diag,flush=True)
 (a.out/'physical-geometry-register.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
