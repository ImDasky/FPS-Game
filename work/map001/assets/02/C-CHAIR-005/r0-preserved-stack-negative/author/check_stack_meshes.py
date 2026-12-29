"""Exact Blender BVH triangle-triangle intersections between all 21 named components in different REAL exported native chairs, at intended and deliberately wrong nested transforms. No BBox-only acceptance; bounding volumes merely reject impossible tests. Report disjoint desired stacking-pad contacts separately; not a certification of loaded furniture mechanics."""
from pathlib import Path
import json,sys
from mathutils.bvhtree import BVHTree
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]);dest=r/'proof'
def read(lv):
 objs=[]
 for p in sorted((r/'production/Map001/Props/C-CHAIR-005/meshes').glob('*_'+lv+'.obj')):
  vv=[];parts=[];f=None
  for line in p.read_text().splitlines():
   if line.startswith('v '):vv.append(Vector([float(x)for x in line.split()[1:4]]))
   elif line.startswith('g '):f=[];parts.append((line[2:],f))
   elif line.startswith('f '):f.append([int(j.split('/')[0])-1 for j in line.split()[1:]])
  for name,ff in parts:
   ids=sorted(set(i for f in ff for i in f));ix={v:i for i,v in enumerate(ids)};vs=[vv[i]for i in ids];fs=[tuple(ix[i]for i in f)for f in ff];objs.append((name,vs,fs))
 return objs
def build(so,d):
 t=Vector(d);ans=[]
 for n,vs,fs in so:
  verts=[v+t for v in vs];mins=[min(v1[k]for v1 in verts)for k in range(3)];maxs=[max(v1[k]for v1 in verts)for k in range(3)];ans.append((n,BVHTree.FromPolygons(verts,fs,all_triangles=True),mins,maxs))
 return ans
def pair(lo,upper):
 a=[];cm=[]
 for n,b,aa,bb in lo:
  for m,c,cc,dd in upper:
   if any(bb[i]<cc[i]or dd[i]<aa[i]for i in range(3)):continue
   z=b.overlap(c)
   if z:
    item={'bottom':n,'upper':m,'triangle_intersection_pairs':len(z)}
    if 'ply_wrap' in n and 'stacking_button' in m:cm.append(item)
    else:a.append(item)
 return {'unintended_pairs':a,'purposeful_contact_pairs':cm}
results={}
for lv in ['Near','Far']:
 so=read(lv);lo=build(so,(0,0,0));vals={}
 for k,d in [('correct_first',(0,.054,-.044)),('correct_second',(0,.108,-.088)),('correct_third',(0,.162,-.132)),('incorrect_no_forward_offset',(0,.054,0)),('incorrect_no_rise',(0,0,-.044))]:vals[k]=pair(lo,build(so,d))
 print('STACK',lv,[(k,len(v['unintended_pairs']),sum(z['triangle_intersection_pairs']for z in v['unintended_pairs']),len(v['purposeful_contact_pairs']))for k,v in vals.items()],flush=True);results[lv]=vals
(dest/'interchair-true-triangle-tests.json').write_text(json.dumps({'asset':'C-CHAIR-005','scope':'Actual native mesh data, distinct translation for four physically nested chairs; two deliberately incorrect rotations/offsets controls. No externally applied forces/game networking or furniture design verification.','tests':results},indent=2)+'\n')
