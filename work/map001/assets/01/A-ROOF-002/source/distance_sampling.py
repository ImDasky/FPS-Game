"""Roof-specific stored roughness sampling, NOT a rendered game-device/TAA/shimmer measurement. Compare 0.25px sample movement on actual far roof faces, from native decoded mip levels."""
from pathlib import Path
import numpy as np,json,sys,hashlib
from PIL import Image
p=Path(sys.argv[1]).resolve();mip=p/'receipt/mipstudy';data=p/'receipt/r3';outdir=p/'receipt'
pyramid=[]
for k in range(12):
 f=mip/f'rough-{k}.raw';n=2048>>k;a=np.fromfile(f,dtype=np.uint8).reshape((n,n));pyramid.append(a)
original=np.asarray(Image.open(p/'fixture/cold-r3/textures/TEX_URB_Concrete_Cast_001_Roughness.png').convert('L'));assert np.array_equal(pyramid[0],original)
def tex(level,pt):
 arr=pyramid[level];n=arr.shape[0];xy=np.asarray(pt)*n-.5;i=np.floor(xy).astype(int);f=xy-i
 return (1-f[...,0])*(1-f[...,1])*arr[i[...,1]%n,i[...,0]%n]+f[...,0]*(1-f[...,1])*arr[i[...,1]%n,(i[...,0]+1)%n]+(1-f[...,0])*f[...,1]*arr[(i[...,1]+1)%n,i[...,0]%n]+f[...,0]*f[...,1]*arr[(i[...,1]+1)%n,(i[...,0]+1)%n]
def tri_foot(lod,pt):
 result=np.zeros(pt.shape[:-1]);lo=np.floor(lod).astype(int);fr=lod-lo
 for k in range(len(pyramid)):
  ii=(lo==k)
  if np.any(ii):
   result[ii]=tex(k,pt[ii])*(1-fr[ii])+tex(min(k+1,len(pyramid)-1),pt[ii])*fr[ii]
 return result
def canon(v):return v/np.linalg.norm(v)
def capture(mesh,cam,target):
 d=json.load(open(data/(mesh+'-Far.readback.json')));vv=np.array(d['p']);uu=np.array(d['uv']);ids=np.array(d['idx']).reshape(-1,3);tri=vv[ids];tuv=uu[ids];cam=np.array(cam);fwd=canon(np.array(target)-cam);right=canon(np.cross(fwd,[0,1,0]));up=np.cross(right,fwd);dv=vv-cam;cdepth=dv@fwd;sxy=np.stack([dv@right,-dv@up],axis=1)*960/cdepth[:,None];xy=sxy[ids];depth=cdepth[ids];normal=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0]);front=(normal*(cam-tri.mean(1))).sum(1)>0;mins=np.floor(sxy.min(0)).astype(int)-1;maxs=np.ceil(sxy.max(0)).astype(int)+2
 xs,ys=np.meshgrid(np.arange(mins[0],maxs[0])+.5,np.arange(mins[1],maxs[1])+.5);ps=np.stack([xs.ravel(),ys.ravel()],1);npix=len(ps)
 zbuf=np.ones(npix)*1e3;which=np.zeros(npix,dtype=int)-1;invs=np.zeros((len(ids),2,2))
 for i in np.flatnonzero(front):
  a,b,c=xy[i];M=np.stack([b-a,c-a],axis=1)
  if abs(np.linalg.det(M))<1e-9:continue
  invs[i]=np.linalg.inv(M);inds=np.where((ps[:,0]>=min(a[0],b[0],c[0]))&(ps[:,0]<=max(a[0],b[0],c[0]))&(ps[:,1]>=min(a[1],b[1],c[1]))&(ps[:,1]<=max(a[1],b[1],c[1])))[0]
  if not len(inds):continue
  st=(ps[inds]-a)@invs[i].T;bb=np.stack([1-st[:,0]-st[:,1],st[:,0],st[:,1]],axis=-1);zz=1/((bb/depth[i]).sum(1));ok=(bb.min(1)>=-1e-8)&(zz<zbuf[inds]);zbuf[inds[ok]]=zz[ok];which[inds[ok]]=i
 picked=which>=0;ix=which[picked];pixels=ps[picked]
 def bary(pix,ii):
  ee=np.einsum('nij,nj->ni',invs[ii],pix-xy[ii,0]);return np.stack([1-ee[:,0]-ee[:,1],ee[:,0],ee[:,1]],axis=1)
 def uv(pix,ii):
  bb=bary(pix,ii)/depth[ii];return np.einsum('ni,nij->nj',bb/bb.sum(1)[:,None],tuv[ii])
 stable=np.ones(len(pixels),dtype=bool)
 # Controls stay on the same original visible triangle at every tested footprint corner, avoiding silhouettes and UV seams.
 for dx in [-.51,.76]:
  for dy in [-.51,.51]:stable&=bary(pixels+[dx,dy],ix).min(1)>1e-7
 pixels=pixels[stable];ix=ix[stable]
 if len(ix)>2048:
  sel=np.linspace(0,len(ix)-1,2048).astype(int);pixels=pixels[sel];ix=ix[sel]
 if not len(ix):return None
 cols=[];md=[];results=[]
 for j in [0.,.25]:
  PP=pixels+[j,0];ctr=uv(PP,ix);du=uv(PP+[.5,0],ix)-uv(PP+[-.5,0],ix);dv=uv(PP+[0,.5],ix)-uv(PP+[0,-.5],ix)
  J=np.stack([du,dv],axis=2)*2048;U,S,_=np.linalg.svd(J);major,minor=S[:,0],S[:,1];nt=np.clip(np.ceil(major/np.maximum(minor,1)),1,8).astype(int);lod=np.clip(np.log2(np.maximum(1,np.maximum(major/nt,minor))),0,11);axis=U[:,:,0]*major[:,None]/2048
  filtering=np.zeros(len(ix))
  for k in range(8):
   sel=nt>k
   if np.any(sel):filtering[sel]+=tri_foot(lod[sel],ctr[sel]+((k+.5)/nt[sel]-.5)[:,None]*axis[sel])/nt[sel]
  base=tex(0,ctr);ref=[]
  for N in [16,32]:
   vals=np.zeros(len(ix))
   for dx in (np.arange(N)+.5)/N-.5:
    for dy in (np.arange(N)+.5)/N-.5:vals+=tex(0,uv(PP+[dx,dy],ix))
   ref.append(vals/N**2)
  cols.append([base,filtering,ref[1]]);md.append(lod);results.append({'reference_16to32_mean_absolute_code':float(np.mean(abs(ref[0]-ref[1]))),'footprint_minor_major_texels_median':[float(np.median(minor)),float(np.median(major))],'isotropic_mip_level_of_anisotropic_taps_median':float(np.median(lod)),'level0_RMSE_vs_32x32':float(np.sqrt(np.mean((base-ref[1])**2))),'mip_chain_RMSE_vs_32x32':float(np.sqrt(np.mean((filtering-ref[1])**2)))})
 def jump(i):return float(np.mean(abs(cols[1][i]-cols[0][i])))
 def residual(i):return float(np.sqrt(np.mean(((cols[1][i]-cols[0][i])-(cols[1][2]-cols[0][2]))**2)))
 return {'native_far_mesh':mesh,'camera_world_m':list(cam),'distance_to_target_m':float(np.linalg.norm(cam-target)),'visible_cast_pixel_centres':int(picked.sum()),'stable_interior_samples':len(ix),'physical_u_v_sampled_source':True,'at_offsets_px_0_then_0_25':results,'mean_abs_quarter_pixel_change':{'base_only':jump(0),'mip_anisotropic':jump(1),'reference_32x32':jump(2)},'quarter_pixel_change_RMSE_versus_32x32_reference':{'base_only':residual(0),'mip_anisotropic':residual(1)}}
cams=[('WestRun',[1.46,.67,10.4],[.97,.056,0]),('ReturnedCasting',[2.5,1.41,10.8],[.79,.056,-.15]),('ReturnedCasting',[5.49,1.23,17.5],[.79,.056,-.15])]
rows=[capture(a,b,np.array(c)) for a,b,c in cams]
report={'asset':'A-ROOF-002','algorithm':'Only actual native far positions/UVs; project at 1920w /90deg HFOV, visibility and perspective corrected barycentric derivatives. Compare original bilinear level-0 vs up to eight anisotropic taps with trilinear interpolation of the actual Godot-generated independent fixture’s 12 native roughness levels. Reference is 32x32 bilinear level-0 footprint quadrature, with 16×16 convergence test. Measurement in stored 0–255 roughness codes, not shaded RGB. A subpixel image-plane sampling perturbation (not gameplay or real frame animation).','original_PNG_vs_native_level0_byte_identical':True,'samples':rows,'gates':'Reduced source-channel undersampling only; shader, filtering hardware, TAA, actual motion, target GPU memory/frame time, full game and final visual quality are untested.'}
(outdir/'roof-specific-roughness-sampling.json').write_text(json.dumps(report,indent=2)+'\n')
for r in rows:print(r['native_far_mesh'],r['stable_interior_samples'],r['at_offsets_px_0_then_0_25'][0],r['quarter_pixel_change_RMSE_versus_32x32_reference'])
