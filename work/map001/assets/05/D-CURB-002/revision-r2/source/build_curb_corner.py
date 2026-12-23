"""Original fictional modular curb game art; geometry only, no real-world construction specifications."""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system="METRIC"
def material(name,variant=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True;n=m.node_tree.nodes;links=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0
 for role,socket,space in [('BaseColor','Base Color','sRGB'),('NormalGL','Normal','Non-Color'),('Roughness','Roughness','Non-Color')]:
  t=n.new('ShaderNodeTexImage');t.name=role;path=f'TEX_URB_Concrete_Cast_001_{role}.png' if variant else f'TEX_URB_Curb_Limestone_001_{("Base" if role=="BaseColor" else role)}.png'
  t.image=bpy.data.images.load(str(root/'production/textures'/path));t.image.colorspace_settings.name=space;t.extension='REPEAT'
  if role=='NormalGL':
   nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;links.new(t.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],bs.inputs['Normal'])
  elif role=='BaseColor' and variant:
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.76,.70,.64,1);links.new(t.outputs['Color'],mix.inputs[1]);links.new(mix.outputs[0],bs.inputs['Base Color'])
  else:links.new(t.outputs['Color'],bs.inputs[socket])
 return m
concrete=material('Dressed limestone source face atlas');joint=material('Recessed joint bedding',True)
def col(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c

R=2.;half=.003/1.9;profile=[(0,-.15),(0,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.100),(.182,.100),(.20,.100),(.20,-.15)]
bed=[(0,-.15),(0,0),(.007,0),(.007,.069),(.029,.093),(.20,.093),(.20,-.15)]
def point(d,z,t):
 return (R-(R-d)*math.cos(t),(R-d)*math.sin(t),z)
def curved(name,stations,collection,material,stripe=None):
 vs=[];faces=[];refs=[]
 for t,pr in stations:
  for d,z in pr:vs.append(point(d,z,t));refs.append((d,z,t))
 w=len(stations[0][1]);n=len(stations)
 for j in range(n-1):
  for i in range(w):a=j*w+i;b=j*w+(i+1)%w;faces.append((a,b,b+w,a+w))
 faces.extend([tuple(range(w-1,-1,-1)),tuple(range((n-1)*w,n*w))])
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update();uv=me.uv_layers.new(name='Curved physical metre atlas')
 for f in me.polygons:
  cap=f.index>=len(faces)-2;mid=sum(refs[i][2] for i in f.vertices)/len(f.vertices);localN=Vector((math.cos(mid),-math.sin(mid),0));top=abs(f.normal.z)>=abs(f.normal.dot(localN))
  for li in f.loop_indices:
   i=me.loops[li].vertex_index;d,z,t=refs[i];cross=d if top and not cap else .10+z if z>=0 else .10+z*(.10/.15)
   if stripe is not None:
    u=.15+.8*d if cap else .107300918+(R-d)*(t-stripe*math.pi/8)
    uv.data[li].uv=(max(0,min(1,u)),1-(stripe*256+25+max(0,min(.2,cross))*1024)/1024)
   else:
    v=me.vertices[i].co;uv.data[li].uv=(d/1.4,z/1.4) if cap else ((v.x/1.4,v.y/1.4) if top else ((R-d)*t/1.4,z/1.4))
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);collection.objects.link(o);me.materials.append(material);return o
def chip(t,i):
 # Tiny original deterministic local arris chips only, protected actual sector ends.
 center=(i+.37)*math.pi/8;w=.018;delta=.0028+.0004*i;off=abs(t-center);x=delta*.5*(1+math.cos(math.pi*off/w)) if off<w else 0
 return [(d+x*(1 if j==3 else .6),z-x*(1 if j==3 else .45)) if j in (2,3,4) else (d,z) for j,(d,z) in enumerate(profile)]
def build(name,step):
 c=col(name)
 for i in range(4):
  a=i*math.pi/8+half;b=(i+1)*math.pi/8-half;count=math.ceil(R*(b-a)/step);ts=[a+(b-a)*j/count for j in range(count+1)]
  if step<.05:ts=sorted(set(ts+[(i+.37)*math.pi/8-.018,(i+.37)*math.pi/8,(i+.37)*math.pi/8+.018]))
  curved('Original curved limestone wedge '+str(i),[(t,chip(t,i)) for t in ts],c,concrete,i)
  if i<3:curved('Recessed physical radial joint '+str(i),[(b,bed),((i+1)*math.pi/8+half,bed)],c,joint)
 curved('Canonical start half joint',[(0,bed),(half,bed)],c,joint)
 curved('Canonical end half joint',[(math.pi/2-half,bed),(math.pi/2,bed)],c,joint)
 return c
near=build('LOD0_EDITABLE_NEAR',.025);far=build('LOD1_EDITABLE_FAR',.10)
def proof(c):
 t=0;bad=[];xyz=[]
 for o in c.objects:
  o.data.calc_loop_triangles();t+=len(o.data.loop_triangles);bm=bmesh.new();bm.from_mesh(o.data)
  if any(not e.is_manifold for e in bm.edges) or abs(bm.calc_volume())<1e-10:bad.append(o.name)
  bm.free();xyz.extend(tuple(v.co) for v in o.data.vertices)
 return {'pieces':len(c.objects),'triangles':t,'mesh_failures':bad,'bounds':[[min(x[i] for x in xyz),max(x[i] for x in xyz)] for i in range(3)]}
receipt={'near':proof(near),'far':proof(far),'interface':'Original curved quarter visual road-facing return, R=2m, .20m nominal radial width. Start (0,0), tangent+Y; end (2,2), tangent+X. Grade z−.15..+.10. True radial 6mm median joints, canonical half-joint bed profiles match straight fixture. No real construction claim.','provenance':'Original distinct curved dressed curb with real Poly Haven Medieval Blocks 05 CC0 limestone face-only registered four-strip atlas, approx .977mm/px horizontal source. Source map not a curb scan or measured displacement. Separate K-CONCRETE-001 joint material copied only for detached fixture.'}
for d in [receipt['near'],receipt['far']]:assert not d['mesh_failures']
# Export separate geometry and material roles, batched by one joined mesh per LOD.
for c,file in [(near,'D-CURB-002-Near.glb'),(far,'D-CURB-002-Far.glb')]:
 bpy.ops.object.select_all(action='DESELECT');copies=[]
 for o in c.objects:
  v=o.copy();v.data=o.data.copy();sc.collection.objects.link(v);v.select_set(True);copies.append(v);bpy.context.view_layer.objects.active=v
  mod=v.modifiers.new('Export Triangulation','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=file[:-4]
 bpy.ops.export_scene.gltf(filepath=str(root/'production'/file),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_tangents=True,export_materials="PLACEHOLDER")
 bpy.data.objects.remove(merged,do_unlink=True)
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'D-CURB-002-Editable.blend'))
(root/'evidence'/'mesh-source.json').write_text(json.dumps(receipt,indent=2));print(receipt)
