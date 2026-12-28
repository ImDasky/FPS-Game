"""Independent geometry and LOD checks of actual source OBJ. Matched directional slices ground the cast-short stroke, broken core and lip. Deliberately smooth reconstructed control shares charts and macro profile but not the measured surface. No screenshot or physics fabrication."""
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
import json
from collections import Counter
P=Path(__file__).resolve().parents[1]
def obj(f):
 v=[];a=[];uv=[];n=[];fuv=[]
 for ln in f.read_text().splitlines():
  if ln.startswith('v '):v.append([float(x)for x in ln.split()[1:]])
  elif ln.startswith('vt '):uv.append([float(x)for x in ln.split()[1:]])
  elif ln.startswith('vn '):n.append([float(x)for x in ln.split()[1:]])
  elif ln.startswith('f '):
   b=[list(map(int,x.split('/')))for x in ln.split()[1:]];a.append([x[0]-1 for x in b]);fuv.append([x[1]-1 for x in b])
 return tuple(np.array(x)for x in [v,a,uv,n,fuv])
A=obj(P/'production/meshes/SM_URB_Fallow_Curb_Near.obj');B=obj(P/'production/meshes/SM_URB_Fallow_Curb_Far.obj');C=obj(P/'proof/SM_URB_Fallow_Curb_SmoothControl.obj')
reports={};checks={}
for typ,source in [('Near',A),('Far',B),('SmoothControl',C)]:
 v,f,uv,n,fu=source;edge=Counter((i,j)for a,b,c in f for i,j in [(a,b),(b,c),(c,a)])
 assert all(k==1 and edge.get((j,i),0)==1 for(i,j),k in edge.items())
 checks[typ+' consistently oriented closed manifold edges']=True
 q=v[f];vol=np.einsum('ij,ij->i',np.cross(q[:,0],q[:,1]),q[:,2]).sum()/6;surf=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1);checks[typ+' nondegenerate outward volume']=bool(vol>0 and surf.min()>1e-13)
 checks[typ+' valid normalized normals per vertex']=bool(np.all(np.isfinite(n)) and abs(np.linalg.norm(n,axis=1)-1).max()<1e-5)
 tex=uv[fu];uv_area=np.abs((tex[:,1,0]-tex[:,0,0])*(tex[:,2,1]-tex[:,0,1])-(tex[:,2,0]-tex[:,0,0])*(tex[:,1,1]-tex[:,0,1]))*.5;reports[typ]={'vol_m3':float(vol),'min_triangle_area_m2':float(surf.min()/2),'min_uv_area':float(uv_area.min()),'count_zero_uv_area':int((uv_area<1e-14).sum()),'faces':len(f),'vertices':len(v),'bounds_m':[v.min(0).tolist(),v.max(0).tolist()]}
 if typ!='SmoothControl':checks[typ+' useful UV ranges and atlas triangle areas']=bool(np.all((uv>=0)&(uv<=1)) and (uv_area<1e-14).sum()<3)
N,F,_,_,_=A;n0,f0,_,_,_=C
# Identical insertion order from one macro chart builder; physical model and no-detail control corresponding vertices must move nontrivially.
assert len(N)==len(n0) and np.array_equal(F,f0) # if triangulation changes orientation locally, fails here rather than declaring a pixel comparison
d=np.linalg.norm(N-n0,axis=1)*1000
# compare mapped charts on actual vertex paths: twelve distinct preauthored clast/socket positions on back, ten underside, etc. Detect difference in actual geometry, not albedo.
_,_,uv,_,fu=A;chart_vertex={j:set()for j in range(7)}
from build import charts,stones
for fi,fiuv in zip(F,fu):
 uv_center=uv[fiuv].mean(0)
 for k,(_, (a,b,c,e))in enumerate(charts):
  if a-1e-7<=uv_center[0]<=c+1e-7 and b-1e-7<=uv_center[1]<=e+1e-7:chart_vertex[k].update(fi);break
per={}
for k,inds in chart_vertex.items():
 ds=d[list(inds)];per[charts[k][0]]={'vertices':len(inds),'relief_delta_mm_quantile':np.quantile(ds,[.5,.90,.99,1]).tolist(),'vertices_gt1mm':int((ds>1).sum()),'registered_explicit_stones':len(stones.get(k,[]))}
checks['measurable cast and broken geometry separated']=per['back']['vertices_gt1mm']>100 and per['top']['relief_delta_mm_quantile'][-1]<.35 and per['front']['relief_delta_mm_quantile'][-1]<.35 and per['bed']['vertices_gt1mm']>100
checks['physical vs identical topology flat-control not cosmetic']=float(d.max())>3 and sum(d>1)>750
checks['LOD volume and extent preserved']=abs(reports['Far']['vol_m3']/reports['Near']['vol_m3']-1)<.02 and (np.abs(np.array(reports['Far']['bounds_m'])-np.array(reports['Near']['bounds_m'])).max()<.0013)
checks['far genuinely removes triangles']=reports['Far']['faces']/reports['Near']['faces']<.25
checks['exact near and bounded far seat']=reports['Near']['bounds_m'][0][1]<.00001 and abs(reports['Far']['bounds_m'][0][1])<.00075
p={'scope':'Actual OBJ topology, signed volumes, physical relief vs deliberately smoothed geometry, calibrated chart ranges and distance-tier constraints. No claim of engine raster, target FPS, or approval.','checks':checks,'physical_surface_delta_by_chart':per,'tiers':reports}
(P/'proof/independent-native-geometry.json').write_text(json.dumps(p,indent=2,default=lambda a:a.item())+'\n');print(p,flush=True);assert all(checks.values()),[k for k,v in checks.items()if not v]
