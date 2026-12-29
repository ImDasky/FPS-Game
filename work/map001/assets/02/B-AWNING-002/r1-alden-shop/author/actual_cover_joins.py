"""Inspect emitted canopy deck/side/front joins with actual triangle rays, measuring edge coverage and coincident surface risk. Decorative mesh geometry only."""
import json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
R=Path(sys.argv[sys.argv.index('--')+1]);D=R/'production/Map001/Props/B-AWNING-002/meshes'
def parts(tier):
 f=D/f'SM_Alden_paint_{tier}.obj';p={};vs=[];current=''
 for l in f.read_text().splitlines():
  if l.startswith('o '):current=l[2:];p[current]=[]
  elif l.startswith('v '):vs.append(Vector(tuple(map(float,l.split()[1:]))))
  elif l.startswith('f '):p[current].append(tuple(int(x.split('/')[0])-1 for x in l.split()[1:]))
 return {k:BVHTree.FromPolygons(vs,faces,all_triangles=True)for k,faces in p.items()}
def yhit(b,x,z):
 hit,_,_,_=b.ray_cast(Vector((float(x),.5,float(z))),Vector((0,-1,0)),1.)
 return float(hit.y)if hit is not None else None
res={}
for tier in ('Near','Far'):
 p=parts(tier);deck=p['Three_Bay_Continuous_Formed_Ribbed_Deck'];front=p['Separate_Continuous_Rolled_Front_Fascia'];reports=[]
 for side in (-1,1):
  cheek=p[('Left'if side<0 else 'Right')+'_Folded_Side_Cheek'];rows=[]
  for x in np.linspace(.873,.926,107)*side:
   for z in [.105,.275,.475,.675]:
    a=yhit(deck,x,z);b=yhit(cheek,x,z);rows.append((float(x),z,a,b))
  overlap=[abs(a-b)for _,_,a,b in rows if a is not None and b is not None]
  reports.append({'side':side,'sample_count':len(rows),'uncovered':sum(a is None and b is None for _,_,a,b in rows),'two_surfaces':len(overlap),'overlap_surface_separation_min_mm':min(overlap)*1000,'exact_close_pairs_under_0_05mm':sum(d<.00005 for d in overlap),'near_coincident_samples':[{'x':x,'z':z,'difference_mm':abs(a-b)*1000}for x,z,a,b in rows if a is not None and b is not None and abs(a-b)<.00005][:12]})
 frontrows=[]
 for x in [-.80,-.48,-.16,.16,.48,.80]:
  for z in np.linspace(.734,.779,46):
   a=yhit(deck,x,z);b=yhit(front,x,z);frontrows.append((x,float(z),a,b))
 overlaps=[abs(a-b)for _,_,a,b in frontrows if a is not None and b is not None]
 res[tier]={'side_joins':reports,'front_join':{'sample_count':len(frontrows),'uncovered':sum(a is None and b is None for _,_,a,b in frontrows),'two_surfaces':len(overlaps),'exact_close_pairs_under_0_05mm':sum(d<.00005 for d in overlaps),'minimum_separation_mm':min(overlaps)*1000}}
 print(tier,res[tier],flush=True)
(R/'proof/actual-rolled-join-cover-rays.json').write_text(json.dumps(res,indent=2)+'\n')
