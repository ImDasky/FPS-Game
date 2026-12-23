"""Original fictional streetscape decorative prop; no real-world barrier/anchor engineering."""
from pathlib import Path
import bpy,bmesh,math,json,hashlib
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
def mat(name,c,r,m=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m;return a
coat=mat('Authored charcoal matte visual coating, not protective rating',(.052,.060,.064,1),.66)
trim=mat('Original muted decorative machined trim',(.29,.31,.32,1),.49,1)
con=mat('Concrete040 CC0 actual calibrated scans 1.4m x 1.4m',(.31,.29,.26,1),.84)
n,l=con.node_tree.nodes,con.node_tree.links;b=n['Principled BSDF']
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 i=n.new('ShaderNodeTexImage');i.image=bpy.data.images.load(str(p/'maps'/f'TEX_URB_Concrete_Cast_001_{role}.png'));i.image.colorspace_settings.name=space
 if role=='NormalGL':a=n.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=.75;l.new(i.outputs['Color'],a.inputs['Color']);l.new(a.outputs['Normal'],b.inputs[target])
 else:l.new(i.outputs['Color'],b.inputs[target])
def spin(collection,name,profile,N,material,annulus=False):
 vs=[];fs=[];k=len(profile)
 for r,z in profile:
  for i in range(N):
   a=2*math.pi*i/N;vs.append((r*math.cos(a),r*math.sin(a),z))
 for j in range(k if annulus else k-1):
  q=(j+1)%k
  for i in range(N):u=(i+1)%N;fs.append((j*N+i,j*N+u,q*N+u,q*N+i))
 if not annulus:fs.extend([tuple(range(N-1,-1,-1)),tuple(range((k-1)*N,k*N))])
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(x.is_manifold for x in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(name,me);collection.objects.link(o);me.materials.append(material);uv=me.uv_layers.new(name='physical visual metre UV');arc=[0.]
 for a,b in zip(profile,profile[1:]):arc.append(arc[-1]+math.hypot(a[0]-b[0],a[1]-b[1]))
 for f in me.polygons:
  indices=[me.loops[v].vertex_index for v in f.loop_indices];rings=[i//N for i in indices];az=[i%N for i in indices];wrap=max(az)-min(az)>N/2;flat=len(set(rings))==1 or abs(f.normal.z)>.83
  # Ring side chart preserves circumference and meridian pitch; radial top uses metre-planar chart.
  r_ref=sum(profile[j][0] for j in set(rings))/len(set(rings))
  for li,vi in zip(f.loop_indices,indices):
   v=me.vertices[vi].co;j=vi//N;i=vi%N
   if flat:uv.data[li].uv=(.55+v.x/1.4,.62+v.y/1.4)
   else:
    s=(i+(N if wrap and i==0 else 0))/N*2*math.pi*r_ref;uv.data[li].uv=(.1+s/1.4,.82+arc[j]/1.4)
  f.use_smooth=not flat
 return o
def build(name,N,far=False):
 c=bpy.data.collections.new(name);sc.collection.children.link(c)
 spin(c,'Body visual charcoal sleeve',[(.055,.041),(.057,.043),(.057,.883),(.055,.885)] if not far else [(.057,.041),(.057,.883),(.055,.885)],N,coat)
 spin(c,'Independent eased crown cap',[(.055,.884),(.057,.886),(.0565,.894),(.052,.899),(.014,.900)] if not far else [(.055,.884),(.057,.886),(.052,.899),(.014,.900)],N,coat)
 spin(c,'Discrete low contrast decorative band',[(.056,.863),(.058,.863),(.059,.864),(.059,.869),(.058,.870),(.056,.870)] if not far else [(.056,.863),(.059,.863),(.059,.870),(.056,.870)],N,trim,True)
 spin(c,'Independent visual lower ferrule',[(.054,.016),(.074,.016),(.074,.029),(.060,.053),(.058,.058),(.054,.058)] if not far else [(.054,.016),(.074,.016),(.074,.029),(.058,.058),(.054,.058)],N,coat,True)
 spin(c,'Grounded decorative cast concrete donut',[(.071,0),(.106,0),(.110,.004),(.110,.014),(.106,.018),(.071,.018)] if not far else [(.071,0),(.106,0),(.110,.004),(.110,.014),(.106,.018),(.071,.018)],N,con,True)
 return c
near=build('LOD0 editable original',36);far=build('LOD1 editable original',16,True);metrics={}
for c,tag in [(near,'Near'),(far,'Far')]:
 bpy.ops.object.select_all(action='DESELECT');obs=[];tri=0
 for o in c.objects:
  o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles);d=o.copy();d.data=o.data.copy();sc.collection.objects.link(d);d.select_set(True);bpy.context.view_layer.objects.active=d;mo=d.modifiers.new('Export triangulation','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mo.name);obs.append(d)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name='B-BOLLARD-001-'+tag;bpy.ops.export_scene.gltf(filepath=str(p/'production'/('B-BOLLARD-001-'+tag+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_normals=True,export_texcoords=True,export_tangents=True,export_materials='EXPORT');bpy.data.objects.remove(o,do_unlink=True)
 metrics[tag]={'triangles':tri,'pieces':len(c.objects),'bounds':[[min(o.bound_box[i][j] for o in c.objects for i in range(8)),max(o.bound_box[i][j] for o in c.objects for i in range(8))] for j in range(3)]}
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/B-BOLLARD-001-Editable.blend'))
(p/'evidence/source-metrics.json').write_text(json.dumps({'scope':'original fictional visual prop, no real barrier or installation performance; closed authored profiles, deliberate hidden seats','metrics':metrics,'source_maps':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in (p/'maps').glob('*.png')},'seat':'metal ferrule lowest .016, cast seat upper .018; base grade0; cap overlaps body by 1mm','shared_material':'ambientCG Concrete040 CC0 Surface Photogrammetry, 1.40m x 1.40m, paint and decorative trim original authored values; AO source preserved not bound in GLB'},indent=2));print(metrics)
