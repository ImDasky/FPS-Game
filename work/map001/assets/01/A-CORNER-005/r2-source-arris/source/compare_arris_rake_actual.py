"""Independent actual written mesh comparison and geometric ray depth analysis, not generator metadata alone.
Usage: python compare_arris_rake_actual.py <R1 native> <R1.1 native> <R2 native>
"""
from pathlib import Path
import json,sys
import numpy as np
R,A,B=map(Path,sys.argv[1:]);old,new=[json.loads((p/'source-dimensions.json').read_text()) for p in [A,B]]
assert old['layout']==new['layout'] and old['rows']==new['rows']
def read(p,role):
 v=[];u=[];f=[];ix=[]
 for l in (p/role['file']).read_text().splitlines():
  if l.startswith('v '):v.append(list(map(float,l.split()[1:])))
  elif l.startswith('vt '):u.append(list(map(float,l.split()[1:])))
  elif l.startswith('f '):
   a=np.array([list(map(int,x.split('/'))) for x in l.split()[1:]])-1;f.append(a[:,0]);ix.append(a[:,1])
 v=np.array(v);u=np.array(u);f=np.array(f);ix=np.array(ix);d={};n=0
 for q in role['parts']:
  t=f[n:n+q['triangles']];i=ix[n:n+q['triangles']];d[q['name']]=(v[t],u[i]);n+=q['triangles']
 assert n==len(f);return d
def raymax(tri,axis,points):
 # maximum actual mesh face intersection along given outward orthogonal ray at each 2D station, barycentric from written OBJ.
 dims=[k for k in range(3) if k!=axis];t=tri[:,:,dims];p=t[:,0];a=t[:,1]-p;b=t[:,2]-p
 den=a[:,0]*b[:,1]-a[:,1]*b[:,0];good=abs(den)>1e-12;vals=[]
 for q in points:
  w=q-p[good];aa=a[good];bb=b[good];de=den[good];s=(w[:,0]*bb[:,1]-w[:,1]*bb[:,0])/de;t2=(aa[:,0]*w[:,1]-aa[:,1]*w[:,0])/de
  inside=(s>=-1e-7)&(t2>=-1e-7)&(s+t2<=1+1e-7)
  if not inside.any():vals.append(np.nan);continue
  xyz=tri[good][:,:,axis];q2=xyz[:,0]+s*(xyz[:,1]-xyz[:,0])+t2*(xyz[:,2]-xyz[:,0]);vals.append(float(q2[inside].max()))
 return np.array(vals)
def stations(q,layout):
 lo=np.array(layout['lo']);hi=np.array(layout['hi']);d=hi-lo;front=q['face']=='front';axis=2 if front else 0;haxis=0 if front else 2
 cross=q['edge'];top=cross in ('top','bottom');length=d[haxis] if top else d[1]
 center=q['along_fraction']*length;pts=[]
 for along in np.clip(center+np.array([-.6,-.3,0,.3,.6])*q['halfwidth_m'],.001,length-.001):
  for dist in [.0015,.0025,.0035,.0045,.0055,.0065,.0075]:
   v=(lo+hi)*.5
   if top:
    v[haxis]=(lo[haxis]+along if front else hi[haxis]-along)
    v[1]=hi[1]-dist if cross=='top' else lo[1]+dist
   else:
    v[1]=lo[1]+along
    if front:v[haxis]=lo[haxis]+dist if cross=='left' else hi[haxis]-dist
    else:v[haxis]=hi[haxis]-dist if cross=='left' else lo[haxis]+dist
   pts.append(v[[i for i in range(3) if i!=axis]])
 return axis,np.array(pts)
results={}
layout={q['name']:q for q in new['layout']}
for tier in ['Near','Far']:
 r=old['roles']['Brick'+tier];s=new['roles']['Brick'+tier];a=read(A,r);b=read(B,s)
 changed=[];same=[];events=[]
 for q in s['brick_sources']:
  n=q['name'];x,ux=a[n];y,uy=b[n]
  if np.array_equal(x,y) and np.array_equal(ux,uy):same.append(n)
  else:changed.append(n)
  for ev in q.get('source_arris_events',[]):
   ax,pts=stations(ev,layout[n]);xq=raymax(x,ax,pts);yq=raymax(y,ax,pts);m=np.isfinite(xq)&np.isfinite(yq)
   loss=(xq[m]-yq[m])*1000;plane=float(layout[n]['hi'][ax])
   direct=m&(xq>plane-.008)&(yq>plane-.008)
   dl=(xq[direct]-yq[direct])*1000
   silhouette=np.isfinite(xq)&(xq>plane-.008)&(~np.isfinite(yq)|(yq<=plane-.008))
   events.append(dict(brick=n,face=ev['face'],edge=ev['edge'],source_crop_id=ev['source_crop_id'],source_edge_px=ev['source_inward_contour_px'],actual_shared_probe_count=int(m.sum()),max_actual_outward_ray_depth_difference_mm=float(loss.max()) if len(loss) else None,max_direct_outer_face_loss_mm=float(dl.max()) if len(dl) else None,actual_outer_silhouette_lost_probes=int(silhouette.sum()),removed_projection_probes=int((np.isfinite(xq)&~np.isfinite(yq)).sum())))
 assert len(same)+len(changed)==157 and all(layout[n]['row'] in range(18,23) for n in changed)
 realized=[e for e in events if (e['max_direct_outer_face_loss_mm'] is not None and e['max_direct_outer_face_loss_mm']>.65) or e['actual_outer_silhouette_lost_probes']>0]
 results[tier]=dict(exact_unchanged_written_bricks=len(same),changed_written_bricks=changed,source_edge_events=len(events),independent_actual_events_with_over_0_65mm_face_loss_or_removed_projection=len(realized),max_direct_outer_face_loss_mm=max(e['max_direct_outer_face_loss_mm'] or 0 for e in events),actual_silhouette_lost_probes=sum(e['actual_outer_silhouette_lost_probes'] for e in events),scope_note='A ray can hit deeper rear bevel or side after the outer silhouette is removed; large full-ray differences are not literal chip depths. Direct face metric requires both hits within 8mm of nominal outer plane.',events=events)
# Actual 27 selected mortar components, measure real center face recess versus exact original written outer plane.
a=read(R,old['roles']['Mortar']);b=read(B,new['roles']['Mortar']);changed=[];same=[];checks=[]
target={x['name']:x for x in new['localized_R2']['real_raked_joint_components']}
parts={q['name']:q for q in old['roles']['Mortar']['parts']}
for n,(x,ux) in a.items():
 y,uy=b[n]
 if np.array_equal(x,y) and np.array_equal(ux,uy):same.append(n)
 else:changed.append(n)
 if n in target:
  ax=2 if target[n]['front'] else 0;lo,hi=np.array(parts[n]['bounds_m']);center=(lo+hi)*.5;pts=np.array([center[[i for i in range(3) if i!=ax]]])
  v1=raymax(x,ax,pts)[0];v2=raymax(y,ax,pts)[0];depth=(v1-v2)*1000
  assert 1.7<depth<3.3,(n,depth)
  checks.append(dict(component=n,actual_center_rake_depth_mm=float(depth),actual_original_joint_plane_m=float(v1),actual_new_joint_plane_m=float(v2)))
assert set(changed)==set(target) and len(checks)==27
out={"scope":"Independent exact written indexed positions and UVs per named actual component; physical orthogonal barycentric ray sample of chip loss versus R1.1 and actual new raked mortar depth. Source photographic contour is interpreted bounded material loss, not exact supplier metrology.","brick":results,"mortar":{"exact_unchanged_components":len(same),"changed_components":changed,"actual_center_recess_min_max_mm":[min(x['actual_center_rake_depth_mm']for x in checks),max(x['actual_center_rake_depth_mm']for x in checks)],"samples":checks}}
print(json.dumps(out,indent=2))
