"""Secondary stand-alone mesh audit. Does not import the authoring module or its intended dimensions."""
import json,sys,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parents[1]
def load(p):
 V=[];g=None;F={}
 for l in p.open():
  if l.startswith('# component'):g=l.split()[-1];g='label' if g in ('label','labelrim') else g
  elif l.startswith('v '):V.append(tuple(map(float,l.split()[1:])))
  elif l.startswith('f '):F.setdefault(g,[]).append(tuple(int(t.split('/')[0])-1 for t in l.split()[1:]))
 N=np.array(V);T={g:BVHTree.FromPolygons(V,f,all_triangles=True) for g,f in F.items()};ids={g:np.unique(f) for g,f in F.items()}
 return N,F,T,ids
def index(V,F,T,I):
 ids=I['label'];s=V[ids];p=s[::2];back=s[1::2]
 assert len(p)==len(back)
 thick=np.linalg.norm(p-back,axis=1)*1000
 gap=np.array([T['body'].find_nearest(Vector(v))[3]*1000 for v in back])
 ind=int(np.argmax(gap))
 return {'extents_mm':{g:[round(float(x),4) for x in np.ptp(V[i],axis=0)*1000] for g,i in I.items()},'paper_pair_count':len(p),'paired_upper_lower_paper_skin_thickness_min_max_mm':[float(thick.min()),float(thick.max())],'paper_back_distance_to_actual_body_unbiased_nearest_tri_min_median_max_mm':list(np.quantile(gap,[0,.5,1])),'max_gap_position_m':back[ind].tolist(),'closed_intersection_proof':'see independent-geometry.json, triangle-pair BVH of the entire resulting surfaces'}
def curve(a,b):
 A,FA,TA,IA=a;B,FB,TB,IB=b;R={}
 for g,ix in IA.items():
  # sample all mesh vertices and face barycentres, not a continuous bound over triangle interiors
  q=np.vstack([A[ix],np.mean(A[np.array(FA[g])],axis=1)])
  x=np.array([TB[g].find_nearest(Vector(v))[3]*1000 for v in q])
  R[g]={'samples':len(x),'deviation_mm_median_p95_max':np.quantile(x,[.5,.95,1]).tolist(),'sampled_equivalent_max_pixels_1080p_horizontal90_1920w_at_2p5m':float(960*x.max()/2500)}
 return R
P=D/'production/meshes'
fs={'Near':next(P.glob('*_Near.obj')),'Far':next(P.glob('*_Far.obj')),'Undented':D/'proof/UndentedControl.obj'}
d={k:load(p) for k,p in fs.items()}
rep={'asset':'F-CAN_BOTTLE-002','scope':'original serialized Godot-coordinate OBJ; offline geometric sampling, not actual graphical frame nor a whole-triangle Hausdorff bound','source_sha256':{k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in fs.items()},'component_readbacks':{k:index(*v) for k,v in d.items()},'near_to_far':curve(d['Near'],d['Far']),'far_to_near':curve(d['Far'],d['Near'])}
p=D/'proof/component-receipt.json';p.write_text(json.dumps(rep,indent=2)+'\n')
a=rep['component_readbacks']
for k,v in a.items():print(k,'hard label thickness',v['paired_upper_lower_paper_skin_thickness_min_max_mm'],'body/back gap',v['paper_back_distance_to_actual_body_unbiased_nearest_tri_min_median_max_mm'])
for g,r in rep['near_to_far'].items(): print(g,r)
assert all(min(v['paired_upper_lower_paper_skin_thickness_min_max_mm'])>.124 and max(v['paired_upper_lower_paper_skin_thickness_min_max_mm'])<.126 for v in a.values())
assert min(a[k]['paper_back_distance_to_actual_body_unbiased_nearest_tri_min_median_max_mm'][2] for k in ('Near','Far'))>3 and a['Undented']['paper_back_distance_to_actual_body_unbiased_nearest_tri_min_median_max_mm'][2]<.151
print('Exact component geometry + real peel/no-peel witness PASS',hashlib.sha256(p.read_bytes()).hexdigest())
