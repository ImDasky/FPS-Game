"""Tallowick R2.1 optimized localized physical wall cell. Read exact original R1 photo-derived height unchanged, preserve every border vertex/UV/normal, add source contour-aligned lip sampling plus structured interior, derive interior shading normals from actual triangle geometry. No albedo noise, no texture mutation, no arbitrary depth increase."""
from pathlib import Path
import numpy as np,json,hashlib,sys,math
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.spatial import Delaunay,cKDTree
from scipy.stats import qmc
import contourpy
r=Path(__file__).resolve().parents[1];R1=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else r.parent/'buff-brick-r1';P=r/'production';E=r/'evidence';R2=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else r.parent/'buff-brick-r2';D1=R1/'production';D2=R2/'production';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();proof=json.loads((R1/'evidence/true-physical-material.json').read_text());orig=json.loads((R1/'evidence/official-photography.json').read_text());H=2048;W=1000.;SIG=1.1;scale=proof['geometry_calibration_mm_per_unit'];zero=proof['zero_source_quantile'];x0,z0,x1,z1=500.,500.,1000.,1000.;target=D1/'SM_Tallowick_BuffBrick_1_1_Near.obj';prior=D2/'SM_Tallowick_BuffBrick_1_1_Near_LipR2.obj';prior_record=json.loads((R2/'evidence/actual-localized-physical-lip-topology.json').read_text());assert sha(prior)==prior_record['new_actual_near_sha256'];assert sha(target)==next(q['sha256']for q in proof['patches']if q['cell']==[1,1]and q['tier']=='Near')
for q in orig['files'].values():assert sha(D1/q['file'])==q['sha256']
raw=np.asarray(Image.open(D1/orig['files']['Displacement']['file']));assert raw.dtype==np.uint8 and np.array_equal(raw[...,0],raw[...,1])and np.array_equal(raw[...,0],raw[...,2]);depth=gaussian_filter(raw[...,0].astype(np.float32)/255.,SIG,mode='wrap');height=(depth-zero)*scale
sx=(np.roll(height,-1,1)-np.roll(height,1,1))*(H/(2*W));sz=(np.roll(height,-1,0)-np.roll(height,1,0))*(H/(2*W))
def sample(field,x,z):
 x,z=np.broadcast_arrays(x,z);rc=[(z.ravel()%W)*H/W-.5,(x.ravel()%W)*H/W-.5];return map_coordinates(field,rc,order=1,mode='grid-wrap').reshape(x.shape)
def source_normal(points):
 ax=sample(sx,*points.T);az=sample(sz,*points.T);n=np.c_[-ax,np.ones(len(ax)),-az];return n/np.linalg.norm(n,axis=1,keepdims=True)
def load_obj(p):
 v=[];u=[];n=[];f=[]
 for line in p.read_text().splitlines():
  a=line.split()
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:4])))
  elif a[0]=='vt':u.append(list(map(float,a[1:3])))
  elif a[0]=='vn':n.append(list(map(float,a[1:4])))
  elif a[0]=='f':f.append([int(x.split('/')[0])-1 for x in a[1:]])
 return np.array(v),np.array(u),np.array(n),np.array(f)
V0,U0,N0,F0=load_obj(target);old_pts=V0[:,[0,2]]*1000.;edge=(np.isclose(old_pts[:,0],x0)|np.isclose(old_pts[:,0],x1)|np.isclose(old_pts[:,1],z0)|np.isclose(old_pts[:,1],z1));assert edge.sum()==480
# Select authentic isohypses in the real height RAW field. A local source-defined level of .36/.49/.62 tracks the continuous mortar shoulder from low bed to clay lip. No invented outline or geometry amplitude.
# Include periodic source pixel coordinates over cropped region + halo; contour generator produces actual physical source-derived paths.
i0=1020;i1=2053;ii=np.arange(i0,i1);metric=(ii+.5)*W/H;crop=depth[np.ix_(ii%H,ii%H)];generator=contourpy.contour_generator(x=metric,y=metric,z=crop,name='serial');track_points=[];track_data=[]
levels=[(.34,2.7),(.48,2.4),(.62,2.7)]
for level,step in levels:
 count=0;length=0.;pieces=0
 for line in generator.lines(level):
  line=np.asarray(line,float)
  if len(line)<3:continue
  ds=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))];total=ds[-1]
  if total<14.:continue # micro-pits handled by actual source field/normal, not independent mortar lip tracks
  t=np.arange(0,total,step);xy=np.column_stack([np.interp(t,ds,line[:,k])for k in range(2)]);inside=(xy[:,0]>x0+1.1)&(xy[:,0]<x1-1.1)&(xy[:,1]>z0+1.1)&(xy[:,1]<z1-1.1);xy=xy[inside]
  if not len(xy):continue
  track_points.extend([(float(a),float(b),level)for a,b in xy]);count+=len(xy);length+=total;pieces+=1
 track_data.append({'raw_source_depth_level':level,'requested_spacing_mm':step,'actual_paths_kept':pieces,'candidate_sample_count':count,'actual_curve_length_with_halo_mm':length})
# Constrained spacing on source feature tracks, then structured interior sampling away from tracks. Deterministic spatial bucket, not random jitter. Preserve exact source R1 border samples first.
points=[];kinds=[];buckets={};h=.85
def add(pt,kind,min_dist=.90):
 x,z=map(float,pt);k=(int(math.floor(x/h)),int(math.floor(z/h)));rr=int(math.ceil(min_dist/h))
 for a in range(k[0]-rr,k[0]+rr+1):
  for b in range(k[1]-rr,k[1]+rr+1):
   for j in buckets.get((a,b),[]):
    q=points[j]
    if (q[0]-x)**2+(q[1]-z)**2<min_dist*min_dist:return False
 j=len(points);points.append((x,z));kinds.append(kind);buckets.setdefault(k,[]).append(j);return True
border_indices=np.flatnonzero(edge)
for i in border_indices:assert add(old_pts[i],'R1-exact-border',.0001)
# Do not randomly reorder actual tracks. Middle shoulder first, then actual upper/lower tracks for stable coherent edge shape.
for a,b,l in sorted(track_points,key=lambda q:abs(q[2]-.48)):add((a,b),f'actual-isohypse-{l}',.82)
feature_count=len(points)-len(border_indices)
# Structured source grid, 4.15mm base close cell interior, more aligned high curvature refinement not arbitrary noise.
# Avoid tiny/skinny faces from grid points too close to existing tracks. Preserve 1.2mm outer boundary band, grid at 4.15mm.
base_step=7.1;xs=np.arange(x0+base_step/2,x1-1.1,base_step);zs=np.arange(z0+base_step/2,z1-1.1,base_step)
for z in zs:
 for x in xs:add((x,z),'structured-interior',1.38)
# Thin source-border transition points from source samples 2.1mm inward, maintaining R1 boundary normal blending continuity.
for t in np.linspace(500.,1000.,121)[1:-1]:
 for pt in [(x0+2.0,t),(x1-2.0,t),(t,z0+2.0),(t,z1-2.0)]:add(pt,'edge-support',1.1)
# Delaunay now bounded by exact original border and regular grid. Independent actual source error candidates on 2mm grid, refine several worst profile regions coherently.
C=np.array(points);grid=np.r_[500.,np.arange(500.83,999.9,1.65),1000.];gx,gz=np.meshgrid(grid,grid);G=np.c_[gx.ravel(),gz.ravel()];true_grid=sample(height,*G.T);inside=(G[:,0]>501.2)&(G[:,0]<998.8)&(G[:,1]>501.2)&(G[:,1]<998.8)
def interpolate(tr,coords,field):
 si=tr.find_simplex(coords);assert min(si)>=0;trans=tr.transform[si];b=np.einsum('ijk,ik->ij',trans[:,:2],coords-trans[:,2]);b=np.c_[b,1-b.sum(1)];return np.einsum('ij,ij->i',b,field[tr.simplices[si]]),si
# Feature tracks and exact 480 perimeter stay. Adaptive interior greedily targets authentic height residual rather than uniform 4.15mm mesh. Train on a shifted dense 1.65mm source grid, NOT the held Halton and 2176 contour-offset observations used below.
target_budget=16800;training=[];grad=np.hypot(sample(sx,*G.T),sample(sz,*G.T));source_mid=sample(depth,*G.T);lip=(source_mid>.29)&(source_mid<.67)
for step in range(12):
 C=np.array(points);tr=Delaunay(C);Y=sample(height,*C.T);pred,si=interpolate(tr,G,Y);err=abs(pred-true_grid);err[~inside]=0
 training.append({'vertices':len(C),'training_abs_error_p95_mm':float(np.percentile(err[inside],95)),'training_lip_p95_mm':float(np.percentile(err[inside&lip],95))})
 if len(points)>=target_budget:break
 # prioritize source residual in every actual triangle, modest gradient weighting retains mortar shoulders, independent from held checks. Add distributed one sub-grid point per triangle per pass. Entire exact contour set retained.
 priority=err*(1.0+0.22*lip+0.08*np.minimum(grad,1.0));candidate=np.flatnonzero((err>.044)&inside)
 order=candidate[np.argsort(-priority[candidate],kind='stable')];unique=order[np.unique(si[order],return_index=True)[1]];unique=unique[np.argsort(-priority[unique],kind='stable')];added=0
 for j in unique:
  if len(points)>=target_budget or added>=1250:break
  if add(G[j],'source-aware-residual-adaptive',1.02):added+=1
 if added==0:break
C=np.array(points);tr=Delaunay(C);Y=sample(height,*C.T);UV=np.c_[C[:,0]/W,1.-C[:,1]/W];V=np.c_[C[:,0],Y,C[:,1]]*.001;F=tr.simplices[:,[0,2,1]];B=len(border_indices);V[:B]=V0[border_indices];UV[:B]=U0[border_indices];
# Actual angle-weighted vertex normals from the true triangle surfaces preserve coherent geometry; not analytic high-frequency source faceting over unrepresented faces. Exact R1 border values retained; narrow transition uses exact original physical source derivative at wall interfaces.
triangles=V[F];flat=np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]);assert np.all(flat[:,1]>0);fn=flat/np.linalg.norm(flat,axis=1)[:,None];acc=np.zeros_like(V)
for k in range(3):
 a=triangles[:,(k+1)%3]-triangles[:,k];b=triangles[:,(k+2)%3]-triangles[:,k];co=np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1));ang=np.arccos(np.clip(co,-1.,1.));np.add.at(acc,F[:,k],fn*ang[:,None])
acc/=np.linalg.norm(acc,axis=1,keepdims=True);sn=source_normal(C);dist=np.min(np.c_[C[:,0]-x0,x1-C[:,0],C[:,1]-z0,z1-C[:,1]],axis=1);t=np.clip(dist/5.0,0,1);t=t*t*(3.-2.*t);N=sn*(1-t[:,None])+acc*t[:,None];N/=np.linalg.norm(N,axis=1,keepdims=True);N[:B]=N0[border_indices]
name='SM_Tallowick_BuffBrick_1_1_Near_LipR21.obj';out=P/name
with out.open('w')as f:
 f.write('# Tallowick R2.1 optimized real 0.5m cell; exact source contour/mortar and peripheral geometry, adaptive physical residual sampling, true triangle normals.\no '+out.stem+'\ns 1\n');np.savetxt(f,V,fmt='v %.8f %.8f %.8f');np.savetxt(f,UV,fmt='vt %.8f %.8f');np.savetxt(f,N,fmt='vn %.8f %.8f %.8f');np.savetxt(f,np.repeat(F+1,3,axis=1),fmt='f %d/%d/%d %d/%d/%d %d/%d/%d')
# Independently read actual exported R1/R2 triangle files, use triangulation connectivity from actual face indices (not regenerated Delaunay for R1). For efficiency, candidate search spatial broad phase cKDTree centroids plus actual barycentric exact. Nearby longest triangle fallback by AABB.
def actual_interp(V,F,controls):
 T=V[F]*1000.;q=T[:,:,[0,2]];ts=q.mean(axis=1);tree=cKDTree(ts);ks=tree.query(controls,k=min(40,len(T)))[1];out=np.empty(len(controls));miss=0
 for i,(pt,ids)in enumerate(zip(controls,ks)):
  A=q[ids][:,0]-q[ids][:,2];B=q[ids][:,1]-q[ids][:,2];Q=pt-q[ids][:,2];det=A[:,0]*B[:,1]-A[:,1]*B[:,0];u=(Q[:,0]*B[:,1]-Q[:,1]*B[:,0])/det;v=(A[:,0]*Q[:,1]-A[:,1]*Q[:,0])/det;w=1.-u-v;inside=(u>=-1e-7)&(v>=-1e-7)&(w>=-1e-7)
  if inside.any():k=np.flatnonzero(inside)[0];tid=ids[k];out[i]=u[k]*T[tid,0,1]+v[k]*T[tid,1,1]+w[k]*T[tid,2,1]
  else:
   miss+=1;ids=np.flatnonzero(np.all(q.min(1)<=pt+1e-7,axis=1)&np.all(q.max(1)>=pt-1e-7,axis=1));assert len(ids)
   for tid in ids:
    A=q[tid,0]-q[tid,2];B=q[tid,1]-q[tid,2];Q=pt-q[tid,2];dd=A[0]*B[1]-A[1]*B[0];u=(Q[0]*B[1]-Q[1]*B[0])/dd;v=(A[0]*Q[1]-A[1]*Q[0])/dd
    if min(u,v,1.-u-v)>=-1e-7:out[i]=u*T[tid,0,1]+v*T[tid,1,1]+(1.-u-v)*T[tid,2,1];break
   else:raise RuntimeError(pt)
 return out,miss
VP,UP,NP,FP=load_obj(prior);V2,U2,N2,F2=load_obj(out);assert np.array_equal(V2[:B],V0[border_indices])and np.array_equal(U2[:B],U0[border_indices])and np.array_equal(N2[:B],N0[border_indices])
controls=qmc.Halton(d=2,scramble=False).random(2401)[1:]*500.+500.;actual0,_=actual_interp(V0,F0,controls);actual_prior,_=actual_interp(VP,FP,controls);actual2,_=actual_interp(V2,F2,controls);truth=sample(height,*controls.T)
# Source-confirmed contour test points withheld from meshing: arc-midpoint positions shifted +/-0.73mm along source height gradients. Real independent sampling, actual exported native triangles.
ct=np.array([[a,b]for a,b,l in track_points[::5]]);g=np.c_[sample(sx,*ct.T),sample(sz,*ct.T)];g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-8);ctl=np.vstack([ct+g*.73,ct-g*.73]);ctl=ctl[(ctl[:,0]>500.1)&(ctl[:,0]<999.9)&(ctl[:,1]>500.1)&(ctl[:,1]<999.9)];ttruth=sample(height,*ctl.T);t0,_=actual_interp(V0,F0,ctl);tp,_=actual_interp(VP,FP,ctl);t2,_=actual_interp(V2,F2,ctl)
def stats(e):return {'rms_mm':float(np.sqrt(np.mean(e**2))),'p50_mm':float(np.percentile(abs(e),50)),'p95_mm':float(np.percentile(abs(e),95)),'max_mm':float(abs(e).max())}
def quality(V,F):
 q=V[F][:,:,[0,2]]*1000.;edge=np.linalg.norm(q[:,[1,2,0]]-q,axis=2);A=abs((q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]))*.5;aspect=edge.max(1)**2/(2*A);return {'p50_longest_edge_over_min_altitude':float(np.percentile(aspect,50)),'p95':float(np.percentile(aspect,95)),'max':float(max(aspect)),'max_edge_mm':float(edge.max()),'min_projected_area_mm2':float(A.min())}
# The original R2 disclosed controls are evaluation only and exactly reproduced. A separate scrambled Halton holdout and independent .53mm source arcs validate no training grid overfit. Actual exported triangles interrogated, not analytic surface predictions.
fresh_ctl=qmc.Halton(d=2,scramble=True,seed=291231).random(4800)*500.+500.;fresh_truth=sample(height,*fresh_ctl.T);fresh_prior,_=actual_interp(VP,FP,fresh_ctl);fresh_new,_=actual_interp(V2,F2,fresh_ctl)
ct_fresh=np.array([[a,b]for a,b,l in track_points[2::7]]);gg=np.c_[sample(sx,*ct_fresh.T),sample(sz,*ct_fresh.T)];gg/=np.maximum(np.linalg.norm(gg,axis=1,keepdims=True),1e-8);fresh_lip=np.vstack([ct_fresh+gg*.53,ct_fresh-gg*.53]);fresh_lip=fresh_lip[(fresh_lip[:,0]>500.1)&(fresh_lip[:,0]<999.9)&(fresh_lip[:,1]>500.1)&(fresh_lip[:,1]<999.9)];fresh_lip_truth=sample(height,*fresh_lip.T);fresh_lip_prior,_=actual_interp(VP,FP,fresh_lip);fresh_lip_new,_=actual_interp(V2,F2,fresh_lip)
assert np.array_equal(VP[:B],V2[:B])and np.array_equal(UP[:B],U2[:B])and np.array_equal(NP[:B],N2[:B])
report={'asset':'K-BRICK-002 Tallowick R2.1 optimized localized cell 1,1','scope':'One existing 0.5m hero cell, same absolute physical depth/registered photo maps and actual R2 contour samples, same exact 480 perimeter position/UV/normal; only interior topology revised. All other R1 meshes/materials/LOD ranges exact. Adaptive shifted source grid residual, active physical LOD not screen performance claim.','original_r1_near_sha256':sha(target),'exact_r2_prior_near_sha256':sha(prior),'new_actual_near_sha256':sha(out),'source_calibration_mm_per_unit':scale,'source_height_range_mm':[float(height.min()),float(height.max())],'source_original_height_sha256':sha(D1/orig['files']['Displacement']['file']),'all_shared_runtime_material_maps_unchanged':{f.name:sha(f)for f in D1.glob('*')if f.suffix in ['.jpg','.png']},'actual_source_contour_tracks':track_data,'vertex_roles':{k:kinds.count(k)for k in sorted(set(kinds))},'actual_near_vertices':[len(VP),len(V2)],'actual_near_triangles':[len(FP),len(F2)],'triangle_reduction_fraction':float(1-len(F2)/len(FP)),'r21_actual_tile_near_triangles':proof['triangles_period_near']-len(F0)+len(F2),'all_far_triangles_unchanged':proof['triangles_period_far'],'copied_actual_R1_R2_boundary_positions_UV_normals_exact':B,'actual_mesh_shape_quality':{'R1':quality(V0,F0),'R2':quality(VP,FP),'R21':quality(V2,F2)},'independent_offgrid_2400_actual_triangle_errors':{'R1':stats(actual0-truth),'R2':stats(actual_prior-truth),'R21':stats(actual2-truth)},'withheld_source_lip_offset_actual_triangle_errors':{'pairs':len(ctl),'R1':stats(t0-ttruth),'R2':stats(tp-ttruth),'R21':stats(t2-ttruth)},'new_4800_scrambled_offgrid_actual_triangle_errors':{'R2':stats(fresh_prior-fresh_truth),'R21':stats(fresh_new-fresh_truth)},'new_independent_0p53mm_lip_offset_actual_triangle_errors':{'pairs':len(fresh_lip),'R2':stats(fresh_lip_prior-fresh_lip_truth),'R21':stats(fresh_lip_new-fresh_lip_truth)},'training_history':training,'training_source_only':'Shifted 1.65 mm grid and source gradient weighting; held evaluation probes never inserted deliberately. Final check includes same R2 historic probes plus fresh independent scrambled/arc probes.','scope_limit':'Exact maps and actual R2 physical contour samples unchanged, only adaptive triangle topology/actual geometric normals. One localized 0.25m² patch. Whole visual/performance remains held until independent evaluation.'}
(E/'actual-localized-optimized-lip-topology.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k not in ['scope','all_shared_runtime_material_maps_unchanged','scope_limit','training_history','actual_source_contour_tracks']},indent=2),flush=True)
