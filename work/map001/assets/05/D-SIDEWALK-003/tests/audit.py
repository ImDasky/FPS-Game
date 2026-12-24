from pathlib import Path
import json,collections,hashlib,numpy as np,itertools
r=Path(__file__).resolve().parents[1];data=(r/'receiver/runtime/actual-receiver-mesh.json').read_bytes();d=json.loads(data)
# Original native authored joint prism cells intentionally TOUCH; audit them
# in their separate exact volume domains rather than merging physical shells.
lanes=[(.2,1.0065,[0,1.02,2.42,4]),(1.0135,1.8215,[0,.62,1.92,3.23,4]),(1.8285,2,[0,1,2,3,4])]
boxes=[]
for a,b,arr in lanes:
 for z in arr:boxes.append((np.array([a,-.03,-min(4,z+.0035)]),np.array([b,.092,-max(0,z-.0035)])))
for x in [1.01,1.825]:boxes.append((np.array([x-.0035,-.03,-4]),np.array([x+.0035,.092,0])))
def edges(tris):
 e=collections.Counter();se=collections.Counter();parent={}
 def f(x):
  if x not in parent:parent[x]=x
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for t in tris:
  a,b,c=[tuple(round(v*1e6) for v in p) for p in t]
  for p,q in ((a,b),(b,c),(c,a)):
   k=tuple(sorted([p,q]));e[k]+=1;se[k]+=1 if p<q else -1;parent[f(q)]=f(p)
 return {'shells':len({f(x) for x in parent}),'edge_counts':dict(collections.Counter(e.values())),'unbalanced_direction':sum(x!=0 for x in se.values()),'closed':set(e.values())=={2} and all(x==0 for x in se.values())}
def tris(z):return np.array(z['p'])[np.array(z['ix']).reshape(-1,3)]
out={}
for k in ['candidate','candidate_far']:
 record=[]
 for role,g in enumerate(d[k]):
  t=tris(g)
  if role<2:
   q=edges(t);q['role']=role;q['pass']=q['closed'] and q['shells']==(7 if role==0 else 4);record.append(q);continue
  per=collections.defaultdict(list);unassigned=0
  for cell in t:
   n=-np.cross(cell[1]-cell[0],cell[2]-cell[0]);cen=cell.mean(0)
   eligible=[]
   for i,(lo,hi) in enumerate(boxes):
    if np.all(cell>=lo-.000001) and np.all(cell<=hi+.000001):
     # Actual outward normal separates two coincident faces at joint contacts.
     if np.dot(n,cen-(lo+hi)*.5)>0:eligible.append(i)
   if len(eligible)!=1:unassigned+=1
   else:per[eligible[0]].append(cell)
  rows=[edges(q) for _,q in sorted(per.items())]
  count_vol=0
  for (a,b),(c,d0) in itertools.combinations(boxes,2):
   if np.all(np.minimum(b,d0)-np.maximum(a,c)>1e-6):count_vol+=1
  record.append({'role':2,'all_authored_bed_prisms':len(per),'triangles_per_prism':[len(a) for a in per.values()],'unassigned_triangles':unassigned,'positive_volume_overlap_count':count_vol,'all_separate_bed_prisms_closed':all(x['closed'] and x['shells']==1 for x in rows),'pass':unassigned==0 and len(per)==16 and count_vol==0 and all(x['closed'] and x['shells']==1 for x in rows)})
 out[k]=record
q={'asset':'D-SIDEWALK-003 R2','native_mesh_readback_sha256':hashlib.sha256(data).hexdigest(),'scope':'Visual component topology in original native readback, 1um edge weld. Bedding prisms share intended touching side-face boundaries, assigned individually by exact cell bounds and outward normal; no positive volume overlap.','roles':out,'pass':all(x['pass'] for a in out.values() for x in a)}
(r/'evidence/topology.json').write_text(json.dumps(q,indent=2)+'\n')
print(json.dumps(out));raise SystemExit(0 if q['pass'] else 1)
