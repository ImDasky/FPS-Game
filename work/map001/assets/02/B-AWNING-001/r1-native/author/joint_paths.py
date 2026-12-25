"""Cross-component inclusion and physical source truth. Only validation-only controls, no structural or equipment design."""
from pathlib import Path
import hashlib,json,math
import numpy as np
from mathutils.bvhtree import BVHTree
r=Path(__file__).resolve().parents[1];D=r/'project/Map001/Props/B-AWNING-001/meshes';out={}
def op(path):
 v=[];f={};tag=None
 for line in path.read_text().splitlines():
  if line.startswith('v '):v.append([float(x)*1000 for x in line.split()[1:]])
  if line.startswith('# part '):tag=line[7:];f[tag]=[]
  if line.startswith('f '):f[tag].append([int(z.split('/')[0])-1 for z in line.split()[1:]])
 return np.array(v),f
def cast(q,a,vec):
 hit=q.ray_cast(a,vec,10000)[0];return None if hit is None else [float(x)for x in hit]
for tier in ['Near','Far']:
 p=D/('SM_Tallo_Market_Canopy_'+tier+'.obj');v,f=op(p);tt={n:BVHTree.FromPolygons(v.tolist(),q,all_triangles=True)for n,q in f.items()};tree=BVHTree.FromPolygons(v.tolist(),sum(f.values(),[]),all_triangles=True);adj={n:[]for n in f};ct={}
 for i,a in enumerate(f):
  for b in tuple(f)[i+1:]:
   count=len(tt[a].overlap(tt[b]));
   if count:ct[a+' / '+b]=count;adj[a].append(b);adj[b].append(a)
 seen={next(iter(f))};stack=list(seen)
 while stack:
  for n in adj[stack.pop()]:
   if n not in seen:seen.add(n);stack.append(n)
 # roof chord vs true cloth through the middle/thirds. All output values read directly from
 # actual reopened production faces, no regeneration from the analytic sag formula.
 bays=[];old=[]
 for j,tag in enumerate(['left','middle','right']):
  web=tt['canopy_'+tag+'_lapped_woven_web'];x0=-1200+j*800
  b={}
  for s in [.22,.48,.76]:
   z=68+950*s;xs=[x0+11.,x0+185.7,x0+398.7,x0+593.9,x0+786.];ys=[cast(web,[x,620,z],[0,-1,0])[1]for x in xs];slat=ys[0]+(ys[-1]-ys[0])*(xs[2]-xs[0])/(xs[-1]-xs[0]);b[str(s)]={'x_mm':xs,'upper_y_mm':ys,'chord_to_actual_center_mm':slat-ys[2]}
  bays.append(b)
 slits={};heads={}
 for xc in [-400.,400.]:
  slits[str(xc)]=[[cast(tree,[xc,y,1140],[0,0,-1])[2]if cast(tree,[xc,y,1140],[0,0,-1])else None for y in [64.,95.,120.,143.]]];heads[str(xc)]=[[cast(tree,[xc+d,95,1140],[0,0,-1])[2]for d in [-15,15]]]
 folds={}
 for j,xc in enumerate([-400.,400.]):
  lower=tt['canopy_'+['left','middle'][j]+'_lapped_woven_web'];upper=tt['canopy_'+['middle','right'][j]+'_lapped_woven_web'];rows=[]
  for z in [197.3,344.2,518.8,689.2,851.7]:
   x=xc+1.7;roof=cast(upper,[x,620,z],[0,-1,0])[1];base=cast(lower,[x,620,z],[0,-1,0])[1];under=cast(upper,[x,60,z],[0,1,0])[1];rows.append({'upper_y':roof,'lower_y':base,'under_of_overlapping_cloth_y':under,'physical_lap_step_mm':roof-base,'intercloth_clearance_mm':under-base})
  folds[str(xc)]=rows
 thread={}
 for k in tt:
  if k.startswith('running_lock_thread_'):thread[k]=[t for t in adj[k]if t.startswith('canopy_')]
 out[tier]={'source_sha':hashlib.sha256(p.read_bytes()).hexdigest(),'per_piece_count':len(f),'connected_assembly_count':len(seen),'isolated':sorted(set(f)-seen),'physical_contacts':ct,'actual_roof_bay_relief':bays,'true_front_gaps_outer_views_z_mm':slits,'neighbor_valance_z_mm':heads,'real_overlapping_edge_sections':folds,'two_real_stitch_to_both_lapped_webs':thread};print(tier,'isolated',sorted(set(f)-seen),'val',slits,'depth',[b['0.48']['chord_to_actual_center_mm']for b in bays],'lap',[v2[0]['intercloth_clearance_mm']for v2 in folds.values()],'thread',thread)
(r/'proof/joint-paths.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')

for tier,d in out.items():
 assert not d['isolated'] and d['connected_assembly_count']==d['per_piece_count']
 assert [b['0.48']['chord_to_actual_center_mm'] for b in d['actual_roof_bay_relief']][0]>20.0
 assert min(b['0.48']['chord_to_actual_center_mm'] for b in d['actual_roof_bay_relief'])>14.0
 assert all(all(.1<y['intercloth_clearance_mm']<.85 and y['physical_lap_step_mm']>1.95 for y in span)for span in d['real_overlapping_edge_sections'].values())
 assert all(all(x is None or x<1015. for x in ys[0])for ys in d['true_front_gaps_outer_views_z_mm'].values())
 if tier=='Near':assert len(d['two_real_stitch_to_both_lapped_webs'])==2 and all(len(a)==2 for a in d['two_real_stitch_to_both_lapped_webs'].values())
 else:assert not d['two_real_stitch_to_both_lapped_webs']
print('pass all actual web/lap/slit/stitch/contact gates')
