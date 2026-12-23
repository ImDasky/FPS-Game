"""Original contemporary plaza game bench, actual slats and curved supports, not structural furniture design."""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
def mat(name,c,r,metal=0):m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=metal;return m
wood=mat('Exact calibrated CC0 Wooden Planks face crop, provisional shared source',(.32,.24,.16,1),.68);n=wood.node_tree.nodes;l=wood.node_tree.links;bs=n['Principled BSDF']
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/'maps'/f'TEX_URB_Wood_Utility_001_{role}.png'));t.image.colorspace_settings.name=space
 if role=='NormalGL':nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
 else:l.new(t.outputs['Color'],bs.inputs[target])
paint=mat('Original charcoal matte coated visual steel, not a scan or alloy specification',(.058,.066,.070,1),.72);fast=mat('Original small unpainted metal witness heads',(.38,.40,.40,1),.47,1)
def mesh(c,name,vs,fs,m,uvfn):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(me);bm.free();me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);uv=me.uv_layers.new(name='Measured metre UV')
 for face in me.polygons:
  for li in face.loop_indices:
   co=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=uvfn(co,face.normal)
 return o
def rr(hx,hy,r,n):
 out=[]
 for k in range(4):
  sx=1 if k in [0,3] else -1;sy=1 if k in [0,1] else -1
  for j in range(n):
   a=k*math.pi/2+j/(n-1)*math.pi/2;out.append((sx*(hx-r)+r*math.cos(a),sy*(hy-r)+r*math.sin(a)))
 return out
def slab(c,name,center,along,cross,N,height,width,thick,srcrow,srcspan):
 center=Vector(center);u=Vector(along).normalized();v=Vector(cross).normalized();a=u.cross(v).normalized();count=N*4;vs=[];fs=[]
 # .002 visual bevel, physical thickness, rounded corners.
 for z,cut in [(-thick/2,.002),(-thick/2+.002,0),(thick/2-.002,0),(thick/2,.002)]:
  for x,y in rr(width/2-cut,height/2-cut,max(.001,.003-cut*.5),N):vs.append(center+u*x+v*y+a*z)
 for k in range(3):
  for i in range(count):j=(i+1)%count;fs.append((k*count+i,k*count+j,(k+1)*count+j,(k+1)*count+i))
 fs.extend([tuple(range(count-1,-1,-1)),tuple(range(3*count,4*count))])
 def uv(co,normal):
  d=co-center;x=d.dot(u);y=d.dot(v);z=d.dot(a)
  if abs(normal.dot(a))>.65:return ( (120+(x+width/2)/width*1803)/2048, 1-(srcrow+(y+height/2)/height*srcspan)/2048 )
  # Actual end/side crop of same authored board, orthogonal projection (not claimed scanned end grain).
  if abs(normal.dot(u))>.65:return ((160+y/2*2048)/2048,1-(srcrow+srcspan/2+z/2*2048)/2048)
  return ((120+(x+width/2)/width*1803)/2048,1-(srcrow+srcspan/2+z/2*2048)/2048)
 return mesh(c,name,vs,fs,wood,uv)
def strip(c,name,x,path,halfwidth=.0275,halfthick=.004):
 vs=[];fs=[]
 for i,(y,z) in enumerate(path):
  a=Vector(path[max(0,i-1)]);b=Vector(path[min(len(path)-1,i+1)]);t=(b-a).normalized();ny,nz=-t.y,t.x
  vs.extend([(x+sx*halfwidth,y+sy*halfthick*ny,z+sy*halfthick*nz) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 # Real visual terminal seats: level ONLY the two continuous frame caps into pads.
 if name.startswith('Bent continuous side frame'):
  for vi in [0,1,2,3,len(vs)-4,len(vs)-3,len(vs)-2,len(vs)-1]:
   x0,y0,_=vs[vi];vs[vi]=(x0,y0,.007)
 for k in range(len(path)-1):
  for j in range(4):h=(j+1)%4;fs.append((4*k+j,4*k+h,4*(k+1)+h,4*(k+1)+j))
 fs.extend([(3,2,1,0),tuple(range(len(vs)-4,len(vs)))])
 def uv(co,n):q=sorted(range(3),key=lambda i:abs(n[i]))[:2];return co[q[0]],co[q[1]]
 return mesh(c,name,vs,fs,paint,uv)
def block(c,name,center,size):
 x,y,z=center;a,b,h=[v/2 for v in size];vs=[(x+sx*a,y+sy*b,z+sz*h) for sz in [-1,1] for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]];fs=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
 return mesh(c,name,vs,fs,paint,lambda v,n:(v.x,v.y) if abs(n.z)>.5 else (v.x if abs(n.y)>.5 else v.y,v.z))
def fastener(c,name,center,axis,segments):
 center=Vector(center);n=Vector(axis).normalized();u=Vector((1,0,0));v=n.cross(u).normalized();verts=[];faces=[]
 for radius,h in [(.0049,0),(.005,.0007),(.0033,.0018)]:
  for i in range(segments):a=2*math.pi*i/segments;verts.append(center+u*radius*math.cos(a)+v*radius*math.sin(a)+n*h)
 for k in range(2):
  for i in range(segments):j=(i+1)%segments;faces.append((k*segments+i,k*segments+j,(k+1)*segments+j,(k+1)*segments+i))
 faces.extend([tuple(range(segments-1,-1,-1)),tuple(range(2*segments,3*segments))]);return mesh(c,name,verts,faces,fast,lambda co,nn:((co-center).dot(u)*8+.5,(co-center).dot(v)*8+.5) if abs(nn.dot(n))>.5 else ((co-center).dot(u)*8+.5,(co-center).dot(n)*8+.5))
def build(name,n,seg):
 c=bpy.data.collections.new(name);sc.collection.children.link(c);slope=-.017/.36
 for i,(y,row) in enumerate(zip([-.25,-.16,-.07,.02,.11],[183,300,458,714,876])):
  top=.455+slope*(y+.25);cross=Vector((0,1,slope)).normalized();axis=Vector((1,0,0)).cross(cross)
  slab(c,'Seat slat '+str(i),(0,y,top-.016),(1,0,0),cross,n,.080,1.760,.032,row,82)
  for x in [-.66,.66]:fastener(c,'Seat dome'+str(i)+str(x),(x,y,top-.0002),axis,seg)
 v=Vector((0,math.sin(math.radians(19)),math.cos(math.radians(19))));front=Vector((1,0,0)).cross(v)
 for i,(y,z,row) in enumerate(zip([.198,.231,.264],[.598,.691,.784],[1250,1378,1792])):
  slab(c,'Back slat '+str(i),(0,y,z),(1,0,0),v,n,.085,1.760,.024,row,88)
  for x in [-.66,.66]:fastener(c,'Back dome'+str(i)+str(x),Vector((x,y,z))+front*.0118,front,seg)
 for x in [-.66,.66]:
  # One actual continuous visual side strip with rounded path stations, front/rear foot.
  path=[(-.285,.008),(-.277,.075),(-.264,.29),(-.28,.392),(-.291,.414),(-.28,.421),(-.25,.421),(-.16,.417),(-.07,.413),(.02,.409),(.11,.404),(.155,.402),(.184,.390),(.215,.34),(.245,.10),(.261,.008)]
  strip(c,'Bent continuous side frame'+str(x),x,path);strip(c,'Inclined back rest'+str(x),x,[(.13,.404),(.17,.47),(.212,.592),(.245,.685),(.278,.778),(.291,.821)])
  for y in [-.285,.261]:block(c,'seated foot pad'+str(x)+str(y),(x,y,.004),(.095,.10,.008))
 return c
near=build('LOD0_EDITABLE_NEAR',4,12);far=build('LOD1_EDITABLE_FAR',2,6);metric={}
for c,f in [(near,'B-BENCH-001-Near.glb'),(far,'B-BENCH-001-Far.glb')]:
 bpy.ops.object.select_all(action='DESELECT');duplicates=[];total=0
 for o in c.objects:
  o.data.calc_loop_triangles();total+=len(o.data.loop_triangles);d=o.copy();d.data=o.data.copy();sc.collection.objects.link(d);d.select_set(True);bpy.context.view_layer.objects.active=d;mo=d.modifiers.new('Triangulate','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mo.name);duplicates.append(d)
 bpy.context.view_layer.objects.active=duplicates[0];bpy.ops.object.join();o=bpy.context.object;o.name=f[:-4];bpy.ops.export_scene.gltf(filepath=str(p/'production'/f),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_normals=True,export_texcoords=True,export_tangents=True,export_materials='EXPORT');bpy.data.objects.remove(o,do_unlink=True);metric[f]={'triangles':total,'editable_pieces':len(c.objects)}
assert metric['B-BENCH-001-Near.glb']['triangles']<=6500 and metric['B-BENCH-001-Far.glb']['triangles']<=2200
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/B-BENCH-001-Editable.blend'));(p/'evidence/source-metrics.json').write_text(json.dumps({'scope':'original public plaza game prop art, no real furniture engineering; physical slats/steel bands and true source scale, provisional Wooded Planks source not accepted material claim','native_grain_source':'Poly Haven wooden_planks CC0 2m, actual distinct interior crop rows 183,300,458,714,876,1250,1378,1792, runtime highbyte source; painted steel original authored','metrics':metric},indent=2));print(metric)
