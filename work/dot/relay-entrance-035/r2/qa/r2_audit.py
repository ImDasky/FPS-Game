"""Independent R2 locality challenge: actual reopened evaluated source-derived R1 vs R2 vs uncut control.
No files edited or saved. Usage: blender -b --disable-autoexec -P r2_audit.py -- R1.blend R2.blend
"""
import numpy as np, json, hashlib, sys
from pathlib import Path
from mathutils.bvhtree import BVHTree
from collections import Counter
import bpy
def raw_record(col):
 def rec(o):
  rr=[[round(t,7) for row in o.matrix_world for t in row],[m.name if m else None for m in o.data.materials]]
  if o.type=='MESH':
   rr.extend([[tuple(round(q,7) for q in v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]])
  elif o.type=='FONT':
   rr+= [o.data.body, o.data.align_x, o.data.align_y, o.data.size, o.data.extrude]
  rr += [[(m.type,round(m.width,6),m.segments) for m in o.modifiers if m.type=='BEVEL']]
  return hashlib.sha256(json.dumps(rr,separators=(',',':')).encode()).hexdigest()
 return {o.name:rec(o) for o in col.objects}

def run(enabled):
 cut.show_viewport=enabled;bpy.context.view_layer.update()
 g=bpy.context.evaluated_depsgraph_get()
 obj=h.evaluated_get(g); me=obj.to_mesh()
 pts=[v.co.copy() for v in me.vertices]; fs=[tuple(f.vertices) for f in me.polygons]
 mat={me.materials[f.material_index].name for f in me.polygons}
 adj=[set() for _ in pts]
 for e in me.edges:
  a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 visit=set();components=[]
 for ii in range(len(pts)):
  if ii in visit:continue
  stack=[ii];visit.add(ii);cc=set([ii])
  while stack:
   i=stack.pop()
   for j in adj[i].difference(visit):
    visit.add(j);cc.add(j);stack.append(j)
  components.append(cc)
 others=[];target=None;nonman=0;fullvol=0;volumes={}
 for cc in components:
  ordered=sorted(cc);arr=[pts[v] for v in ordered]
  faces=[f for f in fs if f[0] in cc]
  bounds=np.array([list(v) for v in arr]);mins=bounds.min(axis=0);maxs=bounds.max(axis=0)
  key=tuple(int(round(x*1e5)) for x in [*mins,*maxs])
  rem={v:k for k,v in enumerate(ordered)};local=[tuple(rem[i] for i in f) for f in faces]
  # Canonical poly mesh digest ignores global vertex order and winding but not actual geometry or altered triangulation.
  vp=[tuple(int(round(float(q)*1e6)) for q in p) for p in arr]
  fh=hashlib.sha256(repr(sorted(tuple(sorted(vp[k] for k in face)) for face in local)).encode()).hexdigest()
  edge=Counter(tuple(sorted((f[i],f[(i+1)%len(f)]))) for f in local for i in range(len(f)))
  nonman+=sum(v!=2 for v in edge.values())
  vol=0.0; aa=np.array([list(v) for v in arr],dtype=np.float64);aa-=aa.mean(axis=0)
  for face in local:
   a=aa[face[0]]
   for j in range(1,len(face)-1):vol+=float(np.dot(a,np.cross(aa[face[j]],aa[face[j+1]])))/6
  fullvol+=vol;volumes[key]=vol
  if abs(mins[0]-1.423)<.001 and abs(maxs[0]-2.737)<.001 and abs(mins[2]-.8885)<.001 and abs(maxs[2]-1.7665)<.001:
   assert target is None
   target=(BVHTree.FromPolygons(arr,local,all_triangles=False),vol)
  else:others.append((key,fh))
 assert target, [tuple(pts[next(iter(c))]) for c in components]
 bvh,vol=target
 obj.to_mesh_clear()
 return dict(tree=bvh, components=len(components), other_meshes=sorted(others), surface_mat=sorted(mat),nonmanifold=nonman, signed_vol=vol, fullvol=fullvol,verts=len(pts),faces=len(fs))

def opened(path):
 global h,cut
 bpy.ops.wm.open_mainfile(filepath=str(path))
 fa=bpy.data.collections['05 Facade • Tie-hole concrete']
 h=fa.objects['05 / Tie-hole concrete.001']
 cuts=[m for m in h.modifiers if m.type=='BOOLEAN']
 assert len(cuts)==1;cut=cuts[0]
 assert cut.operation=='DIFFERENCE' and cut.solver=='EXACT'
 b=run(False);s=run(True)
 return hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),raw_record(fa),b,s
r1,r2=[Path(x) for x in sys.argv[sys.argv.index('--')+1:]]
id1,raw1,b1,v1=opened(r1);id2,raw2,b2,v2=opened(r2)
def sample(tree,mode):
 zs=sorted(set([z+.171 for z in np.arange(1080,1271,.5)]+[1144,1144.75,1144.9,1144.99,1145.,1145.01,1145.1,1145.25,1145.5,1205.5,1205.75,1205.9,1205.99,1206.,1206.01,1206.1,1206.25,1207.]))
 us=np.arange(2688.21,2736.8,.375) if mode in ('front','back') else np.arange(-111.43,-76,.25)
 xy=[];values=[]
 for z in zs:
  for u in us:
   xy.append((u,z))
   a=(u*.001,-.4,z*.001) if mode=='front' else (u*.001,.45,z*.001) if mode=='back' else (2.92,u*.001,z*.001)
   d=(0,1,0) if mode=='front' else (0,-1,0) if mode=='back' else (-1,0,0)
   p=tree.ray_cast(a,d,4)[0]
   values.append(float(p[1 if mode in ('front','back') else 0])*1000 if p is not None else float('nan'))
 return np.array(xy),np.array(values)
stats={}
for mode in ('front','right','back'):
 xy,ori=sample(b1['tree'],mode);_,base=sample(v1['tree'],mode);_,cand=sample(v2['tree'],mode)
 good=np.isfinite(base)&np.isfinite(cand)&np.isfinite(ori)
 if mode=='right':base=-base;cand=-cand;ori=-ori
 delta=cand-base;dmin=-.005;tol=.05
 outside=(xy[:,1]<1145.)|(xy[:,1]>1206.)
 guard=((abs(xy[:,1]-1145.)<1)|(abs(xy[:,1]-1206.)<1))&outside
 # Fixed baseline and new losses are directed to solid interior.
 s={'samples':len(xy),'paired_finite':int(good.sum()),'old_or_new_hits_changed':int((np.isfinite(base)^np.isfinite(cand)).sum()),
 'changed_inside_half_tenth_mm':int((good&~outside&(abs(delta)>tol)).sum()),
 'changed_outside_half_tenth_mm':int((good&outside&(abs(delta)>tol)).sum()),
 'max_abs_outside_mm':round(float(np.max(abs(delta[good&outside]))),6),
 'max_abs_just_outside_end_stations_mm':round(float(np.max(abs(delta[good&guard]))),6),
 'old_flat_new_over_tenth_mm':int(np.sum(good&(abs(base-ori)<.005)&(abs(cand-ori)>.1))),
 'r1_retreat_max_mm':round(float(np.max((base-ori)[good])),6),'r2_retreat_max_mm':round(float(np.max((cand-ori)[good])),6),
 'r2_minus_r1_delta_mm':np.around([np.min(delta[good]),np.max(delta[good])],6).tolist()}
 ok=good&(abs(delta)>tol);s['significant_change_range_z_mm']=np.around([np.min(xy[ok,1]),np.max(xy[ok,1])],4).tolist() if np.any(ok) else None;stats[mode]=s
meta={'blender':bpy.app.version_string,'R1':id1,'R2':id2,'original_inputs_equal':raw1==raw2,'protected_raw_objects':len(raw1),'material_unchanged':v2['surface_mat']==v1['surface_mat'],
 'unchanged_sibling_component_count':len(v2['other_meshes']),'untouched_mesh_signatures_equal':v2['other_meshes']==v1['other_meshes'],
 'component_counts':[v1['components'],v2['components']],'non_manifold_edges':[v1['nonmanifold'],v2['nonmanifold']],
 'total_removed_cm3_R1_R2':[round((b1['signed_vol']-v1['signed_vol'])*1e6,6),round((b2['signed_vol']-v2['signed_vol'])*1e6,6)],
 'ray_comparison':stats}
print('R2_LOCALITY_QA',json.dumps(meta,sort_keys=True),flush=True)
assert id1!=id2 and raw1==raw2 and len(raw1)==31
assert v1['other_meshes']==v2['other_meshes'] and len(v2['other_meshes'])==12
assert v1['components']==v2['components']==13 and v1['nonmanifold']==v2['nonmanifold']==0 and v1['surface_mat']==v2['surface_mat']==['Forge / Cast aggregate']
assert all(s['old_or_new_hits_changed']==0 and s['max_abs_outside_mm']<.005 and s['max_abs_just_outside_end_stations_mm']<.005 for s in stats.values())
assert stats['front']['changed_inside_half_tenth_mm']>20 and stats['back']['changed_inside_half_tenth_mm']==0
print('Independent R1/R2 section locality gate PASS; no automatic visual judgement.')
