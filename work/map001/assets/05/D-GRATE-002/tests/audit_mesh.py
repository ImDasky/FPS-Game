"""Native visual mesh diagnostic only; not structural or real equipment analysis."""
from pathlib import Path
import json, collections, hashlib
root=Path(__file__).resolve().parents[1]
p=root/'runtime/native-mesh.json'
data=p.read_bytes();mesh=json.loads(data)
pos=[];lookup={};remap=[]
for v in mesh['p']:
    k=tuple(round(a*1e6) for a in v)
    if k not in lookup: lookup[k]=len(pos);pos.append(tuple(v))
    remap.append(lookup[k])
edges=collections.Counter();directions=collections.Counter();parents=list(range(len(pos)))
def top(i):
    while parents[i]!=i:
        parents[i]=parents[parents[i]];i=parents[i]
    return i
def join(a,b):
    a,b=top(a),top(b)
    if a!=b:parents[b]=a
for i in range(0,len(mesh['idx']),3):
    a,b,c=(remap[j] for j in mesh['idx'][i:i+3])
    for v,w in ((a,b),(b,c),(c,a)):
        k=tuple(sorted((v,w)));edges[k]+=1;directions[k]+=1 if v<w else -1;join(v,w)
report={'asset':'D-GRATE-002','readback_sha256':hashlib.sha256(data).hexdigest(),'physical_face_triangles':len(mesh['idx'])//3,'welded_physical_positions':len(pos),'closed_shells':len({top(i) for i in range(len(pos))}),'edge_counts':dict(collections.Counter(edges.values())),'unbalanced_pairings':sum(v!=0 for v in directions.values()),'scope':'Near visual topology only. Pairwise closures after 1 micrometre positional weld. Designed component overlaps at connections retained; no destruction or equipment claims.'}
report['pass']=report['closed_shells']==23 and set(edges.values())=={2} and report['unbalanced_pairings']==0
(root/'evidence/mesh-topology.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report));raise SystemExit(0 if report['pass'] else 1)
