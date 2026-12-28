"""Compare the old and new Godot-imported primary geometry/material channels. Independently inspect secondary UV bounds and strict-interior coverage at native atlas texel centres. This audits a reusable static-prop import option; no lightmap bake or GPU/performance claim."""
from pathlib import Path
import sys,json,time
import numpy as np
from scipy.spatial import cKDTree
r=Path(sys.argv[1]).resolve()
def load(p,f):
 n=f['vertices'];i=f['indices'];nu=f['uv2'];b=(p/(f['stem']+'.bin')).read_bytes();pos=0
 def seg(w,h,dt):
  nonlocal pos
  le=w*h*4;v=np.frombuffer(b[pos:pos+le],dtype=dt).reshape(w,h);pos+=le;return v
 v=seg(n,3,'<f4');N=seg(n,3,'<f4');u=seg(n,2,'<f4');l=seg(nu,2,'<f4');idx=seg(i,1,'<i4').reshape(-1,3);assert pos==len(b)
 return v,N,u,l,idx
def faces(v,n,uv,ii):
 pp=v[ii].astype(float);ns=n[ii].astype(float);us=uv[ii].astype(float)
 ids=np.lexsort((pp[:,:,2],pp[:,:,1],pp[:,:,0]),axis=1);idx=np.arange(len(ids))[:,None]
 return pp[idx,ids],ns[idx,ids],us[idx,ids]
def raster(uv,idx,hint,atlas_factor=3):
 w,h=hint;w*=atlas_factor;h*=atlas_factor;cover=np.zeros((h,w),dtype=np.uint16);tiny=0;area=0;outside=int((np.min(uv,axis=1)<-1e-6).sum()+(np.max(uv,axis=1)>1+1e-6).sum());pixf=uv*(w,h);ff=pixf[idx];mins=np.maximum(np.ceil(ff.min(axis=1)-.5).astype(int),0);maxs=np.minimum(np.floor(ff.max(axis=1)-.5).astype(int),(w-1,h-1));ed1=ff[:,1]-ff[:,0];ed2=ff[:,2]-ff[:,0];det=ed1[:,0]*ed2[:,1]-ed1[:,1]*ed2[:,0];zeros=int(np.sum(np.abs(det)<1e-8))
 for j,(mi,ma) in enumerate(zip(mins,maxs)):
  if ma[0]<mi[0] or ma[1]<mi[1] or abs(det[j])<1e-8:tiny+=1;continue
  xx=np.arange(mi[0],ma[0]+1)[None,:]+.5-ff[j,0,0];yy=np.arange(mi[1],ma[1]+1)[:,None]+.5-ff[j,0,1]
  b1=(xx*ed2[j,1]-yy*ed2[j,0])/det[j];b2=(ed1[j,0]*yy-ed1[j,1]*xx)/det[j];a=(b1>1.e-6)&(b2>1.e-6)&(b1+b2<1.-1.e-6)
  if not a.any():tiny+=1
  cover[mi[1]:ma[1]+1,mi[0]:ma[0]+1]+=a
 return {'native_hint':hint,'subtexel_sampling_factor':atlas_factor,'out_of_bounds_vertices':outside,'zero_area_triangles':zeros,'triangles_subpixel_on_sample_grid':tiny,'chart_normalized_area':round(np.abs(det).sum()*.5/(w*h),6),'atlas_probe_cells':w*h,'chart_covered_probe_cells':int((cover>0).sum()),'overlapping_interior_probe_cells':int((cover>1).sum()),'max_chart_layers_at_probe':int(cover.max())}
A=json.load(open(r/'control/native.json'));B=json.load(open(r/'candidate/native.json'));rows=[]
for a,b in zip(A['meshes'],B['meshes']):
 assert a['stem']==b['stem'] and a['source']==b['source'] and a['native_material']==b['native_material'] and a['surfaces']==b['surfaces']==1
 v0,n0,u0,l0,i0=load(r/'control',a);v1,n1,u1,l1,i1=load(r/'candidate',b)
 p0,N0,U0=faces(v0,n0,u0,i0);p1,N1,U1=faces(v1,n1,u1,i1)
 # Resolve triangle order independently of the importer. Use the ordered actual three corners, not only the centroid.
 # The importer may quantize previously tied coordinates a few microns. A lexicographic
 # corner sort alone then spuriously swaps two corners. Use actual centroids, up to 8
 # neighbor source faces, and test all six possible corner correspondences in 3D.
 from itertools import permutations
 perms=np.array(list(permutations(range(3))));tree=cKDTree(p0.mean(axis=1));_,kn=tree.query(p1.mean(axis=1),k=8,workers=1);idx=np.empty(len(p1),int);ixp=np.empty((len(p1),3),int)
 for l in range(0,len(p1),400):
  z=slice(l,min(l+400,len(p1)));kk=kn[z];vo=p0[kk][:,:,perms,:];delta=np.linalg.norm(vo-p1[z,None,None,:,:],axis=-1).max(axis=-1)
  ii,jj=np.unravel_index(delta.reshape(len(kk),-1).argmin(axis=1),(8,6));idx[z]=kk[np.arange(len(kk)),ii];ixp[z]=perms[jj]
 uniq=len(np.unique(idx));p_match=p0[idx[:,None],ixp];n_match=N0[idx[:,None],ixp];u_match=U0[idx[:,None],ixp];err_coord=np.max(np.abs(p_match-p1),axis=(1,2));err_uv=np.max(np.abs(u_match-U1),axis=(1,2));unitdot=np.sum(n_match*N1,axis=2)/(np.linalg.norm(n_match,axis=2)*np.linalg.norm(N1,axis=2));normalerr=np.rad2deg(np.arccos(np.clip(unitdot,-1,1))).max()
 lost=np.setdiff1d(np.arange(len(p0)),np.unique(idx));area0=np.linalg.norm(np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0]),axis=1)*.5
 physical_loss={'unmatched_source_triangle_count':len(lost),'surface_area_of_unmatched_mm2':round(float(area0[lost].sum()*1e6),5),'unmatched_triangle_area_mm2_minmax':[round(float(area0[lost].min()*1e6),6),round(float(area0[lost].max()*1e6),6)] if len(lost) else [],'unmatched_world_AABB_m':[np.min(p0[lost],axis=(0,1)).round(6).tolist(),np.max(p0[lost],axis=(0,1)).round(6).tolist()] if len(lost) else []}
 expected_area=float(np.linalg.norm(np.cross(p0[:,1]-p0[:,0],p0[:,2]-p0[:,0]),axis=1).sum()/2);actual_area=float(np.linalg.norm(np.cross(p1[:,1]-p1[:,0],p1[:,2]-p1[:,0]),axis=1).sum()/2)
 light=raster(l1,i1,b['layer_hint']) if len(l1) and min(b['layer_hint'])>0 else {}
 shape={'source_triangles':len(p0),'result_triangles':len(p1),'one_to_one_same_source_triangle_matches':int(uniq),'total_duplicated_vertex_count_for_seams':int(len(v1)-len(v0)),'max_corresponding_position_mm':round(float(err_coord.max()*1000),7),'max_primary_uv_change':round(float(err_uv.max()),9),'max_normal_angle_deg':round(float(normalerr),7),'surface_area_before_after_m2':[round(expected_area,8),round(actual_area,8)]}
 rows.append({'mesh':a['stem'],'source_secondary_channel_vertices':len(l0),'candidate_secondary_channel_vertices':len(l1),'primary_and_geometry':shape,'unmatched_geometry':physical_loss,'secondary':light})
out={'scope':'Actual Godot native source vs isolated native XAtlas import. Secondary UV strict interiors are sampled in the real per-mesh atlas at 3x each nominal dimension, with strict shared boundaries excluded. Does not guarantee below-sample separations, full game application, a graphics device, baked lux or frame time.','engine':A['engine'],'native_options':{'previous_generate_lightmap_uv2':False,'candidate_generate_lightmap_uv2':True,'candidate_texel_size_m':.035},'rows':rows}
(r/'proof/mesh-lightmap-comparison.json').write_text(json.dumps(out,indent=2)+'\n')
for a in rows:
 s=a['primary_and_geometry'];l=a['secondary'];print(a['mesh'],s['source_triangles'],s['result_triangles'],s['max_corresponding_position_mm'],s['max_primary_uv_change'],s['max_normal_angle_deg'],l.get('native_hint'),l.get('zero_area_triangles'),l.get('overlapping_interior_probe_cells'))
