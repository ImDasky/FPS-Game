"""Original fictional game visual-only cover host. New 1.5x4 fixture; exact archived G167 metal unchanged. No real installation/design."""
from pathlib import Path
import bpy,bmesh,math,json,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.unit_settings.system='METRIC';N=96
ang=[i*2*math.pi/N for i in range(N)];cx=.75;cy=2.
def ring(r,z):return [(cx+r*math.cos(a),cy+r*math.sin(a),z) for a in ang]
def rect(z):
 out=[]
 for a in ang:
  c=math.cos(a);s=math.sin(a);r=min(.75/max(abs(c),1e-9),2/max(abs(s),1e-9));out.append((cx+r*c,cy+r*s,z))
 for x,y in [(-.75,-2),(-.75,2),(.75,-2),(.75,2)]:
  a=math.atan2(y,x)%(2*math.pi);i=round(a/(2*math.pi/N))%N;out[i]=(cx+x,cy+y,z)
 return out
def mesh(name,loops,material):
 vs=[v for loop in loops for v in loop];fs=[]
 for j in range(len(loops)):
  k=(j+1)%len(loops)
  for i in range(N):h=(i+1)%N;fs.append((j*N+i,j*N+h,k*N+h,k*N+i))
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(m);bm.free();m.update();uv=m.uv_layers.new(name='metre UV')
 for f in m.polygons:
  major=max(range(3),key=lambda a:abs(f.normal[a]));a,b=[i for i in range(3) if i!=major]
  for li in f.loop_indices:
   c=m.vertices[m.loops[li].vertex_index].co;uv.data[li].uv=(c[a],c[b])
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);m.materials.append(material);return o
def mat(name,roles,period,strength):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];position=n.new('ShaderNodeNewGeometry');scale=n.new('ShaderNodeVectorMath');scale.operation='SCALE';scale.inputs['Scale'].default_value=1/period;l.new(position.outputs['Position'],scale.inputs[0])
 for role,target,file in roles:
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p/'production/textures'/file));t.image.colorspace_settings.name='sRGB' if role=='base' else 'Non-Color';t.projection='BOX';t.projection_blend=.20;l.new(scale.outputs['Vector'],t.inputs['Vector'])
  if role=='normal':nm=n.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=strength;l.new(t.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
  else:l.new(t.outputs['Color'],bs.inputs[target])
 return m
cm=mat('Original shared Concrete040', [('base','Base Color','TEX_URB_Concrete_Cast_001_BaseColor.png'),('rough','Roughness','TEX_URB_Concrete_Cast_001_Roughness.png'),('normal','Normal','TEX_URB_Concrete_Cast_001_NormalGL.png')],1.4,.65)
am=mat('Original shared Asphalt033',[('base','Base Color','Asphalt033_2K-PNG_Color.png'),('rough','Roughness','Asphalt033_2K-PNG_Roughness.png'),('normal','Normal','Asphalt033_2K-PNG_NormalGL.png')],2.5,.75)
# Closed annular new collar: real top ledge, receiver shelf and open void; no inherited old coupon.
collar=mesh('New annular visual collar',[ring(.49,0),ring(.3875,-.00075),ring(.384,-.0075),ring(.384,-.022),ring(.389,-.070),ring(.395,-.075),ring(.405,-.081),ring(.405,-.096),ring(.403,-.100),ring(.321,-.100),ring(.316,-.105),ring(.316,-.16),ring(.49,-.16)],cm)
road=mesh('New 1.5x4 detached asphalt receiver',[rect(0),ring(.49,0),ring(.49,-.16),rect(-.16)],am)
for o,f in [(collar,'G167-New-Collar.glb'),(road,'G167-New-Receiver.glb')]:
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.gltf(filepath=str(p/'production'/f),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True)
# exact archived metal into DCC for visual and geometry controls; no change to raw GLB.
f=p/'production/G167-Original-Metal.glb';assert hashlib.sha256(f.read_bytes()).hexdigest()=='a9b8b22ae8c8f0603fe52209a7210883b08529cfe94e383474f11d12a8cb79a7';before=set(sc.objects);bpy.ops.import_scene.gltf(filepath=str(f));metal=[o for o in sc.objects if o not in before and o.type=='MESH'];assert len(metal)==2
for o in metal:o.location+=Vector((cx,cy,0))
sc.view_layers[0].update();bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/D-MANHOLE_COVER-001-Editable.blend'))
# Actual geometry BVH from native Blender imported original metal/new author mesh.
cover=next(o for o in metal if len(o.data.polygons)>5000);rr=next(o for o in metal if o!=cover);dg=bpy.context.evaluated_depsgraph_get();bvs={o.name:BVHTree.FromObject(o,dg) for o in [cover,rr,road,collar]}
def hit(o,xy,sgn=-1,start=.25):
 x,y=xy;v=Vector((cx+x,cy+y,start));inv=o.matrix_world.inverted();co,_,_,_=bvs[o.name].ray_cast(inv@v,inv.to_3x3()@Vector((0,0,sgn)),2);return None if co is None else (o.matrix_world@co).z
j=json.loads((p/'donor/geometry-probe.json').read_text())['tests'];counts={}
for name in ['tapers','flange','pockets','traction','aperture','perimeter']:
 n=0
 for row in j[name]:
  xy=row if name=='aperture' else row['xy_m']
  if name=='tapers':a=hit(cover,xy,1,-.25);b=hit(rr,xy);assert a is not None and b is not None and abs(a-b)<.00001,(name,xy,a,b)
  elif name=='flange':a=hit(rr,xy,1,-.25);b=hit(collar,xy,-1,-.098);assert a is not None and b is not None and abs(a-b)<.00001,(name,xy,a,b)
  elif name=='aperture':assert all(hit(o,xy) is None for o in [rr,road,collar]),(name,xy)
  elif name=='pockets':a=hit(cover,xy);assert a is not None and abs(a-row['seat_top_m'])<.00001,(name,a)
  elif name=='traction':a=hit(cover,xy);assert a is not None and abs(a-row['candidate_top_m'])<.00001,(name,a)
  else:
   vals={k:hit(o,xy) for k,o in [('ring',rr),('collar',collar),('asphalt',road)]};k=max((k for k,v in vals.items() if v is not None),key=lambda k:vals[k]);assert k==row['dominant_expected'],(name,xy,vals,row['dominant_expected'])
  n+=1
 counts[name]=n
cover.location.z+=.028;sc.view_layers[0].update()
for row in j['tapers']:
 a=hit(cover,row['xy_m'],1,-.25);b=hit(rr,row['xy_m']);assert abs(a-b-.028)<.00001
cover.location.z-=.028
(p/'evidence/source-fit.json').write_text(json.dumps({'actual_geometry_counts':counts,'wrong_float_same_cover':192,'new_host_m':[1.5,4,.16],'source_metal_hash':hashlib.sha256(f.read_bytes()).hexdigest(),'scope':'original digital game visual-only, no actual roadway, structure, installation, physics or gameplay'},indent=2));print(counts)
