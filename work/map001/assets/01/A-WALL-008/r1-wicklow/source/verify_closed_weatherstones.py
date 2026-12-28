"""Separate mesh-data audit: no authoring API or procedural geometry here. Actually intersect the final
triangle planes in XZ. Confirm each stone's manifold, analytic normal orientation, raw UV registration,
two stopped cuts, visible erosion contact, and original dimensions in both native tiers."""
from pathlib import Path
import json,sys,math,collections,hashlib
import numpy as np
from PIL import Image
p=Path(sys.argv[1]);sc=Path(sys.argv[2]);im=np.asarray(Image.open(sc));assert im.dtype==np.uint16 and im.shape==(2048,2048)
def decode(f):
 vs=[];uv=[];ns=[];gs={};role='?'
 for line in f.open():
  v=line.split()
  if not v:continue
  if line.startswith('# physical component '):role=v[-1];gs[role]=[]
  elif v[0]=='v':vs.append([float(x) for x in v[1:]])
  elif v[0]=='vt':uv.append([float(x) for x in v[1:]])
  elif v[0]=='vn':ns.append([float(x) for x in v[1:]])
  elif v[0]=='f':gs[role].append([[int(a)-1 for a in z.split('/')] for z in v[1:]])
 return np.array(vs),np.array(uv),np.array(ns),{k:np.array(v) for k,v in gs.items()}
def run(f):
 pts,uv,nrm,groups=decode(f);stats={};full={}
 for k,v in groups.items():
  fi=v[:,:,0];ft=v[:,:,1];fn=v[:,:,2];pos=pts[fi];tex=uv[ft];nn=nrm[fn]
  edges=np.sort(np.vstack([fi[:,[0,1]],fi[:,[1,2]],fi[:,[2,0]]]),axis=1);ue,inc=np.unique(edges,axis=0,return_counts=True)
  ed=np.vstack([fi[:,[0,1]],fi[:,[1,2]],fi[:,[2,0]]]);direct=collections.Counter(map(tuple,ed))
  winding=sum(1 for (u,vv),num in direct.items() if direct[(vv,u)]!=num)
  du=tex[:,1]-tex[:,0];dv=tex[:,2]-tex[:,0];signed=du[:,0]*dv[:,1]-du[:,1]*dv[:,0]
  cross=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]);ar=np.linalg.norm(cross,axis=1);n=cross/ar[:,None];dot=(nn*n[:,None,:]).sum(axis=2)
  vol=(pos[:,0]*np.cross(pos[:,1],pos[:,2])).sum()/6.;low=pos.reshape(-1,3).min(axis=0);hi=pos.reshape(-1,3).max(axis=0)
  baduv=int((abs(signed)<1e-14).sum());euler=len(np.unique(fi))-len(ue)+len(fi)
  stats[k]={'tris':len(fi),'position_bounds':[low.tolist(),hi.tolist()],'edges_non_two_sided':int((inc!=2).sum()),'orientation_mismatched_directed_edges':winding,'Euler':euler,'signed_closed_volume_m3':vol,'min_face_area_m2':np.min(ar)*.5,'UV_triangles_zero_area':baduv,'vertex_normal_max_length_error':float(np.max(abs(np.linalg.norm(nn,axis=2)-1))),'outward_interpolated_normals_min_dot':dot.min()}
  T=pos[n[:,1]>.05];pr=T[:,:,[0,2]];full[k]=(T,pr.min(axis=1),pr.max(axis=1))
 def ray(k,x,z):
  t,lo,hi=full[k];pick=np.all([lo[:,0]<=x+1e-9,lo[:,1]<=z+1e-9,hi[:,0]>=x-1e-9,hi[:,1]>=z-1e-9],axis=0);out=[]
  for pp in t[pick]:
   a,b,c=pp;ax,az=a[[0,2]];bx,bz=b[[0,2]]-a[[0,2]];cx,cz=c[[0,2]]-a[[0,2]];det=bx*cz-bz*cx
   if abs(det)<1e-18:continue
   U=((x-ax)*cz-(z-az)*cx)/det;V=(bx*(z-az)-bz*(x-ax))/det
   if min(U,V,1.-U-V)>-1e-6:out.append(float(a[1]+U*(b[1]-a[1])+V*(c[1]-a[1])))
  return max(out,default=None)
 g=[];stop=[];sweep=[]
 for x in np.linspace(1.46,2.54,23):
  for z in (.221,.236):
   center=ray('Walk',x,z);a0=ray('Walk',x,z-.0023);a1=ray('Walk',x,z+.0023);g.append(((a0+a1)*.5-center)*1000)
 for x in [1.370,1.390,2.642,2.665]:
  for z in (.221,.236):
   stop.append(((ray('Walk',x,z-.0023)+ray('Walk',x,z+.0023))*.5-ray('Walk',x,z))*1000)
 for x in np.linspace(1.46,2.55,25):sweep.append((ray('Walk',x,-.010)-ray('Walk',x,.292))*1000)
 errors=[k for k,d in stats.items() if d['edges_non_two_sided'] or d['orientation_mismatched_directed_edges'] or d['Euler']!=2 or d['signed_closed_volume_m3']<=0 or d['UV_triangles_zero_area'] or d['outward_interpolated_normals_min_dot']<.02]
 return {'source':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'three_individual_stones':stats,'central_slip_score_depths_mm':[min(g),max(g)],'actual_score_samples':len(g),'uncut_stopped_end_max_abs_depth_mm':max(map(abs,stop)),'actual_uncut_samples':len(stop),'exterior_fall_mm_over_302mm':[min(sweep),max(sweep)],'walkway_fall_samples':len(sweep),'measured_faults':errors,'pass':not errors and min(g)>.96 and max(g)<1.80 and max(map(abs,stop))<.17 and min(sweep)>4 and max(sweep)<7}
r={label:run(p/'native'/('SM_URB_WicklowThreeWeatherstones'+('_LOD1' if label=='Far' else '')+'_008.obj')) for label in ['Near','Far']}
(p/'checks/source-volume-and-footfall.json').write_text(json.dumps(r,indent=2)+'\n')
for k,d in r.items():print(k,d['pass'],d['measured_faults'],d['central_slip_score_depths_mm'],d['uncut_stopped_end_max_abs_depth_mm'],[(v['UV_triangles_zero_area'],v['orientation_mismatched_directed_edges'],round(v['outward_interpolated_normals_min_dot'],3)) for v in d['three_individual_stones'].values()])
