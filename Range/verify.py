"""Read-only tests against reopened files. All ray distances and coordinates in metres."""
import bpy, json, collections
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(__file__).resolve().parent
spec=json.loads((P/'records/assets.json').read_text())
sites=json.loads((P/'records/sites.json').read_text())
assets={c.name:c for c in bpy.data.collections if c.asset_data}
assert len(assets)==150 and set(assets)==set(spec)
assert not bpy.data.libraries
for n,c in assets.items():
 e=spec[n]
 assert len(c.objects)==e['objects']
 assert e['faces']==sum(len(o.data.polygons) for o in c.objects if o.type=='MESH')>0
 assert all(o.data.materials[:] for o in c.objects)
 assert {e['role'],e['site'],'Range'} <= {t.name for t in c.asset_data.tags}
if 'Library' in bpy.data.filepath:
 ids={a.split(':')[2]:a.split(':')[0] for a in (P/'blender_assets.cats.txt').read_text().splitlines() if ':' in a}
 assert len(ids)==15
 for k,c in assets.items():
  assert c.asset_data.catalog_id==ids[spec[k]['role']]
  assert c.preview and tuple(c.preview.image_size)==(192,192), k
 print('PASS: 150 local assets, 15 catalogs, previews and metadata')
else:
 results={}
 assert len(bpy.data.scenes)==10
 for s in bpy.data.scenes:
  code=s.name[:2];site=sites[code]
  bpy.context.window.scene=s;bpy.context.view_layer.update()
  g=bpy.context.evaluated_depsgraph_get()
  assert g.scene.name==s.name
  inst=[o for o in s.objects if o.instance_collection and o.instance_collection.name in assets]
  roles=collections.Counter(spec[o.instance_collection.name]['role'] for o in inst)
  assert len(roles)==11
  assert all(spec[o.instance_collection.name]['code']==code for o in inst)
  assert {o.name[3:] for o in s.objects if o.type=='CAMERA'}=={'Approach','Inside','Detail','Verge'}
  bad=[];floor=[];rays=0
  for x in [-.6,-.4,-.2,0,.2,.4,.6]:
   for z in [.28,.6,1,1.4,1.8,2]:
    rays+=1
    hit,p,_,_,obj,_=s.ray_cast(g,(x,-2.4,z),(0,1,0),distance=site['depth']*.0004+2.4)
    if hit:bad.append([obj.name,tuple(round(v,3) for v in p)])
   for y in [-.327,-.075,.075,.327,1.231]:
    hit,p,*_=s.ray_cast(g,(x,y,1.5),(0,0,-1),distance=2.1)
    floor.append(round(p.z*1000) if hit else -999)
  blocked=s.ray_cast(g,(site['clear']*.0005+.105,-2.4,1),(0,1,0),distance=3.1)[0]
  terrain=next(o.instance_collection for o in inst if spec[o.instance_collection.name]['role']=='Terrain')
  ground=max(terrain.objects,key=lambda o:len(o.data.polygons))
  bvh=BVHTree.FromPolygons([v.co for v in ground.data.vertices],[p.vertices[:] for p in ground.data.polygons],all_triangles=True)
  roots=[]
  for o in inst:
   if spec[o.instance_collection.name]['role'] not in {'Tree','Shrub','Groundcover','Accent','Rock'}:continue
   x,y,z=o.location
   loc=bvh.ray_cast((x,y,25),(0,0,-1))[0]
   assert loc
   roots.append(round((loc.z-z)*1000,2))
  results[code]=dict(site=site['place'],placements=roles,rays=rays,hits=bad,control=blocked,floor_mm=[min(floor),max(floor)],samples=len(floor),roots=len(roots),embed_mm=[min(roots),max(roots)])
  print(code,results[code],flush=True)
 (P/'records/inspection.json').write_text(json.dumps(results,indent=1))
 assert all(not v['hits'] and v['control'] and v['floor_mm'][0]>-140 and v['floor_mm'][1]<50 and v['embed_mm'][0]>0 and v['embed_mm'][1]<=71 for v in results.values())
 print('PASS: 10 scenes')
