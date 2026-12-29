"""Actual exported dimensional plate/rolled edge/ear/face seating checks and displaced controls."""
from pathlib import Path
import os,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('VELL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-001/meshes'
def parts(tier):
 d={}
 for p in sorted(A.glob('*_'+tier+'.obj')):
  v=[];k=''
  for l in p.read_text().splitlines():
   if l.startswith('o '):k=l[2:];d[k]=[v,[]]
   elif l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):d[k][1].append(tuple(int(q.split('/')[0])-1 for q in l.split()[1:]))
 for k,(v,f)in d.items():
  ids=sorted({q for a in f for q in a});ix={q:i for i,q in enumerate(ids)};d[k]=([Vector(v[j])for j in ids],[tuple(ix[q]for q in a)for a in f])
 return d
def bvh(v,f,shift=(0,0,0)):return BVHTree.FromPolygons([q+Vector(shift)for q in v],f,all_triangles=True,epsilon=0.)
out={}
for t in ('Near','Far'):
 pp=parts(t);bs={n:bvh(*q)for n,q in pp.items()}
 backing='Pressed_Painted_Rear_Backing';rim='Continuous_Physically_Rolled_Plaque_Metal_Edge';face='Separate_Original_Enamel_Face_Sheet';seal='Thin_Continuous_Recess_Seat'
 pairs=[(backing,rim),(backing,face),(backing,seal),(rim,seal),(rim,face),(face,seal)]
 for i in range(2):
  pad='Wall_Seated_Ear_Pad_'+str(i);ear='Separate_Returned_Mounting_Ear_'+str(i)
  pairs+=[(pad,ear),(ear,backing)]
  for j in range(2):pairs.append((ear,'Rounded_Ear_Visual_Head_'+str(i)+str(j)))
 rows=[{'a':a,'b':b,'actual_crossing_face_pairs':len(bs[a].overlap(bs[b]))}for a,b in pairs]
 neg={'face_shifted_out_40mm_rim_contact':len(bvh(*pp[face],shift=(0,0,.04)).overlap(bs[rim])),
      'left_ear_shifted_back_40mm_backing_contact':len(bvh(*pp['Separate_Returned_Mounting_Ear_0'],shift=(0,0,-.04)).overlap(bs[backing]))}
 out[t]={'contacts':rows,'separated_controls':neg}
 print(t,len(rows),'missing',[(q['a'],q['b'])for q in rows if not q['actual_crossing_face_pairs']],'neg',neg,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
