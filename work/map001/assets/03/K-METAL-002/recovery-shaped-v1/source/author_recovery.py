"""Repair revision of the missing shaped scan witness. Never overwrites an old file.
Old raw material inputs and source photo are exact; no claim of original residual PNG or .npy identity."""
import sys,json,hashlib,math
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import find_peaks
r=Path(__file__).resolve().parents[1];tex=Path(sys.argv[1]).resolve();out=r/'production';e=r/'evidence'
for d in [out,e,out/'textures']:d.mkdir(exist_ok=True)
sha=lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
old=json.loads((r/'source/reference/registered-coupon.json').read_text());rawpins={v['role']:v['runtime_sha256'] for v in old['roles']}
pre='TEX_URB_Corrugated_Iron_001_'
for role,h in rawpins.items():assert sha(tex/(pre+role+'.png'))==h,role
data=r/'provider/corrugated_iron_disp_2k.png';assert sha(data)=='a154c7401bd0062dfc611c0dce7c6e44d1616b578883f92d08387c07dbe3ea3d'
N=np.asarray(Image.open(tex/(pre+'NormalGL.png')),dtype='f')/127.5-1;assert N.shape==(2048,2048,3) and N[:,:,2].min()>.5
sl=N[:,:,:2]/N[:,:,2:3]
col=np.median(sl,axis=0,keepdims=True);rs=sl-col;vec=np.concatenate([rs,np.ones((*rs.shape[:2],1),'f')],axis=2);vec/=np.linalg.norm(vec,axis=2,keepdims=True)
v8=np.uint8(np.rint(np.clip((vec+1)*127.5,0,255)));res=out/'textures'/(pre+'NormalResidualGL.png');Image.fromarray(v8).save(res,compress_level=8)
def cmp(n):sx=n[:,:,:2]/n[:,:,2:3];m=np.median(sx,axis=0);return {'p95_abs_column_xy':np.percentile(np.abs(m),95,axis=0).tolist(),'rms_all':float(np.sqrt(np.mean(sx*sx))),'p99_angular_deg':float(np.percentile(np.rad2deg(np.arctan(np.linalg.norm(sx,axis=2))),99))}
raw,ne=cmp(N),cmp(v8.astype('f')/127.5-1)
assert raw['p95_abs_column_xy'][0]>.5 and ne['p95_abs_column_xy'][0]<.012 and ne['rms_all']>0
H=np.array(Image.open(data));assert H.dtype==np.uint16 and H.shape==(2048,2048)
# Original sample was inclusive 460..1146 and 950..1550, image origin top-left; native +Y is up, +Z faces camera.
x0,y0,x1,y1=old['source_crop_px'];C=(H[y0:y1+1,x0:x1+1].astype('f')/65535.)[::-1].copy();assert C.shape==(601,687)
pitch=old['metric_pitch_mm']/1000;gain=old['authored_height_mm_per_normalized_unit']/1000;med=float(np.median(C));zz0=gain*(C-med)
# Measure crest prominence on the actual uncut scan row band, then restrict to the original crop.
# Measuring on the cropped array alone suppresses the first crest because its left valley is outside the coupon.
fullcol=np.median(H[y0:y1+1,:].astype('f')/65535.,axis=0)*gain
whole_peaks=find_peaks(gaussian_filter1d(fullcol,2.6),distance=100,prominence=.010)[0]
crests=whole_peaks[(whole_peaks>=x0)&(whole_peaks<=x1)]-x0
stat={'full_original_raw_normal_sha256':rawpins['NormalGL'],'restored_cc0_height_sha256':sha(data),'old_recipe_not_original_binary':old['residual_normal'],'original_residual_hash_available':False,'old_compiled_or_height_coupon_identity_claimed':False,'provider':'Poly Haven Corrugated Iron, original CC0 scanned material, not a structural product or a real installation.','source_rectangle_inclusive_px':[x0,y0,x1,y1],'source_width_height_m':[(x1-x0)*pitch,(y1-y0)*pitch],'z_mm_percentiles_p0_p5_p50_p95_p100':(1000*np.percentile(zz0,[0,5,50,95,100])).tolist(),'derived_crest_x_mm':(crests*pitch*1000).tolist(),'crest_pitch_mm':(np.diff(crests)*pitch*1000).tolist(),'residual_encoded':ne,'raw_wrong_for_shaped':raw,'residual_sha256':sha(res),'meshes':[]}
assert len(crests)==5 and max(abs(np.diff(crests)*pitch*1000-old['source_crest_pitch_mm']))<3
(out/'CorrugatedMatched.mtl').write_text('newmtl Registered shared scan face\nKd 0.4 0.39 0.38\nnewmtl Thinned cut return\nKd 0.27 0.28 0.29\n')
def make(tier,sx,sy):
 flat=tier=='FlatControl';xs=np.unique(np.r_[np.arange(0,687,sx),686]);ys=np.unique(np.r_[np.arange(0,601,sy),600]);X,Y=np.meshgrid(xs,ys)
 z=zz0[Y,X].astype('d') if not flat else np.zeros(X.shape);front=np.stack([X*pitch,Y*pitch,z],axis=2).reshape(-1,3);back=front.copy();back[:,2]-=.0006;v=np.vstack([front,back]);ng=len(front);ny,nx=X.shape;ids=np.arange(ng).reshape(ny,nx)
 uv=np.column_stack([(X.ravel()+x0+.5)/2048.,1-((y1-Y.ravel())+.5)/2048.]);uall=[*uv.tolist(),*uv.tolist()];a,b,c,d=(ids[:-1,:-1].ravel(),ids[:-1,1:].ravel(),ids[1:,:-1].ravel(),ids[1:,1:].ravel())
 ff=np.vstack([np.column_stack([a,b,c]),np.column_stack([b,d,c])]);assert np.all(np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]])[:,2]>0)
 fn=np.cross(v[ff[:,1]]-v[ff[:,0]],v[ff[:,2]]-v[ff[:,0]]);n=np.zeros_like(front)
 for l in range(3):np.add.at(n,ff[:,l],fn)
 n/=np.linalg.norm(n,axis=1)[:,None];nall=[*n.tolist(),*(-n).tolist()]
 side=[];sideuv=[];siden=[];edge=np.r_[ids[0,:],ids[1:,-1],ids[-1,-2::-1],ids[-2:0:-1,0]];travel=0.
 for i,j in zip(edge,np.roll(edge,-1)):
  step=np.linalg.norm(front[j,:2]-front[i,:2]);u=len(uall);normal=np.cross(v[ng+i]-v[i],v[ng+j]-v[i]);normal/=np.linalg.norm(normal);nk=len(nall);nall.append(normal.tolist())
  uall.extend([[travel/1.12,.0006/1.12],[(travel+step)/1.12,.0006/1.12],[travel/1.12,0],[(travel+step)/1.12,0]])
  side.extend([[i,ng+i,ng+j],[i,ng+j,j]]);sideuv.extend([[u,u+2,u+3],[u,u+3,u+1]]);siden.extend([[nk]*3,[nk]*3]);travel+=step
 allp=np.vstack([ff,ff[:,::-1]+ng,side]);ed=np.vstack([allp[:,[0,1]],allp[:,[1,2]],allp[:,[2,0]]]);ue,ii,ct=np.unique(np.sort(ed,axis=1),return_inverse=True,return_counts=True,axis=0);assert np.all(ct==2) and np.all(np.bincount(ii,weights=np.where(ed[:,0]>ed[:,1],1,-1))==0)
 a0=np.cross(v[allp[:,1]]-v[allp[:,0]],v[allp[:,2]]-v[allp[:,0]]);assert np.min(np.linalg.norm(a0,axis=1))>1e-11
 rf=out/('SM_URB_CorrugatedPanel_Repaired_'+tier+'.obj')
 with rf.open('w') as fo:
  fo.write('# K-METAL-002 derived physical five-rib witness / not archived original or a new material slot\nmtllib CorrugatedMatched.mtl\no FiveRegisteredRibs\n')
  for vv in v:fo.write('v %.9f %.9f %.9f\n'%tuple(vv))
  for uu in uall:fo.write('vt %.9f %.9f\n'%tuple(uu))
  for nn in nall:fo.write('vn %.8f %.8f %.8f\n'%tuple(nn))
  fo.write('usemtl Registered shared scan face\n')
  for tri in np.vstack([ff,ff[:,::-1]+ng]):fo.write('f '+' '.join('%d/%d/%d'%(k+1,k+1,k+1) for k in tri)+'\n')
  fo.write('usemtl Thinned cut return\n')
  for tri,uu,nn in zip(side,sideuv,siden):fo.write('f '+' '.join('%d/%d/%d'%(p+1,q+1,s+1) for p,q,s in zip(tri,uu,nn))+'\n')
 checks=[]
 for iy in np.unique(np.linspace(0,ny-1,7,dtype=int)):
  for ix in np.unique(np.linspace(0,nx-1,11,dtype=int)):k=ids[iy,ix];checks.append({'front_native_m':front[k].tolist(),'front_obj_uv':uv[k].tolist(),'back_native_m':back[k].tolist()})
 stat['meshes'].append({'name':rf.name,'tier':tier,'triangles':len(allp),'front_triangles':len(ff),'source_samples':ng,'closed_edge_pairs':len(ue),'oriented_manifold':True,'millimetre_thickness_front_minus_back':.6,'front_z_range_m':[z.min(),z.max()],'uv_min_max':[uv.min(0).tolist(),uv.max(0).tolist()],'pins':checks,'bytes':rf.stat().st_size,'sha256':sha(rf)})
for ts in [('Near',3,10),('Far',9,24),('FlatControl',686,600)]:make(*ts)
(e/'authored-shape-and-normal.json').write_text(json.dumps(stat,indent=2)+'\n');print(stat['crest_pitch_mm'],raw,ne,[(m['tier'],m['triangles'],m['bytes']) for m in stat['meshes']],flush=True)
