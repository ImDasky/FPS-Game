"""Exact source-on-source mesh fit of the real ledger and proposed tray. Independent of typed anchors and Godot's native BVH quantization; no fake book box."""
import json,hashlib
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1]
import os
L=Path(os.getenv('FEN_TRAY_LEDGER_ASSET',str(R.parent/'ledger/project/Map001/Props/C-BOOK_MAGAZINE-001')))
T=R/'project/Map001/Props/C-BOX_CONTAINER-001'
def parse(p):
 v=[];f={}
 for line in p.read_text().splitlines():
  if line.startswith('v '):v.append([float(i)*1000 for i in line.split()[1:]])
  if line.startswith('# part '):k=line[7:];f[k]=[]
  if line.startswith('f '):f[k].append([int(c.split('/')[0])-1 for c in line.split()[1:]])
 return np.array(v),f
def tree(v,f):return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
def joints(t,b):return {i+' / '+j:len(p) for i,a in t.items()for j,z in b.items()if (p:=a.overlap(z))}
def full(v,f):return tree(v,sum(f.values(),[]))
def h(tr,x,y,z,up):
 pt=tr.ray_cast((x,y,z),(0,up,0),1000)[0];return float(pt[1])if pt else None
o={}
for tier in ['Near','Far']:
 bp=L/'meshes'/('SM_Basin_Register_'+tier+'.obj');tp=T/'meshes'/('SM_Registry_InTray_'+tier+'.obj');b,bf=parse(bp);t,tf=parse(tp);b+=np.array([0,12.58,0]);lt={k:tree(t,v) for k,v in tf.items()};bt={k:tree(b,v)for k,v in bf.items()};bt_lift={k:tree(b+[0,4,0],v)for k,v in bf.items()};bt_wrong={k:tree(b+[75.,0,0],v)for k,v in bf.items()};contacts=joints(lt,bt);wrong=joints(lt,bt_wrong);lift=joints(lt,bt_lift);sheet=lt['pressed_floor_two_true_open_slots_and_two_load_beads'];bf0=full(b,bf);pairs=[];touched=0;out=0
 for x in np.unique(np.r_[np.linspace(-78.02,78.52,121),-55.5,55.5]):
  for z in np.linspace(-130.1,107.1,169):
   by=h(bf0,x,-6.,z,1);sy=h(sheet,x,26.,z,-1)
   if by is not None and sy is not None:
    gap=by-sy;pairs.append(gap);touched+=abs(gap)<.003;out+=gap < -.005
 o[tier]={'source_sha256':{'book':hashlib.sha256(bp.read_bytes()).hexdigest(),'tray':hashlib.sha256(tp.read_bytes()).hexdigest()},'all_touching_part_pairs_at_authored_position':contacts,'all_touching_part_pairs_plus_4mm':lift,'wrong_book_shifted_75mm_x_all_actual_part_pairs':wrong,'centred_sampled_common_footprint_sites':len(pairs),'minimum_actual_mesh_gap_mm':min(pairs),'tested_physical_touch_points_under_0p003mm':int(touched),'penetration_over_0p005mm':int(out),'max_gap_over_footprint_mm':max(pairs)}
 assert not lift and any('formed_upright' in k or 'retaining_wire' in k for k in wrong)
 assert all(k.startswith('pressed_floor_two_true_open_slots_and_two_load_beads / ')for k in contacts)
 print('dense fit',tier,len(pairs),touched,min(pairs),out,flush=True)
 assert len(pairs)>15000 and touched>100 and out==0
 print(tier,o[tier]['minimum_actual_mesh_gap_mm'],touched,len(pairs),'nominal group contacts',contacts,'wrong',len(wrong))
(R/'proof/ledger-cross-assembly.json').write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
