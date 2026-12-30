"""Actual exported dimensional plate/rolled edge/ear/face seating checks and displaced controls."""
from pathlib import Path
import os,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('ORCH_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-004/meshes'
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
 back='Opaque_Formed_Rear_Casing';rim='Physical_Closed_Extruded_Weather_Frame';face='Opaque_Separate_Notice_Board_Insert';seal='Actual_Separate_Inset_Perimeter_Seal'
 pairs=[(back,rim),(back,face),(back,seal),(rim,seal),(rim,face),(face,seal),(rim,'Sloped_Separate_Rain_Hood_Sheet'),('Sloped_Separate_Rain_Hood_Sheet','Rounded_Forward_Rain_Hem')]
 for i in range(2):
  pad='Wall_Contact_Pad_'+str(i);mount='Independent_Back_Mount_'+str(i);card='Laminated_Paper_Notice_'+str(i)
  pairs += [(pad,mount),(mount,back),(card,face)]
  for j in range(2):pairs.append((mount,'Passive_Back_Mount_Head_'+str(i)+str(j)));pairs.append((card,'Separate_Notice_Clip_'+str(i)+str(j)))
 rows=[{'a':a,'b':b,'actual_crossing_face_pairs':len(bs[a].overlap(bs[b]))}for a,b in pairs]
 neg={'separate_notice_shifted_40mm_off_board':len(bvh(*pp['Laminated_Paper_Notice_0'],shift=(0,0,.04)).overlap(bs[face])), 'hood_shifted_40mm_up_off_frame':len(bvh(*pp['Sloped_Separate_Rain_Hood_Sheet'],shift=(0,.04,0)).overlap(bs[rim]))}
 relief=[]
 for i,x0 in enumerate((-.123,.123)):
  n='Laminated_Paper_Notice_'+str(i)
  for dx in (-.073,.006,.071):
   for y in (-.089,-.025,.034):
    origin=Vector((x0+dx,y,.11));d=Vector((0,0,-1));a,_,_,_=bs[n].ray_cast(origin,d,.095);b,_,_,_=bs[face].ray_cast(origin,d,.095)
    assert a is not None and b is not None and a.z-b.z>.003
    relief.append({'card':i,'x':x0+dx,'y':y,'raised_by_m':float(a.z-b.z)})
 out[t]={'contacts':rows,'separated_controls':neg,'actual_card_relief_rays':relief}
 print(t,len(rows),'contacts missing',[(q['a'],q['b'])for q in rows if q['actual_crossing_face_pairs']==0],len(relief),'relief rays',neg,flush=True)
 assert all(q['actual_crossing_face_pairs']>0 for q in rows) and not any(neg.values()),out[t]
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
