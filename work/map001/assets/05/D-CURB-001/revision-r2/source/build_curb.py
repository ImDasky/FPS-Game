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
def prism(name,stations,collection,material,stripe=None):
 # closed cross section x,z swept along y; top bevel is actual radius-like polygonal geometry.
 vs=[];uv=[];faces=[]
 for y,profile in stations:
  for x,z in profile:
   vs.append((x,y,z));uv.append((x/1.4,y/1.4))
 w=len(stations[0][1]);s=len(stations)
 for i in range(s-1):
  for j in range(w):faces.append((i*w+j,i*w+(j+1)%w,(i+1)*w+(j+1)%w,(i+1)*w+j))
 faces.append(tuple(range(w-1,-1,-1)));faces.append(tuple(range((s-1)*w,s*w)))
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],faces);me.update();layer=me.uv_layers.new(name='Meter grain')
 # Use x/z cross-section projection for vertical road-facing side to prevent top UV collapse.
 for p in me.polygons:
  for li in p.loop_indices:
   v=me.vertices[me.loops[li].vertex_index].co
   # Use face normal from mesh to choose horizontal longitudinal or vertical longitudinal.
   if stripe is not None:
    # Native UV atlas authored from registered 2m source. Each 1m unit has a different band.
    # Visible cross-face follows source metric ~.977mm/px; hidden underside v compressed only.
    z=v.z
    cross=v.x if abs(p.normal.z)>=abs(p.normal.x) else (.10+z if z>=0 else .10+z*(.10/.15))
    u=v.y-stripe
    if abs(p.normal.y)>max(abs(p.normal.x),abs(p.normal.z)):u=.15+max(0,min(.2,v.x))*.8;cross=.10+z if z>=0 else .10+z*(.10/.15)
    layer.data[li].uv=(max(0,min(1,u)),1-(stripe*256+25+max(0,min(.2,cross))*1024)/1024)
   elif abs(p.normal.y)>max(abs(p.normal.x),abs(p.normal.z)):layer.data[li].uv=(v.x/1.4,v.z/1.4)
   elif abs(p.normal.z)>=abs(p.normal.x):layer.data[li].uv=(v.x/1.4,v.y/1.4)
   else:layer.data[li].uv=(v.z/1.4,v.y/1.4)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);collection.objects.link(o);me.materials.append(material)
 return o
base_profile=[(0,-.15),(0,.066),(.001,.076),(.006,.087),(.015,.095),(.027,.100),(.182,.100),(.20,.100),(.20,-.15)]
def profile(y,block):
 # Canonical untouched module ends; four distinct tiny edge chips at real top/front arrises.
 # Use smooth local profiles, not random noise, and maintain top and sidewalk grade.
 defs=[(.19,.055,.0025),(.67,.042,.0031),(1.34,.048,.0028),(2.57,.064,.0041),(3.22,.042,.0025),(3.74,.06,.0034)]
 d=0
 for center,width,depth in defs:
  if abs(y-center)<width:d+=depth*.5*(1+math.cos(math.pi*(y-center)/width))
 q=[]
 for i,(x,z) in enumerate(base_profile):
  if i in (2,3,4):q.append((x+d*(1 if i==3 else .6),z-d*(1 if i==3 else .45)))
  else:q.append((x,z))
 return q
def build(name,step):
 collection=col(name)
 for i in range(4):
  a=i+.003;b=i+1-.003
  count=math.ceil((b-a)/step);es=[a+(b-a)*j/count for j in range(count+1)]
  prism(f'Solid curb unit {i}',[(y,profile(y,i)) for y in es],collection,concrete,i)
  if i<3:
   # visible physically seated backing at 6mm recessed real joint at top; no sky slit.
   rp=[(0,-.15),(0,0),(.007,0),(.007,.069),(.029,.093),(.20,.093),(.20,-.15)]
   prism(f'Recessed bedding joint {i}',[(i+1-.003,rp),(i+1+.003,rp)],collection,joint)
 # Half-joints on both canonical end interfaces complete a 6mm seated joint when modules meet.
 rp=[(0,-.15),(0,0),(.007,0),(.007,.069),(.029,.093),(.20,.093),(.20,-.15)]
 prism('Recessed start-half joint',[(0,rp),(.003,rp)],collection,joint)
 prism('Recessed end-half joint',[(3.997,rp),(4,rp)],collection,joint)
 return collection
near=build('LOD0_EDITABLE_NEAR',.025);far=build('LOD1_EDITABLE_FAR',.10)
def proof(c):
 t=0;bad=[];xyz=[]
 for o in c.objects:
  o.data.calc_loop_triangles();t+=len(o.data.loop_triangles);bm=bmesh.new();bm.from_mesh(o.data)
  if any(not e.is_manifold for e in bm.edges) or abs(bm.calc_volume())<1e-10:bad.append(o.name)
  bm.free();xyz.extend(tuple(v.co) for v in o.data.vertices)
 return {'pieces':len(c.objects),'triangles':t,'mesh_failures':bad,'bounds':[[min(x[i] for x in xyz),max(x[i] for x in xyz)] for i in range(3)]}
receipt={'near':proof(near),'far':proof(far),'interface':'local x0..0.2m, y0..4m along road, z−.15..+.10m; canonical physically seated half-joint at each end, road-facing x0, receiving sidewalk x.20 and z+.10m diagnostic provisional; origin road grade lower-left.','provenance':'Original dressed curb with real Poly Haven Medieval Blocks 05 CC0 limestone face-only registered four-strip atlas, approx .977mm/px horizontal source. Source map not a curb scan or measured displacement. Separate K-CONCRETE-001 joint material copied only for detached fixture.'}
for d in [receipt['near'],receipt['far']]:assert not d['mesh_failures']
# Export separate geometry and material roles, batched by one joined mesh per LOD.
for c,file in [(near,'D-CURB-001-Near.glb'),(far,'D-CURB-001-Far.glb')]:
 bpy.ops.object.select_all(action='DESELECT');copies=[]
 for o in c.objects:
  v=o.copy();v.data=o.data.copy();sc.collection.objects.link(v);v.select_set(True);copies.append(v);bpy.context.view_layer.objects.active=v
  mod=v.modifiers.new('Export Triangulation','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();merged=bpy.context.object;merged.name=file[:-4]
 bpy.ops.export_scene.gltf(filepath=str(root/'production'/file),export_format='GLB',use_selection=True,export_yup=True,export_normals=True,export_texcoords=True,export_tangents=True,export_materials="PLACEHOLDER")
 bpy.data.objects.remove(merged,do_unlink=True)
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'D-CURB-001-Editable.blend'))
(root/'evidence'/'mesh-source.json').write_text(json.dumps(receipt,indent=2));print(receipt)
