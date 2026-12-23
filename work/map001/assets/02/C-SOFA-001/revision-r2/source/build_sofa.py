"""Original fictional residential loveseat game prop, not a real furniture load/engineering design."""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC'
def mat(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=0;return m
cloth=mat('Exact CC0 Poly Haven Wool Herringbone fabric',(.37,.34,.31,1),.861);wood=mat('CC0 Wood092 wooden visible feet',(.32,.24,.15,1),.65)
for m,files,strength in [(cloth,{'BaseColor':'TEX_URB_Wool_Herringbone_001_BaseColor.png','Roughness':'TEX_URB_Wool_Herringbone_001_Roughness.png','NormalGL':'TEX_URB_Wool_Herringbone_001_NormalGL.png'},.7),(wood,{'BaseColor':'Wood092_1K-PNG_Color.png','Roughness':'Wood092_1K-PNG_Roughness.png','NormalGL':'Wood092_1K-PNG_NormalGL.png'},.65)]:
 n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF']
 for role,file in files.items():
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/'maps'/file));t.image.colorspace_settings.name='sRGB' if role=='BaseColor' else 'Non-Color';t.extension='REPEAT'
  if role=='NormalGL':nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=strength;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],b.inputs['Normal'])
  else:l.new(t.outputs['Color'],b.inputs['Base Color' if role=='BaseColor' else 'Roughness'])
PX=.2700788548673393;PY=.2757000029087067
def rr(hx,hy,r,N):
 r=min(r,hx*.8,hy*.8);out=[]
 for k in range(4):
  sx=1 if k in [0,3] else -1;sy=1 if k in [0,1] else -1
  for j in range(N):
   a=k*math.pi/2+j/(N-1)*math.pi/2;out.append((sx*(hx-r)+r*math.cos(a),sy*(hy-r)+r*math.sin(a)))
 return out
def put(c,name,verts,faces,m,fn,smooth=True,uvloopfn=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0;bm.to_mesh(me);bm.free();me.update();o=bpy.data.objects.new(name,me);c.objects.link(o);me.materials.append(m);uv=me.uv_layers.new(name='physical per-piece sewn chart')
 for f in me.polygons:
  for li in f.loop_indices:
   vi=me.loops[li].vertex_index;v=me.vertices[vi].co;uv.data[li].uv=uvloopfn(vi,list(f.vertices)) if uvloopfn else fn(v,f.normal)
  f.use_smooth=smooth
 return o
def make_loft(c,name,center,profile,N,phase,back=False):
 # Each independent padded solid has actual rounded edge and broad sewn crown. Coordinates in local profile plane.
 C=Vector(center);verts=[];faces=[];rings=[];count=4*N
 def world(x,y,h):
  return C+Vector((x,h+.17*y,y)) if back else C+Vector((x,y,h))
 for h,hx,hy,r,bulge in profile:
  ring=[]
  for x,y in rr(hx,hy,r,N):
   # broad controlled crown at physical sewn edges (no randomized noise)
   z=h+bulge*((x/hx)**2-(y/hy)**2)*.25;v=world(x,y,z);verts.append(v);ring.append(v)
  rings.append(ring)
 for k in range(len(profile)-1):
  for i in range(count):j=(i+1)%count;faces.append((k*count+i,k*count+j,(k+1)*count+j,(k+1)*count+i))
 faces.extend([tuple(range(count-1,-1,-1)),tuple(range((len(profile)-1)*count,len(profile)*count))])
 def uv(v,n):
  q=v-C
  if back:
   if abs(n.z)>max(abs(n.x),abs(n.y)):return(q.x/PX+phase[0],(q.y-.17*q.z)/PY+phase[1])
   if abs(n.y)>.6:return(q.x/PX+phase[0],q.z/PY+phase[1])
   return((q.y-.17*q.z if abs(n.x)>.6 else q.x)/PX+phase[0],q.z/PY+phase[1])
  if abs(n.z)>.56:return(q.x/PX+phase[0],q.y/PY+phase[1])
  return((q.y if abs(n.x)>abs(n.y) else q.x)/PX+phase[0],q.z/PY+phase[1])
 ob=put(c,name,verts,faces,cloth,uv)
 return ob,rings
def piping(c,name,rings,index,N):
 # Actual seam roll following rounded profile; separate small sewn wool tube near shoulder.
 ring=rings[index];center=sum(ring,Vector())/len(ring);verts=[];faces=[];K=5 if N>=5 else 3;count=len(ring)
 for i,x in enumerate(ring):
  tang=(ring[(i+1)%count]-ring[(i-1)%count]).normalized();out=(x-center).normalized();out=(out-tang*out.dot(tang)).normalized();cross=tang.cross(out).normalized();x=x-out*.0008
  for j in range(K):a=2*math.pi*j/K;verts.append(x+.0017*(math.cos(a)*out+math.sin(a)*cross))
 for i in range(count):
  ni=(i+1)%count
  for j in range(K):nj=(j+1)%K;faces.append((i*K+j,ni*K+j,ni*K+nj,i*K+nj))
 arcs=[0.]
 for i in range(1,count):arcs.append(arcs[-1]+(ring[i]-ring[i-1]).length)
 total=arcs[-1]+(ring[0]-ring[-1]).length
 def chart(vi,face):
  i,j=divmod(vi,K);ii=[v//K for v in face];jj=[v%K for v in face]
  u=arcs[i]+(total if i==0 and 0 in ii and count-1 in ii else 0.)
  v=(j+(K if j==0 and 0 in jj and K-1 in jj else 0))/K*2*math.pi*.0017
  return(u/PX,v/PY)
 return put(c,name,verts,faces,cloth,lambda v,n:(0,0),uvloopfn=chart)
def foot(c,x,y,N):
 verts=[];faces=[]
 for z,hx,hy,r in [(0,.025,.023,.004),(.005,.029,.027,.004),(.116,.042,.037,.006),(.122,.039,.034,.005)]:
  for u,v in rr(hx,hy,r,N):verts.append((x+u,y+v,z))
 n=4*N
 for k in range(3):
  for i in range(n):j=(i+1)%n;faces.append((k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i))
 faces.extend([tuple(range(n-1,-1,-1)),tuple(range(3*n,4*n))]);return put(c,'Tapered wood foot '+str(x)+str(y),verts,faces,wood,lambda v,n:((v.y-y)/.8,v.z/.8) if abs(n.x)>abs(n.y) and abs(n.z)<.7 else ((v.x-x)/.8,v.z/.8 if abs(n.z)<.7 else (v.y-y)/.8),False)
def build(name,N):
 c=bpy.data.collections.new(name);sc.collection.children.link(c)
 make_loft(c,'Continuous upholstered lower base', (0,0,0),[(.115,.760,.370,.050,0),(.128,.790,.400,.054,0),(.160,.800,.420,.054,0),(.278,.795,.414,.053,0),(.308,.777,.392,.05,0),(.315,.761,.378,.048,0)],N,(.20,.40))
 for i,x in enumerate([-.3245,.3245]):
  seat,rs=make_loft(c,'Independent padded seat '+str(i),(x,-.0825,0),[(.311,.2915,.258,.038,0),(.326,.3005,.268,.041,0),(.344,.3155,.2825,.044,0),(.403,.3155,.2825,.045,.004),(.423,.3095,.2765,.043,.003),(.437,.2965,.2635,.039,.002),(.443,.2835,.2495,.034,0),(.447,.2435,.2065,.025,0)],N,(.13+i*.37,.28+i*.23));piping(c,'Seat sewn piping '+str(i),rs,4,N)
 # Solid backing and shaped arms provide support, separate sewn geometry.
 shell,_=make_loft(c,'Continuous supporting upholstered back shell',(0,0,0),[(.305,.639,.055,.024,0),(.432,.650,.070,.025,0),(.560,.660,.074,.026,0),(.750,.651,.073,.025,0),(.798,.624,.051,.02,0),(.810,.606,.035,.018,0)],N,(.31,.19))
 # Shift backing layer to rear and lean; keep max y=.42.
 for v in shell.data.vertices:v.co.y+=.295+.12*(v.co.z-.305)
 for i,x in enumerate([-.3245,.3245]):
  back,rs=make_loft(c,'Independent leaned padded back '+str(i),(x,.208,.605),[(-.085,.277,.151,.032,0),(-.072,.299,.165,.04,0),(-.045,.3155,.173,.043,0),(.034,.3155,.173,.043,0),(.065,.301,.163,.038,.002),(.076,.277,.147,.03,0)],N,(.25+i*.42,.52+i*.17),True);piping(c,'Back sewn piping '+str(i),rs,2,N)
 for i,x in enumerate([-.725,.725]):
  make_loft(c,'Independent softly shaped arm '+str(i),(x,-.01,0),[(.115,.067,.342,.035,0),(.135,.079,.365,.043,0),(.310,.085,.380,.044,0),(.560,.085,.375,.043,.006),(.610,.079,.357,.04,.003),(.627,.067,.334,.035,0),(.632,.043,.300,.02,0)],N,(.12+i*.33,.06+i*.38))
 for x in [-.66,.66]:
  for y in [-.29,.29]:foot(c,x,y,max(3,N//2))
 return c
near=build('LOD0 editable original',6);far=build('LOD1 editable original',3);metrics={}
for c,tag in [(near,'Near'),(far,'Far')]:
 bpy.ops.object.select_all(action='DESELECT');obs=[];tri=0;mins=[1e9]*3;maxs=[-1e9]*3
 for o in c.objects:
  o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
  for v in o.data.vertices:
   for j in range(3):mins[j]=min(mins[j],v.co[j]);maxs[j]=max(maxs[j],v.co[j])
  d=o.copy();d.data=o.data.copy();sc.collection.objects.link(d);d.select_set(True);bpy.context.view_layer.objects.active=d;mo=d.modifiers.new('Export tri','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mo.name);obs.append(d)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=bpy.context.object;o.name='C-SOFA-001-'+tag;bpy.ops.export_scene.gltf(filepath=str(p/'production'/('C-SOFA-001-'+tag+'.glb')),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_normals=True,export_texcoords=True,export_tangents=True,export_materials='EXPORT');bpy.data.objects.remove(o,do_unlink=True)
 metrics[tag]={'triangles':tri,'pieces':len(c.objects),'bounds':[mins,maxs]}
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/C-SOFA-001-Editable.blend'))
(p/'evidence/source-metrics.json').write_text(json.dumps({'scope':'original fictional contemporary small residential loveseat game prop, no real physical furniture design claim','metrics':metrics,'source':'actual licensed Poly Haven herringbone rectangular metric .270078854867×.275700002909m source, runtime high-byte; Wood092 CC0 visible feet','construction':'real stuffed silhouette, independent cushioned seats, leaned backs, separate arms and piping, four seated feet; sewn charts / source macro texture not actual deformable fabric mechanics'},indent=2));print(metrics)
