"""Independent read-only actual written OBJ connected component, physical separation and interior face conditioning checks."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(sys.argv[1]);j=json.loads((D/'source-dimensions.json').read_text());results={}
for tier in ['Near','Far']:
 role=j['roles']['Brick'+tier];p=D/role['file'];v=[];f=[];uv=[];ix=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):v.append(list(map(float,l.split()[1:])))
  elif l.startswith('vt '):uv.append(list(map(float,l.split()[1:])))
  elif l.startswith('f '):
   k=np.array([[int(a)-1 for a in q.split('/')] for q in l.split()[1:]])
   f.append(k[:,0]);ix.append(k[:,1])
 v=np.array(v);f=np.array(f);uv=np.array(uv);ix=np.array(ix);assert len(f)==role['triangles']
 o=0;z=0;bounds=[];count=0;interior=0;sliver=0;rel=[];minangles=[];ids=[]
 for layout,part,src in zip(j['layout'],role['parts'],role['brick_sources']):
  a=v[o:o+part['vertices']];b=f[z:z+part['triangles']]-o;c=uv[ix[z:z+part['triangles']]]
  assert b.min()==0 and b.max()==len(a)-1,part['name']
  ed=np.concatenate([b[:,[0,1]],b[:,[1,2]],b[:,[2,0]]]);_,n=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert np.all(n==2)
  assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(a)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(a)+ed[:,0]))
  w=a[b];normal=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]);assert np.linalg.norm(normal,axis=1).min()>1e-12
  q=c[:,1]-c[:,0];r=c[:,2]-c[:,0];assert abs(q[:,0]*r[:,1]-q[:,1]*r[:,0]).min()>1e-14
  vol=np.einsum('ij,ij->i',w[:,0],np.cross(w[:,1],w[:,2])).sum()/6;assert vol>0
  bounds.append((a.min(0),a.max(0)));count+=1
  # Interior true source-warped face, excluding rounded bevel margin deliberately narrow triangles.
  lo=np.array(layout['lo']);hi=np.array(layout['hi']);rad=src['bevel_radius_m']
  for ax,name in [(2,'front'),(0,'side')]:
   if not layout[name]:continue
   dims=[i for i in range(3) if i!=ax]
   mask=(np.abs(w[:,:,ax]-hi[ax])<.005).all(axis=1)
   for k in dims:mask&=(w[:,:,k].mean(axis=1)>lo[k]+rad+.004)&(w[:,:,k].mean(axis=1)<hi[k]-rad-.004)
   if mask.any():
    t=w[mask];g=np.roll(t,1,1)-t;g2=g[:,:,dims];le=np.linalg.norm(g2,axis=2);ca=-np.sum(g2*np.roll(g2,-1,1),axis=2)/(le*np.roll(le,-1,1));ang=np.degrees(np.arccos(np.clip(ca,-1,1))).min(axis=1)
    interior+=len(ang);sliver+=int((ang<10).sum());minangles.extend(ang.tolist());rel.extend(((t[:,:,ax]-hi[ax])*1000).ravel().tolist())
  ids.extend([src['source_front_crop'],src['source_side_crop']])
  o+=len(a);z+=len(b)
 assert o==len(v) and z==len(f) and count==j['actual_brick_count'] and interior>0
 intersections=0;minsep=1000
 for i,(al,ah) in enumerate(bounds):
  for bl,bh in bounds[i+1:]:
   gap=np.maximum(al-bh,bl-ah)
   if (gap<1e-6).all():intersections+=1
   else:minsep=min(minsep,float(gap.max()))
 assert intersections==0
 results[tier]=dict(actual_mesh_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),actual_closed_individual_brick_components=count,actual_triangles=len(f),pairwise_AABB_overlap=intersections,minimum_axis_separation_between_actual_brick_boxes_mm=minsep*1000,distinct_real_fired_clay_source_crop_ids=len(set(ids)),interior_exposed_face_triangles=interior,interior_projected_slivers_below_10_degrees=sliver,minimum_interior_projected_angle_deg=min(minangles) if minangles else None,actual_exposed_interior_relief_span_mm=[min(rel),max(rel)] if rel else [])
print(json.dumps(dict(scope="Actual written OBJ arrays: per-brick closed positive volumes and UV, actual pairwise conservative bounding box separation. Interior source face triangle conditioning excludes intentional narrow geometric bevel strips. No art or frame-rate score.",results=results),indent=2))
