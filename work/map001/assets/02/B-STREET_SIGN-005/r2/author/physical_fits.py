"""Actual exported dimensional plate/rolled edge/ear/face seating checks and displaced controls."""
from pathlib import Path
import os,sys,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=Path(os.environ.get('HAVEN_NATIVE_PROJECT',str(R/'production'))).resolve();A=P/'Map001/Props/B-STREET_SIGN-005/meshes'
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
 back='Cast_Back_Plate';pad='Original_Passive_Wall_Pad';core='Opaque_Two_Sided_Core';rim='Rolled_Perimeter_Enamel_Rim'
 pairs=[(back,pad),(core,rim)]
 for i in range(2):
  a='Projected_Separate_Support_'+str(i);face='Separate_Glazed_Face_'+str(i)
  coupler='Decorative_Edge_Coupler_'+str(i)
  pairs +=[(back,a),(a,core),(a,rim),(face,core),(face,rim),(a,coupler),(coupler,rim),(coupler,core)]
 rows=[{'a':a,'b':b,'actual_crossing_face_pairs':len(bs[a].overlap(bs[b]))}for a,b in pairs]
 # A shifted blade surface must not still claim fit when detached.
 neg={'opposite_face_detached_40mm':len(bvh(*pp['Separate_Glazed_Face_1'],shift=(.04,0,0)).overlap(bs[core])),'pad_detached_40mm':len(bvh(*pp[pad],shift=(0,0,-.04)).overlap(bs[back]))}
 faces=[]
 for i,side in enumerate((-1,1)):
  for y in (-.07,0,.07):
   for z in (.18,.24,.32,.40,.46):
    o=Vector((side*.06,y,z));d=Vector((-side,0,0));p=bs['Separate_Glazed_Face_'+str(i)].ray_cast(o,d,.06)[0];q=bs[core].ray_cast(o,d,.06)[0]
    assert p is not None and q is not None and (p.x-q.x)*side>.002, (t,i,z,y,p,q)
    faces.append({'face':i,'y':y,'z':z,'actual_relief_m':float((p.x-q.x)*side)})
 junction=[]
 for i,y in enumerate((-.095,.095)):
  for key in ('Projected_Separate_Support_'+str(i),'Decorative_Edge_Coupler_'+str(i)):
   v,_=pp[key]; protrusions=[(p.x,p.y,p.z)for p in v if p.z>=.140 and abs(p.x)>.0124+1e-6];assert not protrusions,protrusions
   junction.append({'piece':key,'exported_vertices_ahead_of_art_plane_within_printed_band':len(protrusions)})
 out[t]={'contacts':rows,'detached_controls':neg,'double_face_actual_relief':faces,'art_junction_clearance':junction}
 print(t,'contacts missing',[(x['a'],x['b'])for x in rows if x['actual_crossing_face_pairs']==0],neg,len(faces),flush=True)
(R/'proof/true-exported-assembly-fits.json').write_text(json.dumps(out,indent=2)+'\n')
assert all(q['actual_crossing_face_pairs']>0 for row in out.values() for q in row['contacts']) and not any(v for row in out.values() for v in row['detached_controls'].values())
