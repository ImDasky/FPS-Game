import bpy,hashlib,json,math,collections,sys
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
s=bpy.context.scene;g=bpy.context.evaluated_depsgraph_get()
out={'source':hashlib.file_digest(open(bpy.data.filepath,'rb'),'sha256').hexdigest(),'fans':{},'glass':{}}
for x in (1042,1766,8402,9126):
 samples=[];groups=collections.Counter()
 for i in range(120):
  a=math.tau*(i+.223)/120
  for rad in range(91,257,7):
   p=Vector((x+rad*math.cos(a),3460+rad*math.sin(a),5500))*.001
   hit,q,n,k,o,_=s.ray_cast(g,p,Vector((0,0,-1)),distance=.9)
   if not hit:groups['missing']+=1;continue
   depth=5261-q.z*1000
   if not o.name.startswith('Forge / Axial'):groups['obstruction']+=1;continue
   samples.append(depth);groups['guard' if depth<0 else 'rotor' if depth<90 else 'support' if depth<250 else 'exchanger']+=1
 out['fans'][x]=dict(hits=groups,lowest_mm=round(max(samples),2))
for prefix in ('Upper pane','Dispatch pane'):
 objects=[o for o in s.objects if o.name.startswith(prefix)]
 for o in objects:
  m=o.data.materials[0]
  assert 'construction' in m
  types={n.type for n in m.node_tree.nodes}
  assert 'EMISSION' not in types and {'FRESNEL','BSDF_TRANSPARENT','BSDF_GLOSSY'}<=types,types
 out['glass'][prefix]=len(objects)
print(out,flush=True)
(P/'records/physical.json').write_text(json.dumps(out,indent=1))
for v in out['fans'].values():
 assert min(v['hits'][k] for k in ['guard','rotor','exchanger'])>0 and v['lowest_mm']>=300
 assert 'missing' not in v['hits'] and 'obstruction' not in v['hits']
assert sum(out['glass'].values())==140
# Rotate neither the world nor a reflection mask. Isolate the reflected component by switching off its closure.
s.render.use_persistent_data=True;s.render.resolution_percentage=100;s.render.resolution_x=800;s.render.resolution_y=500
s.cycles.samples=10;s.cycles.use_denoising=True;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
for state in ('lit','muted'):
 if state=='muted':
  for m in bpy.data.materials:
   if 'construction' in m:
    for n in m.node_tree.nodes:
     if n.type=='BSDF_GLOSSY':n.inputs['Color'].default_value=(0,0,0,1)
 for camera in ('lateral','ribbon'):
  s.camera=s.objects['Mill view / '+camera]
  s.render.filepath=str(P/'plates'/(camera+'-'+state+'.png'));bpy.ops.render.render(write_still=True)
