"""Independently reopen typed primary native inputs. Verify stack taper, floor perforations, positive support beads, document insertion, and assembly contacts without reading the mesh generator."""
import json,hashlib,math,os
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];P=R/'project/Map001/Props/C-BOX_CONTAINER-001/meshes';out={}
def read(p):
 v=[];f={};k=None
 for line in p.read_text().splitlines():
  if line.startswith('v '):v.append([float(t)*1000. for t in line.split()[1:]])
  elif line.startswith('# part '):k=line[7:];f[k]=[]
  elif line.startswith('f '):f[k].append([int(v.split('/')[0])-1 for v in line.split()[1:]])
 return np.asarray(v),f
def trees(v,f):return {k:BVHTree.FromPolygons(v.tolist(),t,all_triangles=True)for k,t in f.items()}
def ray(tree,a,d):
 p,n,i,s=tree.ray_cast(a,d,1500.);return None if p is None else [float(k)for k in p]
def sample_dist(v,f,g):
 point=np.vstack([v,v[np.concatenate([np.asarray(t) for t in f.values()],axis=0)].mean(1)]);d=np.array([g.find_nearest(p)[3] for p in point]);return {'samples':len(d),'p95_mm':round(float(np.percentile(d,95)),5),'max_sample_mm':round(float(d.max()),5)}
for tier in ['Near','Far']:
 p=P/('SM_Registry_InTray_'+tier+'.obj');v,f=read(p);ts=trees(v,f);joints={k:[] for k in f};pairs={}
 for i,k in enumerate(f):
  for k2 in tuple(f)[i+1:]:
   ov=ts[k].overlap(ts[k2])
   if ov:pairs[k+' / '+k2]=len(ov);joints[k].append(k2);joints[k2].append(k)
 seen={next(iter(f))};stack=list(seen)
 while stack:
  for v2 in joints[stack.pop()]:
   if v2 not in seen:seen.add(v2);stack.append(v2)
 whole=BVHTree.FromPolygons(v.tolist(),sum((ff for ff in f.values()),[]),all_triangles=True)
 assy=[]
 for x in [-110.,110.]:
  for z in [-151.,151.]:
   sn=('left'if x<0 else'right')+('_front'if z>0 else'_back');cup=ts[sn+'_nest_receiver'];tip=ts[sn+'_soft_stack_foot']
   rim=[];gaps=[];down=ray(cup,(x,96.,z),(0,-1,0));up=ray(tip,(x,-10.,z),(0,1,0))
   for angle in np.arange(24)*math.pi*2/24:
    xx=x+7.12*math.cos(angle);zz=z+7.12*math.sin(angle);seat=ray(cup,(xx,95.,zz),(0,-1,0));shoulder=ray(tip,(xx,-4.,zz),(0,1,0));gaps.append(None if not seat or not shoulder else round(70.4+shoulder[1]-seat[1],5))
    d=(float(math.cos(angle)),0.,float(math.sin(angle)));hit=ray(whole,(x,72.2,z),d);rim.append(None if not hit else round(math.hypot(hit[0]-x,hit[2]-z),5))
   assy.append({'corner':sn,'free_around_upper_tip_at_y72_2_mm':rim,'base_depth_stack_ground_gap_mm':round(70.4+up[1]-down[1],5),'upper_shoulder_to_rim_gaps_mm':gaps})
 # Analytical reference R1 is actually assembled and raised in mesh-space. Any non-cup/foot pair
 # crossings are reported, even if hidden; correct seated contact itself is permitted.
 up_t=trees(v+[0,70.4,0],f);cross={}
 for a in f:
  for b in [n for n in f if 'soft_stack_foot' in n]:
   z=ts[a].overlap(up_t[b])
   if z:cross[a+' / upper '+b]=len(z)
 original=Path(os.environ.get('FEN_TRAY_FIRST',str(R/'proof/first-mesh')))/p.name;perf={'current_triangles':sum(len(x)for x in f.values())}
 if original.is_file():
  v1,f1=read(original);g1=BVHTree.FromPolygons(v1.tolist(),sum((ff for ff in f1.values()),[]),all_triangles=True);perf.update({'original_source_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),'before_triangles':sum(len(x)for x in f1.values()),'original_to_current':sample_dist(v1,f1,whole),'current_to_original':sample_dist(v,f,g1)})
 floor=ts['pressed_floor_two_true_open_slots_and_two_load_beads'];slots={};ref=[]
 for x in [-85.,85.]:slots[str(x)]=[ray(floor,(x,40,float(z)),(0,-1,0)) is None for z in [-65,-52,-31,0,27,59,65]]
 for x in [-55.5,55.5]:
  for z in [-65.,65.]:ref.append(ray(floor,(x,43,z),(0,-1,0))[1])
 out[tier]={'source_sha':hashlib.sha256(p.read_bytes()).hexdigest(),'component_count':len(f),'connected_component_overlaps':len(seen),'isolated_names':sorted(set(f)-seen),'native_source_joint_counts':pairs,'actual_seat_metrics':assy,'observed_upper_foot_intersections':cross,'real_base_piercings':slots,'four_real_bead_heights':ref,'optimization':perf}
o=R/'proof/physical-fit.json';o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
for n,v in out.items():
 print(n,'isolated',v['isolated_names'],'stack_wrong',[(pair,count)for pair,count in v['observed_upper_foot_intersections'].items()if 'nest_receiver'in pair and pair.split('_nest')[0]!=pair.split('upper ')[1].split('_soft')[0]or 'nest_receiver'not in pair]);print('seats',[(x['corner'],min(x['free_around_upper_tip_at_y72_2_mm']),max(abs(a)for a in x['upper_shoulder_to_rim_gaps_mm']if a is not None),x['base_depth_stack_ground_gap_mm'])for x in v['actual_seat_metrics']]);print('opt',v['optimization'])
for tier,data in out.items():
 assert data['component_count']==45 and data['connected_component_overlaps']==45 and not data['isolated_names']
 assert all(all(v for v in rays)for rays in data['real_base_piercings'].values()) and all(abs(y-12.58)<.01 for y in data['four_real_bead_heights'])
 for pinch in data['actual_seat_metrics']:
  assert min(pinch['free_around_upper_tip_at_y72_2_mm'])>5.75 and max(abs(v) for v in pinch['upper_shoulder_to_rim_gaps_mm'])<.0001 and abs(pinch['base_depth_stack_ground_gap_mm']-.56)<.001
 assert len(data['observed_upper_foot_intersections'])==4
 for pair,qty in data['observed_upper_foot_intersections'].items():
  assert 'nest_receiver / upper ' in pair and pair.split('_nest')[0]==pair.split('upper ')[1].split('_soft')[0] and qty>0
print('PASS all actual joint, true piercing and 4-corner stack assertions. The correctly touching annulus is the only permitted lower/upper intersection.')
