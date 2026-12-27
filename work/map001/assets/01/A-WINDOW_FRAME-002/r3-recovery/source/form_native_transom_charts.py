"""Produce a compact true native secondary UV transfer. Recover actual forming outline from the middle cross-cut
of the saved OBJ so rounded/rebated areas do not become generic rect charts. External native mesh construction
contains no baked/rewritten physical mesh: the authored OBJ remains the only incoming polygon source."""
from pathlib import Path
import hashlib,sys,json,collections,math
src,nat,rec=map(Path,sys.argv[1:4]);base='res://assets/map001/architecture/A-WINDOW_FRAME-002/';out={}
(nat/'retained_transom_uv2.gd').write_bytes((src/'retained_transom_uv2.gd').read_bytes());scene=nat/'PF_URB_Splayed_Hopper_Window_002.tscn';sc=scene.read_text()
for far in (False,True):
 s=('_LOD1' if far else '')+'_002';nm='SM_URB_SouterCopedOpenTransom'+s;f=nat/(nm+'.obj');v=[];ii=[]
 for l in f.open():
  if l.startswith('v '):v.append(tuple(map(float,l[2:].split())))
  elif l.startswith('f '):ii.append(tuple(int(x.split('/')[0])-1 for x in l[2:].split()))
 at={i:p for i,p in enumerate(v) if abs(p[0]-.8)<.0000006}
 edges=set()
 for tr in ii:
  for a,b in zip(tr,tr[1:]+tr[:1]):
   if a in at and b in at:edges.add(tuple(sorted((a,b))))
 adj=collections.defaultdict(set)
 for a,b in edges:adj[a].add(b);adj[b].add(a)
 assert set(adj)==set(at) and all(len(q)==2 for q in adj.values())
 start=min(at,key=lambda i:(at[i][2],at[i][1]));P=[start];old=None;cur=start
 while len(P)<=len(at):
  nxt=min(q for q in adj[cur] if q!=old)
  if nxt==start:break
  P.append(nxt);old,cur=cur,nxt
 assert len(P)==len(at) and len(set(P))==len(at)
 pts=[v[i][1:] for i in P];area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(pts,pts[1:]+pts[:1]))
 if area<0:pts=[pts[0]]+pts[:0:-1]
 st=nat/(nm+'.obj.import');o=st.read_text().replace('generate_lightmap_uv2=true','generate_lightmap_uv2=false');st.write_text(o)
 resource=nm+'Charted.tres'
 (nat/resource).write_text('[gd_resource type="PrimitiveMesh" load_steps=3 format=3]\n[ext_resource type="Script" path="'+base+'retained_transom_uv2.gd" id="chart"]\n[ext_resource type="Mesh" path="'+base+nm+'.obj" id="unchanged"]\n[resource]\nscript = ExtResource("chart")\ninput_mesh = ExtResource("unchanged")\nlightmap_size_hint = Vector2i(512,128)\nprofile_m = PackedVector2Array('+','.join(('%.7f'%x).rstrip('0').rstrip('.') for a in pts for x in a)+')\n')
 # Replace display reference only, not the ordinary OBJ source registered in the companion resource.
 sc=sc.replace('"'+base+nm+'.obj"','"'+base+resource+'"')
 out['Far' if far else 'Near']={'actual_decoded_center_boundary_points':len(pts),'actual_developed_profile_m':sum(math.dist(a,b) for a,b in zip(pts,pts[1:]+pts[:1])),'physical_faces_in_unchanged_OBJ':len(ii),'physical_source_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'atlas_hint_px':[512,128],'chart_count':3,'atlas_density_px_m':360.}
scene.write_text(sc);rec.write_text(json.dumps({'asset':'A-WINDOW_FRAME-002 new R3','source':'unchanged actual measured centre ring and original native array: authored physical UV2 only. 3 real charts, no indirect-light bake claimed.','tiers':out},indent=2)+'\n')
