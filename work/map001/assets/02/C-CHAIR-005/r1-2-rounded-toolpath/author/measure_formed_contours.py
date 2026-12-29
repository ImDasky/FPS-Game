"""Recover both real aperture and outer lip directly from exported OBJ triangle/UV adjacency, not from the authoring curve. UV regions separate upper veneer from the real laminated bevel band; the two loops are independently identified by measured extents. Quantify largest physical polygon chords and profile reversal at the two shoulders."""
import json,numpy as np,sys
from pathlib import Path
from collections import defaultdict
r=Path(__file__).resolve().parents[1];old=Path(sys.argv[1]);out={}
def run(path):
 pts=[];uv=[];fs=[];edges=defaultdict(list);stations={}
 for line in path.read_text().splitlines():
  ll=line.split()
  if not ll:continue
  if ll[0]=='v':pts.append(tuple(map(float,ll[1:])))
  elif ll[0]=='vt':uv.append(tuple(map(float,ll[1:])))
  elif ll[0]=='f':
   ids=[];tex=[]
   for v in ll[1:]:
    data=v.split('/');ix=int(data[0])-1;it=int(data[1])-1;ids.append(ix);tex.append(uv[it])
   lab='upper'if all(v>.25 for u,v in tex)and np.mean([t[0]for t in tex])<.5 else 'return'if all(v<.24 for u,v in tex)else 'other'
   if lab=='upper':
    for ix,tq in zip(ids,tex):stations[ix]=tq
   for j in range(3):edges[tuple(sorted([ids[j],ids[(j+1)%3]]))].append(lab)
 ring=defaultdict(list)
 for (a,b),v in edges.items():
  if set(v)=={'upper','return'}:ring[a].append(b);ring[b].append(a)
 assert all(len(l)==2 for l in ring.values());seen=set();loops=[];pts=np.array(pts)*1000.
 for v in ring:
  if v in seen:continue
  lst=[];n=v;last=-1
  while n not in seen:
   seen.add(n);lst.append(n);adj=ring[n];a=adj[0]if adj[0]!=last else adj[1];last,n=n,a
  assert n==v;loops.append(lst)
 assert len(loops)==2;inside,outer=sorted(loops,key=lambda item:np.ptp(pts[item,0]));X=pts[inside];info={'exported_real_boundary_loops':2,'true_grip_circumference_stations':len(inside),'cut_radii':{},'shoulders':{}}
 for sd,si in [('left',-1),('right',1)]:
  lens=[];nodes=set()
  for i,k in enumerate(inside):
   k2=inside[(i+1)%len(inside)];a,b=pts[k],pts[k2]
   if min(si*a[0],si*b[0])>48.5:
    lens.append(float(np.linalg.norm(a-b)));nodes.update([k,k2])
  chord=max(lens);rr=12.4;sag=rr-np.sqrt(max(0.,rr*rr-(chord/2)**2));info['cut_radii'][sd]={'observed_end_segments':len(lens),'max_native_3d_chord_mm':chord,'approx_sag_vs_nominal_12_4mm_arc_mm':sag}
  ux=.026 if si<0 else .475;side=[k for k in outer if abs(stations[k][0]-ux)<.00001];side.sort(key=lambda k:stations[k][1]);assert len(side)>30;top=[k for k in outer if abs(stations[k][1]-.982)<1e-5];top.sort(key=lambda k:(-si*pts[k,0]));j=side[-1];assert j in top
  q=pts[side];face=pts[top];idx=top.index(j);assert idx==0
  vd=q[-1,:2]-q[-2,:2];vd=vd/np.linalg.norm(vd);vd2=face[1,:2]-face[0,:2];vd2=vd2/np.linalg.norm(vd2);turn=float(np.degrees(np.arccos(np.clip(vd@vd2,-1,1))));info['shoulders'][sd]={'true_upper_veneer_boundary_turn_degrees_xy':turn,'local_height_reverse_mm':float(max(q[-15:,1])-q[-1,1]),'upper_face_3d_end_mm':q[-1].tolist(),'previous_station_mm':q[-2].tolist(),'next_top_row_station_mm':face[1].tolist()}
 return info
for n,w in [('held_nested_source',old),('rounded_candidate',r)]:
 out[n]={t:run(w/'production/Map001/Props/C-CHAIR-005/meshes'/f'SM_Valwen_ply_{t}.obj')for t in ['Near','Far']}
for n,x in out.items():
 for l,v in x.items():print(n,l,v['true_grip_circumference_stations'],[(round(y['max_native_3d_chord_mm'],2),round(y['approx_sag_vs_nominal_12_4mm_arc_mm'],3))for y in v['cut_radii'].values()],[(round(y['true_upper_veneer_boundary_turn_degrees_xy'],2),round(y['local_height_reverse_mm'],3))for y in v['shoulders'].values()])
(r/'proof/extracted-wood-boundary-comparison.json').write_text(json.dumps({'scope':'All contours recovered from exported shell vertex/triangle/UV boundaries, not analytic outputs. Chord sag is an approximate comparison to 12.4mm design radius, actual chord lengths and corner tangent directions are raw physical data.','results':out},indent=2)+'\n')
