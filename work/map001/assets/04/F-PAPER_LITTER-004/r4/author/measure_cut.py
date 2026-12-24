"""Measure the cut on the serialized top-edge perimeter, independent of author functions.
The relaxed sheet coordinate is inferred from physical x before the curl; no input height
or punch parameter is used to report depth. Control anchors are just outside the bite.
"""
import json,sys
from pathlib import Path
from bisect import bisect_left
P=Path(__file__).resolve().parents[1]; out={}
for fn in sorted((P/'production/meshes').glob('*.obj')):
 verts=[];uv=[]
 for l in fn.open():
  if l.startswith('v '):verts.append(list(map(float,l.split()[1:])))
  if l.startswith('vt '):uv.append(list(map(float,l.split()[1:])))
 edge=[]
 n=next(v['paired_skin_vertices'] for v in json.loads((P/'proof/source-build.json').read_text())['tiers'] if v['obj']==fn.name)
 for i in range(n):
  if abs(uv[i][1]-.989)<1e-5:
   a,b=verts[i],verts[i+n];x=(a[0]+b[0])*.5*1000+38.5;z=(a[2]+b[2])*.5*1000
   edge.append([x,z])
 edge.sort();x=[p[0] for p in edge]
 def interp(v):
  i=min(len(edge)-2,max(0,bisect_left(x,v)-1));a,b=edge[i],edge[i+1];return a[1]+(b[1]-a[1])*(v-a[0])/(b[0]-a[0])
 lo,hi=15.95,22.5;za,zb=interp(lo),interp(hi)
 def baseline(v):return za+(v-lo)*(zb-za)/(hi-lo)
 arc=[(xx,z-baseline(xx)) for xx,z in edge if lo<=xx<=hi]
 deep=max(z for _,z in arc);xdeep=max(arc,key=lambda p:p[1])[0]
 # Integrated real void area in a top-normal view.
 pts=[(lo,0),*arc,(hi,0)];area=sum((x1-x0)*.5*(max(y0,0)+max(y1,0)) for (x0,y0),(x1,y1) in zip(pts,pts[1:]))
 out[fn.name]={'measured_recess_mm':deep,'deepest_x_relative_to_original_blank_mm':xdeep,'top_edge_samples_in_recess':len(arc),'projected_top_contour_missing_area_mm2':area,'measured_coordinates_mm':pts,'check_depth_above_2p5':deep>2.5,'check_recess_area_above_9':area>9}
(P/'proof/punch-measure.json').write_text(json.dumps(out,indent=2)+'\n')
print([(n,r['measured_recess_mm'],r['projected_top_contour_missing_area_mm2']) for n,r in out.items()])
assert all(v['check_depth_above_2p5'] and v['check_recess_area_above_9'] for v in out.values())
