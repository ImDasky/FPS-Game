import bpy,hashlib,json
from pathlib import Path
p=Path(bpy.data.filepath)
with p.open("rb") as f: assert hashlib.file_digest(f,"sha256").hexdigest()=="4744651b2e198ac81400397f34c4008f8a046754f32261aa839246c7261f805e"
C=bpy.data.collections["05 Facade • Tie-hole concrete"]
rows=[]
for o in C.objects:
 if o.type!="MESH":continue
 m=o.data; idss=set(range(len(m.vertices))); edges=[[] for _ in m.vertices]
 for e in m.edges:
  a,b=e.vertices;edges[a].append(b);edges[b].append(a)
 while idss:
  seed=min(idss);Q=[seed];hit={seed};idss.remove(seed)
  while Q:
   for j in edges[Q.pop()]:
    if j in idss:idss.remove(j);hit.add(j);Q.append(j)
  cs=[tuple(m.vertices[i].co) for i in hit]
  lo=[round(min(v[a]*1000 for v in cs),2) for a in range(3)]
  hi=[round(max(v[a]*1000 for v in cs),2) for a in range(3)]
  if lo[0]>4450 or hi[0]<2590 or lo[2]>1530 or hi[2]<1350:continue
  rows.append({"object":o.name,"material":o.data.materials[0].name,"vertex_ids":sorted(hit),
   "bounds_mm":[lo,hi],"modifiers":[{"type":q.type,"width_mm":q.width*1000,"segments":q.segments} for q in o.modifiers]})
print("G59_SECTION_SOURCE="+json.dumps(rows))
