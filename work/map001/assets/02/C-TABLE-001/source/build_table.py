"""Original 1.08x.72m breadboard-end game table. Original geometry, CC0 Wood092 face scan; no structural rating."""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
wood=bpy.data.materials.new('Shared metric Wood092 hardwood face, original table grain orientation');wood.use_nodes=True;n=wood.node_tree.nodes;l=wood.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0
for role,target,space in [('Color','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(root/'maps'/f'Wood092_1K-PNG_{role}.png'));t.image.colorspace_settings.name=space
 if role=='NormalGL':m=n.new('ShaderNodeNormalMap');m.inputs['Strength'].default_value=.65;l.new(t.outputs['Color'],m.inputs['Color']);l.new(m.outputs['Normal'],bs.inputs['Normal'])
 else:l.new(t.outputs['Color'],bs.inputs[target])
# Closed rounded rectangle stations: physical eased edges rather than a texture bevel.
def loop(cx,cy,hx,hy,z,rx,ry,n):
 pts=[]
 for k in range(4):
  ang=k*math.pi/2; sx=1 if k in (0,3) else -1; sy=1 if k in (0,1) else -1
  # corner order NE, NW, SW, SE; clockwise parameter from east through north.
  radx=rx[0] if sx<0 else rx[1];rady=ry
  for j in range(n):
   a=ang+j/(n-1)*math.pi/2;pts.append((cx+sx*(hx-radx)+radx*math.cos(a),cy+sy*(hy-rady)+rady*math.sin(a),z))
 return pts
# local UV: v always follows wood's longitudinal visible face grain; plane fallbacks use orthogonal axes.
def piece(c,name,stations,grain,phase,n):
 verts=[];count=4*n
 for st in stations:verts.extend(loop(*st,n))
 fs=[]
 for k in range(len(stations)-1):
  for j in range(count):fs.append((k*count+j,k*count+(j+1)%count,(k+1)*count+(j+1)%count,(k+1)*count+j))
 fs.extend([tuple(range(count-1,-1,-1)),tuple(range((len(stations)-1)*count,len(stations)*count))]);me=bpy.data.meshes.new(name);me.from_pydata(verts,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(wood);uv=me.uv_layers.new(name='Metre grain')
 cen=sum((v.co for v in me.vertices),Vector())/len(me.vertices)
 for f in me.polygons:
  major=max(range(3),key=lambda a:abs(f.normal[a]));g=grain
  # On exposed end faces, use the two real orthogonal dimensions, not stretched/gapped UV.
  if major==g: axes=[i for i in range(3) if i!=g]; u,v=axes
  else: u=next(i for i in range(3) if i not in (major,g));v=g
  for li in f.loop_indices:
   co=me.vertices[me.loops[li].vertex_index].co-cen;uv.data[li].uv=(phase[0]+co[u]/.8,phase[1]+co[v]/.8)
  # Eased radius strip interpolated, top and bottom planes kept flat.
  f.use_smooth=(abs(f.normal.z)<.999 and abs(f.normal.x)<.999 and abs(f.normal.y)<.999)
 return o
# Breadboard tabletop center and two perpendicular grain caps; true .7mm eased seam and outer edge.
def top(c,x0,x1,grain,phase,n,outerleft,outerright):
 cx=(x0+x1)/2;h=(x1-x0)/2;rx=(.008 if outerleft else .001,.008 if outerright else .001)
 st=[]
 for z,d in [(.719,.0015),(.7205,0),(.7425,0),(.745,.0015)]:
  # Narrow true eased edges, separately seated end strips; no visible gap through solid body.
  st.append((cx,0,h-d,.36-d,z,(max(.0002,rx[0]-d*.3),max(.0002,rx[1]-d*.3)),.008-d*.3))
 return piece(c,'Breadboard '+str(x0),st,grain,phase,n)
def build(name,n):
 c=bpy.data.collections.new(name);sc.collection.children.link(c)
 top(c,-.38,.38,0,(.5,.5),n,False,False);top(c,-.54,-.38,1,(.23,.5),n,True,False);top(c,.38,.54,1,(.71,.5),n,False,True)
 for i,x in enumerate([-.48,.48]):
  for j,y in enumerate([-.30,.30]):
   # taper continues upward to actual seat; 3mm solid overlap beneath top.
   st=[(x,y,.015,.014,0,(.002,.002),.002),(x,y,.0165,.0165,.007,(.002,.002),.002),(x,y,.019,.018,.25,(.0025,.0025),.0025),(x,y,.022,.021,.52,(.0025,.0025),.0025),(x,y,.025,.024,.719,(.0025,.0025),.0025),(x,y,.024,.023,.722,(.002,.002),.002)]
   piece(c,f'Tapered seated leg {i}-{j}',st,2,(.10+.19*i+.04*j,.47),n)
 # Under-top lengthwise aprons and end rails. True enclosed pieces; overhang of table top visible.
 for i,y in enumerate([-.30,.30]):
  st=[(0,y,.455,.016,.635,(.005,.005),.002),(0,y,.457,.017,.638,(.004,.004),.002),(0,y,.457,.017,.719,(.004,.004),.002),(0,y,.455,.016,.722,(.004,.004),.002)]
  piece(c,f'Long side apron {i}',st,0,(.21+.24*i,.54),n)
 for i,x in enumerate([-.48,.48]):
  st=[(x,0,.016,.277,.635,(.002,.002),.004),(x,0,.017,.279,.638,(.002,.002),.004),(x,0,.017,.279,.719,(.002,.002),.004),(x,0,.016,.277,.722,(.002,.002),.004)]
  piece(c,f'Cross apron {i}',st,1,(.15+.40*i,.52),n)
 return c
near=build('LOD0_EDITABLE_NEAR',5);far=build('LOD1_EDITABLE_FAR',2)
metrics={}
for c,fn in [(near,'C-TABLE-001-Near.glb'),(far,'C-TABLE-001-Far.glb')]:
 total=0;pieces=[];bpy.ops.object.select_all(action='DESELECT');dup=[]
 for o in c.objects:
  o.data.calc_loop_triangles();total+=len(o.data.loop_triangles);pieces.append({'name':o.name,'tris':len(o.data.loop_triangles)});x=o.copy();x.data=o.data.copy();sc.collection.objects.link(x);x.select_set(True);bpy.context.view_layer.objects.active=x;m=x.modifiers.new('Triangulate for exact export','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=m.name);dup.append(x)
 bpy.context.view_layer.objects.active=dup[0];bpy.ops.object.join();o=bpy.context.object;o.name=fn[:-4];bpy.ops.export_scene.gltf(filepath=str(root/'production'/fn),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True,export_materials='EXPORT');bpy.data.objects.remove(o,do_unlink=True)
 metrics[fn]={'triangles':total,'pieces':pieces}
assert metrics['C-TABLE-001-Near.glb']['triangles']<=4000 and metrics['C-TABLE-001-Far.glb']['triangles']<=1300,metrics
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/C-TABLE-001-Editable.blend'))
(root/'evidence/source-metrics.json').write_text(json.dumps({'dimensions_m':[1.08,.72,.745],'wood':'ambientCG Wood092 CC0, authored .8m scale; identical source face grain, no species assertion; exposed ends use planar orthogonal face crop (not claimed true end-grain scan)','lod':metrics,'scope':'original visual art only; no physical furniture design or actual game receiver'},indent=2));print(metrics)
