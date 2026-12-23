"""Original modular game sidewalk; 2m pocket includes .2m separate curb. Geometry and materials only."""
from pathlib import Path
import bpy,bmesh,math,numpy as np,json
root=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
def material(name,joint=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0
 position=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=1/1.4;l.new(position.outputs['Position'],scale.inputs[0])
 for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
  t=n.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(root/'production/textures'/f'TEX_URB_Concrete_Cast_001_{role}.png'));t.image.colorspace_settings.name=space;l.new(scale.outputs['Vector'],t.inputs['Vector']);t.extension='REPEAT'
  if role=='NormalGL':
   nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
  elif role=='BaseColor' and joint:
   mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(.72,.70,.65,1);l.new(t.outputs['Color'],mix.inputs[1]);l.new(mix.outputs[0],bs.inputs['Base Color'])
  else:l.new(t.outputs['Color'],bs.inputs[target])
 return m
mat=material('Concrete040 shared candidate');jointmat=material('Recessed slab bedding',True)
def col(name):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
def create(name,vs,fs,collection,material):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();uv=m.uv_layers.new(name='metric local UV witness')
 for p in m.polygons:
  for li in p.loop_indices:
   v=m.vertices[m.loops[li].vertex_index].co
   if abs(p.normal.z)>=max(abs(p.normal.x),abs(p.normal.y)):uv.data[li].uv=(v.x/1.4,v.y/1.4)
   elif abs(p.normal.x)>=abs(p.normal.y):uv.data[li].uv=(v.z/1.4,v.y/1.4)
   else:uv.data[li].uv=(v.x/1.4,v.z/1.4)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 o=bpy.data.objects.new(name,m);collection.objects.link(o);m.materials.append(material)
 return o
def top(x,y,a,b,slot):
 # Canonical .10 transverse grade; actual softened slab edge and low shallow interior settlement.
 # Control heights are artist-authored in millimetres, not a civil standard.
 dx=min(x-.2,2-x);dy=min(y-a,b-y)
 fade=min(1,max(0,dx/.17))*min(1,max(0,dy/.18));fade=fade*fade*(3-2*fade)
 z=.100-.0016*(1-min(1,dy/.008)) # real joint shoulder bevel, not painted line
 center=(a+b)/2
 settle=-.0014*math.exp(-((x-(.78+.37*slot))/.50)**2-((y-center)/.60)**2)
 crown=.0008*math.sin((x-.2)/1.8*math.pi)
 z+=fade*(settle+crown)
 # isolated edge chip in this actual panel only, shallow and asymmetrical; no random full-field noise.
 if slot==0:chip=.0022*math.exp(-((x-1.42)/.025)**2-((y-b)/.012)**2)
 else:chip=.0019*math.exp(-((x-.47)/.032)**2-((y-a)/.015)**2)
 return z-chip
def slab(name,a,b,slot,step,c):
 # Include high-resolution narrow joint shoulder rings identically at both LODs.
 xs=sorted(set([.2,2.0]+[float(f) for f in np.linspace(.2,2,round(1.8/step)+1)]))
 ys=sorted(set([a,a+.004,a+.008,b-.008,b-.004,b]+[float(f) for f in np.linspace(a,b,max(2,round((b-a)/step))+1)]))
 w=len(xs);n=len(ys);v=[(x,y,top(x,y,a,b,slot)) for y in ys for x in xs];f=[(j*w+i,j*w+i+1,(j+1)*w+i+1,(j+1)*w+i) for j in range(n-1) for i in range(w-1)]
 perimeter=[i for i in range(w)]+[j*w+w-1 for j in range(1,n)]+[(n-1)*w+i for i in range(w-2,-1,-1)]+[j*w for j in range(n-2,0,-1)]
 bot=[]
 for j in perimeter:
  x,y,z=v[j];bot.append(len(v));v.append((x,y,-.03))
 for i,j in enumerate(perimeter):
  h=(i+1)%len(perimeter);f.append((j,perimeter[h],bot[h],bot[i]))
 f.append(tuple(reversed(bot)))
 return create(name,v,f,c,mat)
def box(name,a,b,c):
 # recessed bedding strip closes every deliberate 7mm seam without sky gaps.
 v=[(.2,a,-.03),(2,a,-.03),(2,b,-.03),(.2,b,-.03),(.2,a,.092),(2,a,.092),(2,b,.092),(.2,b,.092)]
 f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return create(name,v,f,c,jointmat)
def build(name,step):
 c=col(name);slab('Panel 1',.0035,1.9965,0,step,c);slab('Panel 2',2.0035,3.9965,1,step,c)
 for n,a,b in [('Start seated joint',0,.0035),('Center seated joint',1.9965,2.0035),('End seated joint',3.9965,4)]:box(n,a,b,c)
 return c
near=build('LOD0_EDITABLE_NEAR',.08);far=build('LOD1_EDITABLE_FAR',.16)
def metrics(c):
 tri=0;bad=[];xyz=[]
 for o in c.objects:
  o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles);bm=bmesh.new();bm.from_mesh(o.data)
  if any(not e.is_manifold for e in bm.edges) or abs(bm.calc_volume())<1e-10:bad.append(o.name)
  bm.free();xyz.extend(tuple(v.co) for v in o.data.vertices)
 return {'pieces':len(c.objects),'triangles':tri,'closed_failures':bad,'bounds':[[min(v[i] for v in xyz),max(v[i] for v in xyz)] for i in range(3)]}
receipt={'near':metrics(near),'far':metrics(far),'interface':'actual 1.8m slab strip x=.2..2m in 2m sidewalk pocket; separate .2m curb x0..0.2; y0..4m; provisional grade z=.1 top, z−.03 bottom; two actual panels and filled half-joints at ends, 7mm middle joint. Source geometry metric, real vertical collision proxy separate.','materials':'Reuse verified CC0 Concrete040 candidate, no added material count. Separate tinted bedding. Texture normal on macro mesh, no fake physical microgeometry across entire panel.'}
assert not receipt['near']['closed_failures'] and not receipt['far']['closed_failures']
for c,name in [(near,'D-SIDEWALK-001-Near.glb'),(far,'D-SIDEWALK-001-Far.glb')]:
 bpy.ops.object.select_all(action='DESELECT');copies=[]
 for o in c.objects:
  v=o.copy();v.data=o.data.copy();sc.collection.objects.link(v);v.select_set(True);copies.append(v);bpy.context.view_layer.objects.active=v
  m=v.modifiers.new('Export triangles','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=m.name)
 bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();o=bpy.context.object;o.name=name[:-4]
 bpy.ops.export_scene.gltf(filepath=str(root/'production'/name),export_format='GLB',export_materials='PLACEHOLDER',use_selection=True,export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True)
 bpy.data.objects.remove(o,do_unlink=True)
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'D-SIDEWALK-001-Editable.blend'))
(root/'evidence'/'mesh-source.json').write_text(json.dumps(receipt,indent=2));print(receipt)
