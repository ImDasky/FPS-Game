"""Actual emitted closed part contact and deliberately separated assembly controls."""
from pathlib import Path
import sys,json,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('CANAL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-002/meshes'
def parts(t):
 d={}
 for p in sorted(A.glob('*_'+t+'.obj')):
  v=[];k=''
  for l in p.read_text().splitlines():
   if l.startswith('o '):k=l[2:];d[k]=[v,[]]
   elif l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):d[k][1].append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
 for k,(v,f)in d.items():
  ids=sorted({i for tri in f for i in tri});idx={q:i for i,q in enumerate(ids)};d[k]=([Vector(v[q])for q in ids],[tuple(idx[q]for q in tri)for tri in f])
 return d
def bvh(v,f,s=(0,0,0)):return BVHTree.FromPolygons([q+Vector(s)for q in v],f,all_triangles=True,epsilon=0.)
out={}
for t in ('Near','Far'):
 pp=parts(t);bs={k:bvh(*v)for k,v in pp.items()}
 base='Grade_Seated_Cast_Base_Flange';post='Rounded_Square_Single_Post';sleeve='Separate_Rounded_Base_Sleeve';cap='Separate_Formed_Top_Cap';back='Pressed_Rear_Sign_Backing';rim='Continuous_Thin_Returned_Plaque_Edge';seal='Inset_Continuous_Dark_Face_Seat';face='Original_Fictional_Directional_Enamel_Plate'
 pairs=[(base,post),(base,sleeve),(post,sleeve),(post,cap),(back,rim),(back,seal),(back,face),(rim,face),(rim,seal),(face,seal)]
 for i in range(2):
  for j in range(2):pairs.append((base,'Base_Passive_Captive_Head_'+str(i)+str(j)))
  collar='Rounded_Mount_Collar_'+str(i);seat='Independent_Forward_Plaque_Seat_'+str(i);pairs+=[(post,collar),(collar,seat),(seat,back)]
  for j in range(2):pairs.append((collar,'Collar_Visual_Round_Head_'+str(i)+str(j)))
 rows=[{'a':a,'b':b,'actual_crossing_face_pairs':len(bs[a].overlap(bs[b]))}for a,b in pairs]
 neg={'plaque_face_moved_40mm_loses_return':len(bvh(*pp[face],(0,0,.04)).overlap(bs[rim])),'seat_moved_40mm_forward_loses_collar':len(bvh(*pp['Independent_Forward_Plaque_Seat_0'],(0,0,.04)).overlap(bs['Rounded_Mount_Collar_0']))}
 out[t]={'actual_contacts':rows,'negatives':neg}
 print(t,len(rows),'missing',[(q['a'],q['b'])for q in rows if not q['actual_crossing_face_pairs']],'negatives',neg,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
