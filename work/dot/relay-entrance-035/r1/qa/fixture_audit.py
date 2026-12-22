
import hashlib
from pathlib import Path
import bpy, sys, math, json
from mathutils import Vector
qa_args=sys.argv[sys.argv.index('--')+1:]; RDIR=Path(qa_args[0]).resolve()
qa_fixture=str(Path(qa_args[1]).resolve()); sys.argv=[sys.argv[0],'--','05']
expected={"Range/botany.py":"663203f05edb543278a01462936ee9bdac49d9a3","Range/build.py":"0de069edf1e854a0bade051ac5555aa42f7190a7","Range/land.py":"ab305f26bc858315e6c11d135eb6182732ce5b0a","Range/walls.py":"e53b7fc10a5d8bac98d9657a3ee67f2ab234b641","Workshop/common.py":"01af34f4255a66930918dc7c0814f540c9f9cb66","Workshop/kit.py":"5ecd3b0623ed744eaf878536ae1688e50edfde71"}
for fn,hsh in expected.items():
 data=(RDIR/fn).read_bytes()
 assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\x00'+data).hexdigest()==hsh, fn
__file__=str(RDIR/'Range/build.py'); src=Path(__file__).read_text()
l=src.index('with bpy.data.libraries.load');r=src.index('catalog={}',l)
src=src[:l]+src[r:]
src=src[:src.index('arrange()\n')]
src=src.replace("def read(k):exec(compile((P/(k+'.py')).read_text(),k,'exec'),globals())", """def read(k):
 d=(P/(k+'.py')).read_text()
 if k=='walls':d=d[:d.index("asset('Shell'")]
 exec(compile(d,k,'exec'),globals())""")
src=src.replace("('botany','land','walls','rooms','landmarks','stage','bays')","('botany','land','walls')")
exec(compile(src,__file__,'exec'),globals())
bpy.context.view_layer.update()
fa=bpy.data.collections['05 Facade • Tie-hole concrete']
rec=bpy.data.objects['05 / Tie-hole concrete.001']
print('QA fixture',len(fa.objects),sum(len(o.data.polygons) for o in fa.objects if o.type=='MESH'),len(rec.data.vertices),len(rec.data.polygons),[m.name for m in rec.data.materials])
assert len(fa.objects)==31 and len(rec.data.vertices)==104 and len(rec.data.polygons)==78

import struct, math, json, hashlib, numpy as np, bmesh
from mathutils.bvhtree import BVHTree
from collections import Counter, deque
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
src0=raw_record(fa)
def camera_test(cam,scene,host):
 from collections import Counter
 deps=bpy.context.evaluated_depsgraph_get();out=Counter();onsurface=0
 for z in (1.112,1.13,1.16,1.18,1.20,1.23,1.248):
  for x in (2.705,2.713,2.721,2.728):
   a=Vector(cam);t=Vector((x,-.1115,z));v=t-a
   hit,p,n,idx,o,m=scene.ray_cast(deps,a,v.normalized(),distance=v.length+.006)
   out[o.name if hit else 'miss']+=1
   onsurface+=int(hit and o.name==host.name and (p-t).length<.001)
 return {'first_hits':dict(out),'reached_original_concrete_within_1mm':onsurface}
viewtest={k:camera_test(p,bpy.context.scene,rec) for k,p in (('archived_detail',(.624,-1.783,1.48)),('entry',(-.49,-8.42,1.63)),('right_context',(3.20,-1.30,1.55)))}
print('QA_CAMERAS',json.dumps(viewtest,sort_keys=True))
fixture=qa_fixture
bpy.ops.wm.open_mainfile(filepath=fixture)
fa=bpy.data.collections['05 Facade • Tie-hole concrete'];h=fa.objects['05 / Tie-hole concrete.001']
cut=h.modifiers['TEST / Local arris cut']
print('QA provenance',json.dumps({'fixture_sha256':hashlib.sha256(Path(fixture).read_bytes()).hexdigest(),'src_count':len(src0),'fixture_count':len(fa.objects),'non_matching_raw_objects':sorted(k for k in (set(src0)|set(raw_record(fa))) if raw_record(fa).get(k)!=src0.get(k))}))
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
B=run(False);C=run(True)
def hit(tree,start,direction,axis):
 p,n,i,d=tree.ray_cast(start,direction,4.0)
 return (float(p[axis])*1000) if p is not None else np.nan
def sample(tree,mode):
 if mode in ('front','back'):
  # Span the whole target panel from both directions. Dense grid on its altered corner.
  loc=[(x+.35,z+.31) for x in range(2668,2738) for z in range(1070,1280)]
  loc += [(x+.19,z+.17) for x in range(1423,2737,23) for z in range(889,1767,19)]
  if mode=='front':
   a=np.array([hit(tree,(x*.001,-.35,z*.001),(0,1,0),1) for x,z in loc])
  else:a=np.array([hit(tree,(x*.001,.45,z*.001),(0,-1,0),1) for x,z in loc])
 else:
  # Observe the right return from the inter-panel gap in isolation, not through its neighbour.
  loc=[(-112+.5*k+.13,z+.23) for k in range(78) for z in range(1070,1280)]
  loc += [(y+.21,z+.17) for y in range(-112,21,4) for z in range(889,1767,23)]
  a=np.array([hit(tree,(2.9,y*.001,z*.001),(-1,0,0),0) for y,z in loc])
 return np.array(loc),a
result={}
for mode in ('front','right','back'):
 ps,xa=sample(B['tree'],mode);_,xb=sample(C['tree'],mode)
 diff=(xb-xa)*(1 if mode=='front' else -1);ok=np.isfinite(diff)
 changed=ok&(abs(diff)>.05)
 in_roi=(ps[:,0]>=2701)&(ps[:,1]>=1107)&(ps[:,1]<=1249) if mode=='front' else ((ps[:,0]<=-92)&(ps[:,1]>=1107)&(ps[:,1]<=1249)) if mode=='right' else np.zeros(len(ps),dtype=bool)
 result[mode]=dict(tested=len(xa),paired_hits=int(ok.sum()),new_misses=int((np.isfinite(xa)&~np.isfinite(xb)).sum()),new_hits=int((~np.isfinite(xa)&np.isfinite(xb)).sum()),min_delta_mm=round(float(np.nanmin(diff)),5),max_delta_mm=round(float(np.nanmax(diff)),5),changed_rays=int(changed.sum()),changed_aabb=np.around([ps[changed].min(axis=0).tolist(),ps[changed].max(axis=0).tolist()],3).tolist() if changed.any() else None,outside_delta_max_mm=round(float(np.nanmax(abs(diff[ok&~in_roi]))),5))
meta={'blender':bpy.app.version_string,'modifier':(cut.type,cut.operation,cut.solver), 'candidate_material':C['surface_mat'],'unchanged_other_components_same_hash':B['other_meshes']==C['other_meshes'],'manifold_bad_edges_base':B['nonmanifold'],'manifold_bad_edges_cut':C['nonmanifold'],'component_counts':(B['components'],C['components']),'target_loss_cm3':round((B['signed_vol']-C['signed_vol'])*1e6,6),'tested_lattice':result,'mesh_vf_raw_evaluated':[(a['verts'],a['faces']) for a in (B,C)]}
print('QA_REREAD',json.dumps(meta,sort_keys=True))

same=raw_record(fa)==src0
assert same and B['components']==C['components']==13 and B['other_meshes']==C['other_meshes']
assert B['nonmanifold']==C['nonmanifold']==0 and C['surface_mat']==['Forge / Cast aggregate']
assert 8<result['front']['max_delta_mm']<25 and 18<result['right']['max_delta_mm']<35 and not result['back']['changed_rays']
assert all(m['new_misses']==m['new_hits']==0 and m['outside_delta_max_mm']<.005 and m['min_delta_mm']>-.005 for m in result.values())
assert viewtest['archived_detail']['reached_original_concrete_within_1mm']==0 and all(viewtest[k]['reached_original_concrete_within_1mm']==28 for k in ['entry','right_context'])
print('Independent local fixture gate PASS. No archive/cooked/gameplay approval.')
