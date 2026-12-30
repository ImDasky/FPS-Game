"""Actual exported dimensional plate/rolled edge/ear/face seating checks and displaced controls."""
from pathlib import Path
import os,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('MERE_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-003/meshes'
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
 back='Circular_Pressed_Backplate';rim='Continuous_Cast_Bevelled_Perimeter';face='Separate_Circular_Enamel_Disk';seal='Physically_Recessed_Perimeter_Gasket'
 pairs=[(back,rim),(back,face),(back,seal),(rim,seal),(rim,face),(face,seal),('Wall_Contact_Pad','Independent_Cast_Wall_Mount')]
 for i in range(2):
  stand='Separate_Standoff_Block_'+str(i);pairs += [('Independent_Cast_Wall_Mount',stand),(stand,back)]
  for j in range(2):pairs.append(('Independent_Cast_Wall_Mount','Passive_Head_'+str(i)+str(j)))
 for i in range(3):pairs.append((face,'Sculpted_Enamel_Water_Stroke_'+str(i)))
 rows=[{'a':a,'b':b,'actual_crossing_face_pairs':len(bs[a].overlap(bs[b]))}for a,b in pairs]
 neg={'disk_shifted_out_40mm_rim_contact':len(bvh(*pp[face],shift=(0,0,.04)).overlap(bs[rim])), 'mount_shifted_back_40mm_standoff_contact':len(bvh(*pp['Independent_Cast_Wall_Mount'],shift=(0,0,-.04)).overlap(bs['Separate_Standoff_Block_0']))}
 relief=[]
 for i,y in enumerate((-.036,0,.036)):
  n='Sculpted_Enamel_Water_Stroke_'+str(i)
  for x in (-.049,.003,.051):
   yy=y+.009*__import__('math').sin(2*__import__('math').pi*((x/.095+1)/2))
   origin=Vector((x,yy,.08));d=Vector((0,0,-1));a,_,_,_=bs[n].ray_cast(origin,d,.06);b,_,_,_=bs[face].ray_cast(origin,d,.06)
   assert a is not None and b is not None and a.z-b.z>.0035
   relief.append({'stroke':i,'x':x,'raised_by_m':float(a.z-b.z)})
 out[t]={'contacts':rows,'separated_controls':neg,'actual_sculpted_emblem_relief_rays':relief}
 assert all(q['actual_crossing_face_pairs']>0 for q in rows) and not any(neg.values()),out[t]
 print(t,len(rows),'true contacts',len(relief),'relief rays',neg,flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
