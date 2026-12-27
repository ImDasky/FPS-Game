"""Numerical proof: exact exported OBJ, actual Blender CPU BVH (no idealized sections); detector rejects duplicate contact and holes.
Usage Blender --python ... -- R1_DIRECTORY R41_DIRECTORY JSON."""
import sys,math,json,hashlib
from pathlib import Path
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
r,n,out=map(Path,sys.argv[sys.argv.index('--')+1:]);result={'asset':'A-INT-006 local R4.1 optical recovery','source':'original watertight editorial donors preserved; native rendered stack now physically one shared film with exposed glass edge','ties':{}}
def read(p):
 v=[];u=[];nn=[];f=[];uv=[];no=[]
 for l in p.open():
  a=l.split()
  if a[0]=='v':v.append(tuple(map(float,a[1:])))
  elif a[0]=='vt':u.append(tuple(map(float,a[1:])))
  elif a[0]=='vn':nn.append(tuple(map(float,a[1:])))
  elif a[0]=='f':
   t=[[int(x)-1 for x in c.split('/')] for c in a[1:]];f.append(tuple(v[x[0]] for x in t));uv.append(tuple(u[x[1]] for x in t));no.extend([nn[x[2]] for x in t])
 assert all(abs(sum(k*k for k in p)-1)<1e-5 for p in no)
 assert min(abs((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])) for a,b,c in uv)>1e-11
 return f
def cap(f):return all(abs(v[2]-.1112)<1e-8 for v in f)
def ar(f):
 a,b,c=f;return .5*((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
def tree(fs):
 vs={v:i for i,v in enumerate(sorted(set(x for f in fs for x in f)))};return BVHTree.FromPolygons([Vector(x) for x in vs],[[vs[x] for x in f] for f in fs],all_triangles=True,epsilon=0)
def solidity(fs):
 edge=Counter((a,b) for tr in fs for a,b in zip(tr,tr[1:]+tr[:1]));bad=sum(not (v==1 and edge[(b,a)]==1) for (a,b),v in edge.items())
 vol=sum(Vector(a).dot(Vector(b).cross(Vector(c))) for a,b,c in fs)/6
 return bad,vol
for lab,post in [('Near',''),('Far','_LOD1')]:
 gn='SM_URB_PolishedMirrorFrontSheet'+post+'_006.obj';sn='SM_URB_SealedBackSilver'+post+'_006.obj'
 orig=read(r/'native'/gn);glass=read(n/'native'/gn);silver=read(r/'native'/sn)
 # For volume/closure remove film internal to the combined glass/cast-silver optical stack; it remains exactly once in the runtime mesh.
 solid=[f for f in silver if not cap(f)]+glass;bad,vol=solidity(solid)
 wrong,_=solidity([f for f in silver if not cap(f)]+[f for f in glass if not cap(f)]);assert bad==0 and vol>0 and wrong>0
 ca,cb,cc=[[f for f in fs if cap(f)] for fs in (orig,glass,silver)];a0=-sum(ar(f) for f in ca);ar41=-sum(ar(f) for f in cb);a_sil=sum(ar(f) for f in cc)
 assert min(-ar(f) for f in cb)>0 and min(ar(f) for f in cc)>0 and abs(a0-ar41-a_sil)<1e-8
 assert sorted([f for f in orig if not cap(f)])==sorted([f for f in glass if not cap(f)]),'Any edit to visible front, rolled edge or bevel is forbidden here'
 one=tree(cb);film=tree(cc);old=tree(ca);dir=Vector((0,0,1))
 def hit(b,x,y):return b.ray_cast(Vector((x,y,.1107)),dir,.001)[0] is not None
 good=wrong_fail=0
 for j in range(39):
  for i in range(69):
   x=1.338+1.324*i/68;y=1.030+.738*j/38
   assert hit(old,x,y) and hit(film,x,y) and not hit(one,x,y)
   good+=1;wrong_fail+=1
 # Check exposed annulus at triangle centroids rather than theoretically truncated rectangle: every actual little glass return remains optically sealed.
 bands=0
 for pts in cb:
  x,y,z=[sum(p[i] for p in pts)/3 for i in range(3)]
  assert hit(one,x,y) and not hit(film,x,y) and hit(old,x,y),(lab,pts);bands+=1
 # R1 glass and silver individually remain complete editable solids.
 assert solidity(orig)[0]==0 and solidity(silver)[0]==0
 result['ties'][lab]={'source':gn,'sha256':hashlib.sha256((n/'native'/gn).read_bytes()).hexdigest(),'unchanged_front_and_rolled_bevel_triangles':len(orig)-len(ca),'removed_duplicate_caps':len(ca),'intact_rear_silver_face_count':len(cc),'real_annular_light_exit_faces':len(cb),'film_coverage_m2':a_sil,'glass_rear_before_m2':a0,'glass_exposed_rear_m2':ar41,'projected_area_closure_error_m2':abs(a0-ar41-a_sil),'joined_exterior_bad_edges':bad,'joined_exterior_positive_vol_m3':vol,'dropping_exposed_return_control_bad_edges':wrong,'exactly_one_film_sites':good,'reject_old_2film_sites':wrong_fail,'exposed_return_centroid_sites':bands,'glass_depth_m':max(x[2] for tr in glass for x in tr)-min(x[2] for tr in glass for x in tr)}
out.write_text(json.dumps(result,indent=2)+'\n');print('DOVE OPTICAL ACTUAL',[(l,e['exactly_one_film_sites'],e['joined_exterior_bad_edges'],e['projected_area_closure_error_m2']) for l,e in result['ties'].items()])
