"""Prove actual static modeled sheet/bracket/seat contacts from exported triangles; decorative game geometry only, no load/design validation."""
import sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]);A=R/'production/Map001/Props/B-AWNING-002/meshes'
def parts(tier):
 o={}
 for f in sorted(A.glob('*_'+tier+'.obj')):
  v=[];n=''
  for l in f.read_text().splitlines():
   if l.startswith('o '):n=l[2:];o[n]=[v,[]]
   elif l.startswith('v '):v.append(tuple(map(float,l.split()[1:])))
   elif l.startswith('f '):o[n][1].append(tuple(int(s.split('/')[0])-1 for s in l.split()[1:]))
 for k,(v,fs)in o.items():
  ids=sorted({j for t in fs for j in t});m={j:i for i,j in enumerate(ids)};o[k]=([Vector(v[j])for j in ids],[tuple(m[j]for j in t)for t in fs])
 return o
def bv(v,f,shift=(0,0,0)):return BVHTree.FromPolygons([p+Vector(shift)for p in v],f,all_triangles=True)
out={}
for tier in ('Near','Far'):
 p=parts(tier);b={k:bv(*v)for k,v in p.items()};rows=[]
 def test(a,c):rows.append({'a':a,'b':c,'intersecting_triangle_pairs':len(b[a].overlap(b[c]))})
 deck='Three_Bay_Continuous_Formed_Ribbed_Deck'
 front='Separate_Continuous_Rolled_Front_Fascia';rear='Rear_Folded_Mount_And_Flashing'
 test(deck,front);test(deck,rear)
 for n in ('Left','Right'):
  ck=n+'_Folded_Side_Cheek';test(deck,ck);test(front,ck);test(rear,ck)
 for i in range(3):test(deck,'Formed_Open_Underdeck_Rail_'+str(i))
 for i,n in enumerate(('West','East')):
  pl=n+'_Physical_Wall_Mount_Plate';brace=n+'_Curved_Soffit_Brace';seat=n+'_Underdeck_Brace_Seat';rail='Formed_Open_Underdeck_Rail_'+str(i*2)
  test(rear,pl);test(pl,brace);test(rail,seat);test(brace,seat)
  for j in range(2):test(pl,n+'_Recessed_Visible_Head_'+str(j))
 neg={}
 for i,n in enumerate(('West','East')):
  brace=n+'_Curved_Soffit_Brace';seat=n+'_Underdeck_Brace_Seat'
  neg[n]=len(bv(*p[brace],shift=(0,0,.18)).overlap(b[seat]))
 out[tier]={'actual_contacts':rows,'displaced_brace_to_seat_negative':neg};print(tier,len(rows),[q for q in rows if q['intersecting_triangle_pairs']==0],neg,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
