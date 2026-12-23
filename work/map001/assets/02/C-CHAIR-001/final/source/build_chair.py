"""C-CHAIR-001 original wooden side chair. Blender Z up, metres; Godot +Y/-Z after glTF."""
from pathlib import Path
import math,json,hashlib,bpy,bmesh
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
wood=bpy.data.materials.new('MAT_URB_Chair_Hardwood');wood.use_nodes=True;wood.use_backface_culling=True
n=wood.node_tree.nodes;l=wood.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0;bs.inputs['Roughness'].default_value=.47
for role,socket,space in [('Color','Base Color','sRGB'),('NormalGL','Normal','Non-Color'),('Roughness','Roughness','Non-Color')]:
 t=n.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(root/'maps'/f'Wood092_1K-PNG_{role}.png'));t.image.colorspace_settings.name=space
 if role=='NormalGL':
  nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
 else:l.new(t.outputs['Color'],bs.inputs[socket])
# Each piece uses real metric grain directed along its construction axis with distinct source phase.
def signedpow(v,p):return math.copysign(abs(v)**p,v)
def create(name,verts,faces,uvs,col):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update();obj=bpy.data.objects.new(name,m);col.objects.link(obj);m.materials.append(wood)
 uv=m.uv_layers.new(name='Metric wood grain')
 # UV set per loop before recalc. Side seam wrapping through U uses explicit endpoints below.
 for f in m.polygons:
  f.use_smooth=True
  for li in f.loop_indices:
   uv.data[li].uv=uvs[m.loops[li].vertex_index]
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 m.update()
 return obj
def loft(name,stations,count,col,phase):
 # station (x,y,z,cross-halfwidth,cross-halfdepth), rounded square loft.
 ps=[Vector(s[:3]) for s in stations]
 lens=[0.]
 for a,b in zip(ps[:-1],ps[1:]):lens.append(lens[-1]+(b-a).length)
 verts=[];uv=[];faces=[]
 for i,(s,p) in enumerate(zip(stations,ps)):
  axis=(ps[min(i+1,len(ps)-1)]-ps[max(i-1,0)]).normalized()
  ref=Vector((1,0,0)) if abs(axis.x)<.8 else Vector((0,0,1))
  e1=(ref-axis*ref.dot(axis)).normalized();e2=axis.cross(e1).normalized()
  for j in range(count):
   a=2*math.pi*j/count;v=p+e1*(s[3]*signedpow(math.cos(a),.55))+e2*(s[4]*signedpow(math.sin(a),.55));verts.append(v)
   circumference=math.pi*2*math.sqrt((s[3]**2+s[4]**2)/2)
   uv.append((phase[0]+j/count*circumference/.8,phase[1]+lens[i]/.8))
 for i in range(len(ps)-1):
  for j in range(count):faces.append((i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j))
 faces.extend([tuple(range(count-1,-1,-1)),tuple(range((len(ps)-1)*count,len(ps)*count))])
 obj=create(name,verts,faces,uv,col)
 # Correct grain seam UV (last side face) and separately planar caps; no UV collapse.
 lay=obj.data.uv_layers.active
 for p in obj.data.polygons:
  if len(p.vertices)==count:
   cen=sum((obj.data.vertices[i].co for i in p.vertices),Vector())/count
   p.use_smooth=False
   for ii,li in enumerate(p.loop_indices):
    j=p.vertices[ii]%count
    lay.data[li].uv=(phase[0]+.055+math.cos(2*math.pi*j/count)*.026,phase[1]+.035+math.sin(2*math.pi*j/count)*.026)
  elif any(i%count==0 for i in p.vertices) and any(i%count==count-1 for i in p.vertices):
   for li in p.loop_indices:
    vi=obj.data.loops[li].vertex_index
    if vi%count==0:
     s=stations[vi//count];circ=math.pi*2*math.sqrt((s[3]**2+s[4]**2)/2)
     lay.data[li].uv.x=phase[0]+circ/.8
 return obj
def seat(col,count,radial):
 # Closed contoured saddle: .44 by .436, 9 mm dish, 29 mm solid body;
 # rounded periphery built as actual profile rings, not only shader.
 # Parametric top rings, rolled outer edge stations, bottom rings
 q=[]
 for i in range(radial+1):
  r=.002+(0.958-.002)*i/radial
  q.append((r,.446+.010*(r**1.7)))
 q += [(1.0,.452), (1.006,.446), (1.0,.439),(.968,.431),(.92,.428)]
 for i in range(radial-1,-1,-1):
  r=.002+(.92-.002)*i/radial
  q.append((r,.425+.003*r))
 vs=[];uv=[];fs=[]
 for r,z in q:
  for j in range(count):
   a=2*math.pi*j/count
   x=.218*r*signedpow(math.cos(a),.56)
   y=.215*r*signedpow(math.sin(a),.56)-.015
   # slightly narrowed rear contour, gentle front sagittal relief
   x*=1-.07*max(0,math.sin(a))*r
   zz=z+.002*(1-r)*math.sin(a)
   vs.append((x,y,zz));uv.append((.21+x/.8,.45+y/.8))
 for i in range(len(q)-1):
  for j in range(count):fs.append((i*count+j,i*count+(j+1)%count,(i+1)*count+(j+1)%count,(i+1)*count+j))
 fs.extend([tuple(range(count-1,-1,-1)),tuple(range((len(q)-1)*count,len(q)*count))])
 obj=create('Sculpted solid saddle seat',vs,fs,uv,col)
 return obj
def generate(name,nc,seat_segments,rings):
 col=bpy.data.collections.new(name);sc.collection.children.link(col)
 for side in (-1,1):
  i=0 if side<0 else 1
  # Rear stiles continuous from feet through seat frame to back: curved lean, tapered cross-section.
  f=[(.194*side,-.205,.000,.015,.014),(.194*side,-.205,.009,.016,.015),(.184*side,-.185,.18,.0175,.0165),(.166*side,-.158,.391,.021,.020),(.163*side,-.154,.432,.021,.020),(.163*side,-.154,.439,.019,.019)]
  r=[(.184*side,.218,.000,.016,.014),(.184*side,.218,.009,.017,.015),(.177*side,.19,.20,.018,.017),(.168*side,.156,.414,.022,.022),(.172*side,.168,.486,.022,.021),(.177*side,.192,.63,.019,.018),(.186*side,.23,.804,.019,.017),(.185*side,.231,.837,.0175,.016),(.184*side,.230,.847,.014,.013)]
  loft('Front tapered leg '+str(i),f,nc,col,(.05+.27*i,.02))
  loft('Rear continuous curved stile '+str(i),r,nc,col,(.15+.23*i,.11))
  # Fitted front-to-rear apron and under-seat stretcher, rounded upper/lower eased arrises.
  loft('Side apron '+str(i),[(.165*side,-.154,.411,.014,.033),(.166*side,-.138,.409,.016,.028),(.167*side,.142,.405,.015,.025),(.168*side,.159,.409,.014,.032)],nc,col,(.43+.13*i,.22))
  loft('Lower side stretcher '+str(i),[(.184*side,-.185,.205,.013,.012),(.181*side,-.17,.203,.014,.012),(.177*side,.173,.206,.014,.012),(.177*side,.19,.206,.013,.012)],nc,col,(.29+.09*i,.35))
 # Closed full-span front/back aprons. Ends intersect tenon zones rather than float or overhang.
 for name,y,z,phase in [('Shaped front apron',-.154,.406,.12),('Rear connecting apron',.156,.407,.36),('Cross stretcher',.005,.202,.53)]:
  dim=.031 if 'apron' in name else .014
  mid=[(-.07,y,z-.004,dim*.88,.013),(.07,y,z-.004,dim*.88,.013)] if nc>6 else [(0,y,z-.004,dim*.88,.013)]
  loft(name,[(-.166,y,z,dim,.014),(-.143,y,z,dim*.93,.015)]+mid+[(.143,y,z,dim*.93,.015),(.166,y,z,dim,.014)],nc,col,(phase,.27))
 # Sculpted top rail bends back gently, mortise ends support it in the continuous stiles.
 loft('Curved back crest rail',[(-.185,.227,.811,.026,.014),(-.171,.221,.811,.032,.016),(-.10,.204,.817,.034,.016),(0,.194,.819,.034,.016),(.10,.204,.817,.034,.016),(.171,.221,.811,.032,.016),(.185,.227,.811,.026,.014)],nc,col,(.07,.38))
 loft('Fitted lower back rail',[(-.176,.190,.615,.016,.013),(-.15,.183,.615,.018,.014),(0,.166,.611,.018,.014),(.15,.183,.615,.018,.014),(.176,.190,.615,.016,.013)],nc,col,(.51,.25))
 for j,x in enumerate([-.093,0,.093]):
  splat=loft('Curved back splat '+str(j),[(x,.172,.615,.023,.008),(x,.174,.629,.024,.009),(x,.177,.701,.026,.009),(x,.192,.79,.024,.008),(x,.194,.81,.022,.008)],nc,col,(.11+.19*j,.49))
  if j==1:
   # Actual rear face projected ~2.8mm through lower rail in prior close. Tuck only 
   # the rear flank of its buried terminal, feather at z=.629; unchanged front face.
   for v in splat.data.vertices:
    z=v.co.z;center=.172+max(0,min(1,(z-.615)/.014))*.002
    rear=min(1,max(0,(v.co.y-center)/.008));fade=min(1,max(0,(.629-z)/.006))
    v.co.y-=.0036*rear*fade
   splat.data.update()
 seat(col,seat_segments,rings)
 return col
near=generate('LOD0_EDITABLE_NEAR',12,40,5)
far=generate('LOD1_EDITABLE_FAR',6,16,1)
def checks(col):
 tri=0;bad=[];xyz=[]
 for o in col.objects:
  m=o.data;m.calc_loop_triangles();tri+=len(m.loop_triangles);xyz.extend(tuple(v.co) for v in m.vertices)
  bm=bmesh.new();bm.from_mesh(m)
  if any(not e.is_manifold for e in bm.edges) or abs(bm.calc_volume(signed=True))<1e-10:bad.append(o.name)
  bm.free()
 return {'pieces':len(col.objects),'triangles':tri,'closed_mesh_failures':bad,'bounds':[[min(a[i] for a in xyz),max(a[i] for a in xyz)] for i in range(3)]}
receipt={'near':checks(near),'far':checks(far),'dimensions_m_target':[.44,.49,.85],'material':'ambientCG Wood092 Surface Photogrammetry, 0.8m, CC0, SHA f7acef43d30001538947b2e87aec41d0eaaa8c2696e40e5cce452ad1bbc40e92; source RGB16 normal retained; no AO supplied, no metal/opacity/emission applicable','pivot':'ground center; Z up; glTF Y up','note':'Original physical joinery visual asset, not real construction-rated furniture.'}
for data in [receipt['near'],receipt['far']]:
 assert not data['closed_mesh_failures'],data
for col,filename in [(near,'C-CHAIR-001-Near.glb'),(far,'C-CHAIR-001-Far.glb')]:
 bpy.ops.object.select_all(action='DESELECT')
 copies=[]
 for obj in col.objects:
  c=obj.copy();c.data=obj.data.copy();sc.collection.objects.link(c);c.select_set(True);copies.append(c)
  bpy.context.view_layer.objects.active=c
  mod=c.modifiers.new("Export triangulation only","TRIANGULATE");mod.keep_custom_normals=True
  bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.context.view_layer.objects.active=copies[0]
 bpy.ops.object.join()
 merged=bpy.context.object;merged.name=filename.removesuffix('.glb');merged.data.name=merged.name
 bpy.ops.export_scene.gltf(filepath=str(root/'production'/filename),export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True)
 bpy.data.objects.remove(merged,do_unlink=True)
for o in far.objects:o.hide_render=True;o.hide_set(True)
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'C-CHAIR-001-Editable.blend'))
(root/'evidence'/'mesh-source.json').write_text(json.dumps(receipt,indent=2));print(receipt,flush=True)
