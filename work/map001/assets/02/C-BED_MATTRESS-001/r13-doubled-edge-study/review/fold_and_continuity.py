"""Check solved cloth surface/rolled edge against actual OBJ topology, not the UV or geom generator. Independently read both sides, true top surface and gross texture distortion. Coordinates in mm."""
from pathlib import Path
import json,sys,math
from collections import defaultdict
import numpy as np
R=Path(sys.argv[1]);control=Path(sys.argv[2]);o=R/'proof'
def read(path):
 v=[];f={};uv=[];name=None
 for ln in path.open():
  if ln.startswith('v '):v.append([float(q)*1000. for q in ln.split()[1:]])
  elif ln.startswith('vt '):uv.append([float(q)for q in ln.split()[1:]])
  elif ln.startswith('# component '):name=ln[12:].strip();f[name]=[[],[]]
  elif ln.startswith('f '):
   q=[s.split('/')for s in ln.split()[1:]];f[name][0].append([int(p[0])-1 for p in q]);f[name][1].append([int(p[1])-1 for p in q])
 return np.array(v),np.array(uv),{k:(np.array(a),np.array(b))for k,(a,b) in f.items()}
class Shell:
 def __init__(self,tri):
  self.a=tri[:,0];self.e=tri[:,1]-self.a;self.f=tri[:,2]-self.a;self.mn=tri.min(1);self.mx=tri.max(1)
 def at(self,x,z):
  w=(self.mn[:,0]<x)&(self.mx[:,0]>x)&(self.mn[:,2]<=z)&(self.mx[:,2]>=z);a,e,f=self.a[w],self.e[w],self.f[w];det=e[:,0]*f[:,2]-e[:,2]*f[:,0];ok=abs(det)>1.e-7;div=np.where(ok,det,1);dx=x-a[:,0];dz=z-a[:,2];i=(dx*f[:,2]-dz*f[:,0])/div;j=(e[:,0]*dz-e[:,2]*dx)/div;use=ok&(i>=-1.e-8)&(j>=-1.e-8)&(i+j<=1.0000001);vals=np.sort((a[:,1]+e[:,1]*i+f[:,1]*j)[use]);return vals[np.r_[True,np.diff(vals)>.002]]if len(vals)else np.zeros(0)
def examine_uv(r,level):
 path=r/'production/Map001/Props/C-BED_MATTRESS-001/meshes'/f'SM_Mere_blanket_{level}.obj';v,uv,g=read(path);ix,ut=g['halfturned_woven_cover_with_foot_drop'];assert min(ix.flatten())==0
 # The source records its paired top/bottom surface vertices in interleaved order; this is checked again against altitude and outer-face normals.
 ixm=np.all(ix%2==0,axis=1);t=v[ix[ixm]];q=uv[ut[ixm]];bedform=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);area=np.linalg.norm(bedform,axis=-1)/2;assert np.sum(bedform[:,1]>0)>.96*len(t)
 uvb=q[:,1]-q[:,0];uvc=q[:,2]-q[:,0];ua=abs(uvb[:,0]*uvc[:,1]-uvb[:,1]*uvc[:,0])*.5*180**2;ratio=ua/area
 edges=defaultdict(list);ixu=ix[ixm];u=q
 for fi,tri in enumerate(ixu):
  for j in [0,1,2]:
   k=(j+1)%3;a,b=tri[j],tri[k];e=tuple(sorted((int(a),int(b))));edges[e].append(u[fi,[j,k]if a<b else [k,j]])
 discontinuous=0;two=0;highest=0.
 for es in edges.values():
  if len(es)!=2:continue
  diff=np.abs(es[0]-es[1]);mod=np.minimum(diff%1,1.-diff%1);mx=mod.max();highest=max(highest,mx);two+=1
  if mx>.075:discontinuous+=1
 order=np.argsort(ratio);ac=area[order].cumsum()/area.sum();per=[float(ratio[order][np.searchsorted(ac,f)])for f in [.01,.05,.5,.95,.99]]
 return v,g,{'actual_upper_faces':int(ixm.sum()),'internal_edges_with_two_triangles':two,'edges_with_physical_weave_jump_over_0p075_tile':discontinuous,'largest_periodic_discontinuity':float(highest),'area_weighted_quantiles_uv_metric':[round(z,4)for z in per]}
j={'scope':'Read exported garment triangles, coordinates and ordinary OBJ UVs without importing producer code. Upper surface UV continuity excludes intentional true-cut side material entries. Periodic coordinates compared modulo one tile. Edge section shows real doubled cloth, not a painted stripe.','tiers':{}}
for tier in ['Near','Far']:
 _,_,old=examine_uv(control,tier);v,g,new=examine_uv(R,tier);main=Shell(v[g['halfturned_woven_cover_with_foot_drop'][0]]);bound=Shell(v[g['double_turned_bound_leading_edge'][0]]);s=[];anchor=[];inner=[];th=[];raised=[];oldmissing='double_turned_bound_leading_edge'not in read(control/'production/Map001/Props/C-BED_MATTRESS-001/meshes'/f'SM_Mere_blanket_{tier}.obj')[2]
 for x in np.linspace(-350.12,350.21,19):
  slices=[z for z in np.arange(145.23,300.,.80)if len(bound.at(x,z))==2];assert len(slices)>10,(tier,x,len(slices))
  lo,hi=slices[0],slices[-1];s.append(hi-lo)
  for frac in [.015,.15,.48,.73,.96]:
   z=lo+(hi-lo)*frac;b=bound.at(x,z);m=main.at(x,z);assert len(b)==2 and len(m)==2,(tier,x,z,b,m);gapp=b[0]-m[-1];th.append(b[-1]-b[0]);raised.append(b[-1]-m[-1])
   if frac<.02:anchor.append(gapp)
   if frac>.95:inner.append(gapp)
 def span(a):return np.round([min(a),max(a)],5).tolist()
 data={'control':old,'new':new,'measured_meridians':len(s),'section_pairs':len(th),'real_band_width_mm':span(s),'hem_thickness_mm':span(th),'fixed_outer_edge_minus_body_mm':span(anchor),'inner_return_minus_body_mm':span(inner),'visible_lip_above_base_mm':span(raised),'control_has_no_doubled_hem':oldmissing}
 checks={'weave_jump_fixed':new['edges_with_physical_weave_jump_over_0p075_tile']==0 and old['edges_with_physical_weave_jump_over_0p075_tile']>10,'real_return_not_flat_mask':oldmissing and len(th)==95 and min(th)>.90 and max(th)<1.9,'locally_lifted_lip':max(inner)>1.4 and min(inner)>-.6,'outer_edge_held':min(anchor)>-.8 and max(anchor)<.8,'solid_lip_remains_over_main_surface':min(raised)>.40,'not_uniform_stencil_width':max(s)-min(s)>5.,'body_texel_scale_stays_close_in_most_of_area':new['area_weighted_quantiles_uv_metric'][1]>.82 and new['area_weighted_quantiles_uv_metric'][3]<1.16}
 data['checks']={k:bool(v)for k,v in checks.items()};data['passed']=all(checks.values());j['tiers'][tier]=data
j['passed']=all(a['passed']for a in j['tiers'].values());(o/'pressed-edge-and-weave-continuity.json').write_text(json.dumps(j,indent=2)+'\n')
for k,t in j['tiers'].items():print(k,t)
