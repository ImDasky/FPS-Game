"""One original decorative two-round-tube municipal guide rail. Actual hollow tubes, round posts, saddle sockets, flared circular flange with real pierced holes, terminal plugs and separate hardware. Fictional inert game art, no real safety/engineering claim."""
from pathlib import Path
import sys,math,json,hashlib
import bpy,bmesh,numpy as np
r=Path(sys.argv[-1]);p=r/'production';deps=json.loads((r/'source/shared-dependencies.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
materials={};images={};shared=r/'source/textures'
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
def load(suffix,color=False):
 n='TEX_URB_Zinc_Weathered_001_'+suffix+'.png';f=shared/n;h=hashlib.sha256(f.read_bytes()).hexdigest();assert h==deps['shared_zinc_maps'][n]['sha256']
 im=bpy.data.images.get(n)or bpy.data.images.load(str(f.resolve()));im.name=n;im.colorspace_settings.name='sRGB'if color else'Non-Color';images[n]=h;return im
for role,q in deps['material_profiles'].items():
 m=bpy.data.materials.new(role);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 tx=[]
 for suffix,col in [('BaseColor',True),('Roughness',False),('NormalGL',False),('Metallic',False),('AO',False)]:
  n=nt.nodes.new('ShaderNodeTexImage');n.image=load(suffix,col);tx.append(n)
 mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(*[linear(x)for x in q['albedo_tint']],1.);nt.links.new(tx[0].outputs['Color'],mul.inputs[1]);nt.links.new(mul.outputs[0],bs.inputs['Base Color'])
 ro=nt.nodes.new('ShaderNodeMath');ro.operation='MULTIPLY';ro.inputs[1].default_value=q['roughness_multiplier'];nt.links.new(tx[1].outputs['Color'],ro.inputs[0]);nt.links.new(ro.outputs[0],bs.inputs['Roughness'])
 nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=q['normal_scale'];nt.links.new(tx[2].outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],bs.inputs['Normal']);nt.links.new(tx[3].outputs['Color'],bs.inputs['Metallic']);tx[4].label='Original registered authored AO source channel, retained'
 materials[role]=m
im=load('HeightSource16');im.use_fake_user=True
def basis(axis,co):
 a,b,c=co;return (c,a,b)if axis=='X'else(a,b,c)
def unbasis(axis,p):
 x,y,z=p;return(y,z,x)if axis=='X'else(x,y,z)
def recalc(o):
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);assert all(e.is_manifold for e in bm.edges),(o.name,'nonmanifold',sum(not e.is_manifold for e in bm.edges));assert bm.calc_volume(signed=True)>1e-12,(o.name,'nonpositive');bm.to_mesh(o.data);bm.free();o.data.update()
def uv(o,axis,center,radius):
 m=o.data
 while len(m.uv_layers):m.uv_layers.remove(m.uv_layers[0])
 d=m.uv_layers.new(name='Actual cylindrical or planar metric material UV0').data;origin=np.array(center,float)
 for f in m.polygons:
  vec=np.array([m.vertices[m.loops[l].vertex_index].co for l in f.loop_indices],float);p=vec-origin;local=np.array([unbasis(axis,q)for q in p]);a=np.arctan2(local[:,1],local[:,0]);a=np.unwrap(a);q=np.c_[a*radius,local[:,2]];xy=np.array(f.normal);axis_idx=0 if axis=='X'else 2
  area=abs(np.sum(q[:,0]*np.roll(q[:,1],-1)-q[:,1]*np.roll(q[:,0],-1)))
  if abs(xy[axis_idx])>.78 or area<1e-10:
   i=int(np.argmax(abs(xy)));dims=[k for k in range(3)if k!=i];q=vec[:,dims];q[:,1]*=1 if float(xy[i])>=0 else -1
  else:q[:,0]+=origin[2]*.73+origin[1]*.31;q[:,1]+=origin[0] if axis=='X'else origin[2]
  for li,val in zip(f.loop_indices,q):d[li].uv=val
  f.use_smooth=(abs(xy[axis_idx])<.78 and len(f.vertices)<=4)
def tag(o,name,role,col,axis,center,rad):
 o.name=name;o.data.name=name+' actual physical mesh';o['map_asset_role']=role;o['physical_part']=name
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.clear();o.data.materials.append(materials[role]);recalc(o);uv(o,axis,center,rad);return o
def mesh(name,v,f,role,col,axis,center,rad):
 m=bpy.data.meshes.new(name+' actual physical mesh');m.from_pydata(v,[],f);m.update(calc_edges=True);o=bpy.data.objects.new(name,m);col.objects.link(o);return tag(o,name,role,col,axis,center,rad)
def turned(name,axis,center,profile,N,role,col,saddle=False,sgn=1):
 # Closed lathe cross-section for hollow tubular sleeve or round ring. Cross section entries (axial, radius), saddle uses a true radius-dependent socket origin.
 V=[];F=[];n=len(profile)
 for axial,radius in profile:
  for t in np.linspace(0,2*math.pi,N,endpoint=False):
   u=radius*math.cos(t);v=radius*math.sin(t);w=(math.sqrt(max(0.,.034**2-u*u))-.0008 if axial=='seat' else float(axial))
   if saddle and isinstance(axial,tuple):w=math.sqrt(max(0.,.034**2-u*u))-.0008+float(axial[0])
   q=basis(axis,(u,v,w*sgn));V.append(tuple(center[i]+q[i]for i in range(3)))
 for j in range(n):
  k=(j+1)%n
  for i in range(N):z=(i+1)%N;F.append((j*N+i,j*N+z,k*N+z,k*N+i))
 return mesh(name,V,F,role,col,axis,center,max(q[1]for q in profile))
def solid(name,axis,center,profile,N,role,col):
 V=[];F=[];n=len(profile)
 for w,rad in profile:
  for a in np.linspace(0,2*math.pi,N,endpoint=False):
   q=basis(axis,(rad*math.cos(a),rad*math.sin(a),w));V.append(tuple(center[i]+q[i]for i in range(3)))
 F+=[tuple(reversed(range(N))),tuple(range((n-1)*N,n*N))]
 for j in range(n-1):
  for i in range(N):k=(i+1)%N;F.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 return mesh(name,V,F,role,col,axis,center,max(q[1]for q in profile))
def hole_shoe(col,x,near):
 N=48 if near else 16;profile=[(0,.070),(.0015,.076),(.0115,.076),(.014,.073)]if near else[(0,.073),(.013,.076),(.014,.073)]
 o=solid('Round formed flange with three actual drilled bores','Z',(x,0,0),profile,N,'CastFittingZinc',col)
 hole_centers=[]
 for i,t in enumerate([0.,2*math.pi/3,4*math.pi/3]):
  hx=x+.054*math.cos(t);hy=.054*math.sin(t);hole_centers.append([hx,hy])
  bpy.ops.mesh.primitive_cylinder_add(vertices=24 if near else 8,radius=.0062,depth=.036,location=(hx,hy,.007));cut=bpy.context.object
  if not near:cut.rotation_euler.z=math.radians(11.25)
  md=o.modifiers.new('Actual pierced attachment opening','BOOLEAN');md.operation='DIFFERENCE';md.solver='EXACT';md.object=cut;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=md.name);bpy.data.objects.remove(cut,do_unlink=True)
  N2=24 if near else 8
  turned('Captured round washer '+str(i+1),'Z',(hx,hy,0),[(.014,.0105),(.0167,.0105),(.018,.0095),(.018,.0056),(.014,.0056)],N2,'HardwareZinc',col)
  # Darker cast shoe and physically separate hex head/short visible shank, not actual load hardware design.
  solid('Visible hex attachment head '+str(i+1),'Z',(hx,hy,0),[(.008,.0057),(.016,.0057),(.017,.008),(.022,.008),(.023,.0075)] if near else[(.009,.0057),(.017,.008),(.022,.008)],6,'HardwareZinc',col)
 if not near:
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-8);bm.to_mesh(o.data);bm.free();o.data.update()
 recalc(o);uv(o,'Z',(x,0,0),.076);o['hole_centers']=json.dumps(hole_centers)
def upright(col,near):
 N=32 if near else 16
 turned('Round hollow post','Z',(0,0,0),[(.014,.034),(.939,.034),(.939,.029),(.014,.029)],N,'TubeZinc',col)
 solid('Pressed round closed weather cap','Z',(0,0,0),[(.935,.0341),(.94,.036),(.945,.0352),(.949,.031),(.951,.026)]if near else[(.935,.0341),(.944,.035),(.951,.026)],N,'CastFittingZinc',col)
 turned('Physical circular post-foot fillet','Z',(0,0,0),[(.014,.034),(.014,.038),(.015,.037),(.017,.035),(.020,.034),(.014,.033)],N,'CastFittingZinc',col)
 hole_shoe(col,0,near)
def socket(col,z,sgn,near):
 N=24;tag=('Right'if sgn>0 else'Left')+(' upper'if z>.7 else' lower')
 # Exact mated region radius 19mm for both LODs. Mouth has visible clearance and physically stepped sleeve over the end. Side surface starts on actual circular post saddle.
 outer=[('seat',.0248),(.047,.0248),(.052,.025),(.054,.0276),(.067,.0276),(.071,.0255),(.074,.0244)] if near else [('seat',.0248),(.052,.0248),(.059,.0276),(.074,.0244)]
 inner=[(.074,.0195),(.068,.0192),(.065,.019),(.058,.019),(.053,.0194),('seat',.0194)]if near else[(.074,.0195),(.065,.019),(.058,.019),('seat',.0194)]
 turned(tag+' hollow saddle socket sleeve','X',(0,0,z),outer+inner,N,'CastFittingZinc',col,sgn=sgn)
 # True saddle-conforming rounded weld contact band, physically attached to formed round post and fitting.
 # Offset from actual post circular radius on each angular station, not a painted ring.
 V=[];F=[];rings=[(.0251,-.0005),(.0272,.0003),(.0271,.0028),(.025,.0046),(.0245,.001)]
 if not near:rings=[(.025,-.0005),(.027,.0015),(.0245,.003)];N=12
 for rad,offset in rings:
  for t in np.linspace(0,2*math.pi,N,endpoint=False):
   y=rad*math.cos(t);zz=rad*math.sin(t);x=(math.sqrt(max(0,.034**2-y*y))-.0008+offset)*sgn;V.append((x,y,z+zz))
 for j in range(len(rings)):
  k=(j+1)%len(rings)
  for i in range(N):t=(i+1)%N;F.append((j*N+i,j*N+t,k*N+t,k*N+i))
 mesh(tag+' actual curved saddle fillet',V,F,'CastFittingZinc',col,'X',(0,0,z),.0272)
 if near:solid(tag+' raised captive clamp head','Z',(.060*sgn,0,z),[(.0261,.005),(.0276,.006),(.0302,.0057)],6,'HardwareZinc',col)
def core_rail(col,z,near):
 N=24
 # Same angular mating and transverse radius in both tiers, exact insertion ends overlap matching physical socket seat.
 outer=[(.045,.0185),(.0465,.019),(.10,.019),(1.90,.019),(1.9535,.019),(1.955,.0185)]if near else[(.045,.0185),(.0465,.019),(1.9535,.019),(1.955,.0185)]
 inner=[(1.955,.015),(1.9535,.0153),(.0465,.0153),(.045,.015)]if near else[(1.955,.015),(.045,.015)]
 turned(('Upper'if z>.7 else'Lower')+' continuous open round rail','X',(0,0,z),outer+inner,N,'TubeZinc',col)
def plugs(col,sgn,near):
 for z,n in [(.86,'upper'),(.48,'lower')]:
  # Physically seat plug stem in unused receiver socket with rounded closed crown at mouth.
  vals=[(.052,.0188),(.064,.019),(.074,.019),(.0745,.0214),(.0775,.0214),(.080,.019)]if near else[(.052,.0188),(.064,.019),(.074,.019),(.0775,.0214),(.080,.019)]
  vals=sorted((w*sgn,rad)for w,rad in vals)
  solid(n+' actual pressed closed socket plug','X',(0,0,z),vals,24 if near else 12,'HardwareZinc',col)
def market(part,col,near):
 if part in ['Panel','Terminal']:
  upright(col,near)
  for z in [.86,.48]:
   for sign in [-1,1]:socket(col,z,sign,near)
  if part=='Panel':
   for z in [.86,.48]:core_rail(col,z,near)
  else:plugs(col,1,near)
 else:plugs(col,-1,near)
def export_tier(col,part,tier):
 exp=bpy.data.collections.new('Native '+part+' '+tier);sc.collection.children.link(exp);stats={}
 for role in materials:
  obs=[x for x in col.objects if x.type=='MESH'and x.get('map_asset_role')==role]
  if not obs:continue
  dummy=bpy.data.materials.new('Native-'+role);dummy.use_nodes=True;dummy.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.35,.38,.4,1)
  cs=[]
  for ob in obs:
   d=ob.copy();d.data=ob.data.copy();exp.objects.link(d);d.data.materials.clear();d.data.materials.append(dummy);cs.append(d)
  bpy.ops.object.select_all(action='DESELECT')
  for o in cs:o.select_set(True)
  bpy.context.view_layer.objects.active=cs[0]
  if len(cs)>1:bpy.ops.object.join()
  o=bpy.context.object;o.name=role;o.data.name=part+tier+role
  bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
  tri=o.modifiers.new('Actual native triangles','TRIANGULATE');tri.quad_method='BEAUTY';tri.ngon_method='BEAUTY';bpy.ops.object.modifier_apply(modifier=tri.name)
  assert all(len(f.vertices)==3 for f in o.data.polygons);o.data.calc_tangents(uvmap=o.data.uv_layers[0].name)
  uv2=o.data.uv_layers.new(name='Actual metric lightmap UV2');o.data.uv_layers.active_index=1;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.003);bpy.ops.object.mode_set(mode='OBJECT');o.data.uv_layers.active_index=0
  o.data.calc_loop_triangles();stats[role]={'vertices':len(o.data.vertices),'triangles':len(o.data.loop_triangles),'actual_physical_parts':len(obs)}
 bpy.ops.object.select_all(action='DESELECT')
 for o in exp.objects:o.select_set(True);o.hide_set(False);o.hide_render=False
 dest=p/('Hollinwick'+part+'-'+tier+'.glb');bpy.ops.export_scene.gltf(filepath=str(dest.resolve()),export_format='GLB',use_selection=True,export_apply=True,export_yup=True,export_texcoords=True,export_normals=True,export_tangents=True)
 for o in exp.objects:
  for slot in o.material_slots:slot.material=materials[slot.material.name.split('Native-')[-1].split('.')[0]]
  o.hide_set(True);o.hide_render=True
 return stats
reg={}
for tier,near in [('Near',True),('Far',False)]:
 for part in ['Panel','Terminal','StartCaps']:
  col=bpy.data.collections.new('Editable '+part+' '+tier);sc.collection.children.link(col);market(part,col,near)
  stats={}
  for o in col.objects:
   o.data.calc_loop_triangles();stats[o.name]={'physical_part':o['physical_part'],'role':o['map_asset_role'],'triangles':len(o.data.loop_triangles),'vertices':len(o.data.vertices),'closed_manifold_checked':True}
  reg[part+tier]={'editable_components':stats,'actual_native':export_tier(col,part,tier)}
  # Editable source default physical single module + matching end and start cap assembly.
  if part=='Terminal':
   for o in col.objects:o.location.x+=2.0
  if tier=='Far':
   for o in col.objects:o.hide_set(True);o.hide_render=True
for im in bpy.data.images:
 if im.name in images:
  assert not im.packed_file
  im.filepath_raw='//textures/'+im.name
sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1;sc['asset_id']='D-RAIL-004';sc['description']='Original actual two horizontally spanning round hollow decorative tubes, real saddle sleeves, matched flange and end cap. Fictional inert environmental art, not a safety/barrier/engineering design.'
out=r/'source/Hollinwick-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(out.resolve()),compress=True,relative_remap=False)
report={'asset_id':'D-RAIL-004','name':'Hollinwick Guide Rail','one_baseline_asset_with_supporting_end_components':True,'module_advance_m':2.,'all_actual_geometry_roles':reg,'exact_shared_Zinc_PBR_and_height_hashes':images,'editable_source':{'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()},'external_shared_source_images_not_duplicated':True,'actual_native_GLBS':{f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}for f in sorted(p.glob('*.glb'))}}
(r/'evidence/Hollinwick-source-register.json').write_text(json.dumps(report,indent=2)+'\n');print('REAL_HOLLINWICK',report['editable_source'],report['actual_native_GLBS'])
