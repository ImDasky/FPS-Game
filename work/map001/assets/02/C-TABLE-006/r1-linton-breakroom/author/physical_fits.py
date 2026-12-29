"""Actual exported triangle contacts for passive original breakroom furniture; no structural rating or load claim."""
import sys,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]);A=R/'production/Map001/Props/C-TABLE-006/meshes'
def parts(tier):
 out={}
 for p in sorted(A.glob('*_'+tier+'.obj')):
  v=[];c=''
  for l in p.read_text().splitlines():
   if l.startswith('o '):c=l[2:];out[c]=[v,[]]
   elif l.startswith('v '):v.append(Vector(tuple(map(float,l.split()[1:]))))
   elif l.startswith('f '):out[c][1].append(tuple(int(w.split('/')[0])-1 for w in l.split()[1:]))
 for k,(v,fs)in out.items():
  ids=sorted({j for t in fs for j in t});m={j:i for i,j in enumerate(ids)};out[k]=([v[j]for j in ids],[tuple(m[j]for j in t)for t in fs])
 return out
def bv(v,f,shift=(0,0,0)):return BVHTree.FromPolygons([p+Vector(shift)for p in v],f,all_triangles=True)
res={}
for tier in ('Near','Far'):
 p=parts(tier);b={k:bv(*v)for k,v in p.items()};contacts=[]
 def contact(a,c):contacts.append({'a':a,'b':c,'intersecting_triangle_pairs':len(b[a].overlap(b[c]))})
 top='Separate_Thin_Warm_Laminate_Face';board='Actual_Pressed_Board_Substrate';edge='Continuous_Rolled_Charcoal_Edge_Band'
 contact(top,board);contact(top,edge);contact(board,edge)
 for j in range(2):
  bar='Upper_Continuous_Transverse_Support_'+str(j);contact(bar,board)
  for k in ('West','East'):
   sled=k+'_Continuous_Curved_Loop_Sled';seat=k+'_Upper_Load_Seat_Plate_'+str(j);head=k+'_Underside_Captive_Head_'+str(j)
   contact(bar,sled);contact(seat,sled);contact(seat,bar);contact(seat,board);contact(head,seat)
 for k in ('West','East'):
  for j in range(2):contact(k+'_Continuous_Curved_Loop_Sled',k+'_Molded_Runner_Shoe_'+str(j))
 negtop=bv(*p[top],shift=(0,.025,0));negsled=bv(*p['East_Continuous_Curved_Loop_Sled'],shift=(.20,0,0))
 a={'actual_contacts':contacts,'raised_top_board_negative':len(negtop.overlap(b[board])),'raised_top_edge_negative':len(negtop.overlap(b[edge])),'displaced_sled_seat_negative':len(negsled.overlap(b['East_Upper_Load_Seat_Plate_0']))}
 res[tier]=a;print(tier,len(contacts),[q for q in contacts if q['intersecting_triangle_pairs']==0],{k:v for k,v in a.items()if k!='actual_contacts'},flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(res,indent=2)+'\n')
