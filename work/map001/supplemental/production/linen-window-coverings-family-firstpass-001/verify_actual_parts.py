"""Actual written original OBJ part meshes: closed-component source BVH and
declared structural contact pairs. No visuals. For contacts use source BVH overlap
plus surface distance sampled at actual authored vertices, not AABB-only."""
import bpy,json,pathlib,time
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=pathlib.Path(__file__).resolve().parent;j=json.load(open(p/'source-geometry-checks.json'));t=time.monotonic()
def load(file):
 v=[];groups={}
 for line in file.read_text().splitlines():
  x=line.split()
  if not x:continue
  if x[0]=='v':v.append(Vector(tuple(map(float,x[1:]))))
  elif line.startswith('# component: '):g=line[13:];groups[g]=[]
  elif x[0]=='f':groups[g].append(tuple(int(q.split('/')[0])-1 for q in x[1:]))
 out={}
 for g,f in groups.items():
  indices=sorted(set(i for r in f for i in r));lookup={x:i for i,x in enumerate(indices)};a=[v[i] for i in indices];b=[tuple(lookup[i] for i in fr) for fr in f];out[g]=(a,b,BVHTree.FromPolygons(a,b,all_triangles=True,epsilon=0.0))
 return out
topo=[];joins=[]
for aid,pr in j['profiles'].items():
 for lod in ['Near','Far']:
  allparts={}
  for r in j['results']:
   if r['asset_id']==aid and r['lod']==lod:allparts.update(load(p/'host'/r['file']))
  for key,(v,f,tree) in allparts.items():
   bad=sorted(set(tuple(sorted((a,b))) for a,b in tree.overlap(tree) if a!=b and not set(f[a])&set(f[b])))
   topo.append({'asset_id':aid,'lod':lod,'component':key,'actual_triangles':len(f),'nonadjacent_self_BVH_overlap_pairs':len(bad),'example':bad[:3]})
  for a,b in pr['joins']:
   av,af,at=allparts[a];bv,bf,bt=allparts[b];cross=at.overlap(bt)
   distances=[]
   for mesh,tree in [(av,bt),(bv,at)]:
    for q in mesh:
     loc,n,idx,d=tree.find_nearest(q)
     if loc is not None:distances.append(d)
   d=min(distances) if distances else None
   joins.append({'asset_id':aid,'lod':lod,'parts':[a,b],'actual_triangle_overlap_pair_count':len(cross),'actual_sampled_vertex_to_surface_min_m':d,'contact':bool(cross) or (d is not None and d<=.0002)})
(p/'actual-source-parts-proof.json').write_text(json.dumps({'engine':bpy.app.version_string,'scope':'Actual OBJ part-specific editable source self-overlap and source sampled mating geometry/intersections. Deliberate hidden local joins only, no render, no structural strength or final approval.','components':topo,'joins':joins},indent=2)+'\n')
print('ACTUAL PARTS',len(topo),'fail',sum(x['nonadjacent_self_BVH_overlap_pairs']>0 for x in topo),'JOINS',len(joins),'fail',sum(not x['contact'] for x in joins),'elapsed',time.monotonic()-t)
for q in topo:
 if q['nonadjacent_self_BVH_overlap_pairs']:print('BAD SELF',q)
for q in joins:
 if not q['contact']:print('BAD JOIN',q)

assert all(x['nonadjacent_self_BVH_overlap_pairs']==0 for x in topo) and all(x['contact'] for x in joins), 'Actual source part or contact failed'
