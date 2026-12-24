from pathlib import Path
import json,hashlib,collections,struct
r=Path(__file__).resolve().parents[1];data=(r/'host/runtime/native-meshes.json').read_bytes();d=json.loads(data);out={}
for lod,groups in d.items():
 rows=[]
 for role,z in enumerate(groups):
  ed=collections.Counter();se=collections.Counter();pr={};coords={};faces=[]
  def root(a):
   if a not in pr:pr[a]=a
   while pr[a]!=a:pr[a]=pr[pr[a]];a=pr[a]
   return a
  for j in range(0,len(z['ix']),3):
   original=[z['p'][w] for w in z['ix'][j:j+3]];p=[tuple(round(q*1e6) for q in q0) for q0 in original];faces.append((p,original))
   for a,b in zip(p,original):coords[a]=b
   for x,y in [(p[0],p[1]),(p[1],p[2]),(p[2],p[0])]:
    a=tuple(sorted([x,y]));ed[a]+=1;se[a]+=1 if x<y else -1;pr[root(y)]=root(x)
  volumes=collections.defaultdict(float)
  for p,ori in faces:
   a,b,c=ori;dot=a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0])
   volumes[root(p[0])]-=dot/6
  q={'role':role,'shell_count':len({root(x) for x in pr}),'paired_edges':dict(collections.Counter(ed.values())),'unbalanced_direction':sum(v!=0 for v in se.values()),'outward_positive_volume_per_component':[v for v in volumes.values()]}
  q['pass']=q['shell_count']==(8 if role==0 else 6) and set(ed.values())=={2} and q['unbalanced_direction']==0 and min(volumes.values())>0;rows.append(q)
 out[lod]=rows
q={'asset':'D-RAIL-002 R2 decorative border','native_array_sha256':hashlib.sha256(data).hexdigest(),'scope':'Near/far stone and bed visual geometry after 1µm position weld, exact native meshes; designed seated contact faces between independent components. No structural physics or safety engineering.','native_roles':out,'pass':all(x['pass'] for i in out.values() for x in i)}
(r/'evidence/topology.json').write_text(json.dumps(q,indent=2)+'\n');print({k:[(x['shell_count'],x['paired_edges'],x['unbalanced_direction'],x['pass']) for x in v] for k,v in out.items()});raise SystemExit(not q['pass'])
