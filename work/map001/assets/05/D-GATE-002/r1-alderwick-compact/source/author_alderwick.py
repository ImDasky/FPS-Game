"""Original Alderwick open decorative civic entry portal for a fictional video game. No gate leaves, working lock, security mechanism or actual engineering. Two stationary ornamental columns and open artistic arch, above-eye-height crown. Actual original shared stone and licensed steel-residual coating."""
from pathlib import Path
import math,sys,json,hashlib,os,bpy,bmesh,numpy as np
from mathutils import Vector
r,stock,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();dep=json.loads((g/'source/shared-dependency-register.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.0
src=r/'source/textures';src.mkdir(parents=True,exist_ok=True);pin={}
mats={}
def mat(name,stone=False,accent=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];outs={}
 for k in ['Base','NormalGL','Roughness','AO']+([]if stone else['Metal']):
  if stone:
   fname='TEX_URB_Concrete_Cast_001_'+('BaseColor'if k=='Base'else k)+'.png';f=stock/'textures'/fname;pp=dep['actual_existing_stock_PBR_photographic_texture_pins'][fname];assert sha(f)==pp['sha256'];q=src/fname
   if not q.exists():os.link(f,q)
   assert sha(q)==pp['sha256'];rel='//textures/'+fname;pin[fname]=pp
  else:
   fname='Alderwick_'+{'Base':'Base','NormalGL':'Normal','Roughness':'Rough','AO':'AO','Metal':'Metal'}[k]+('.jpg'if k=='Base'else'.png');q=r/'production/finish'/fname;rel='//../production/finish/'+fname
  im=bpy.data.images.get(fname)
  if im is None:im=bpy.data.images.load(str(q.resolve()),check_existing=True);im.filepath_raw=rel;im.colorspace_settings.name='sRGB'if k=='Base'else'Non-Color'
  t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.label=k;outs[k]=t.outputs[0]
 color=outs['Base']
 if accent:
  a=nt.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY';a.inputs[1].default_value=(1.08,.99,.87);nt.links.new(color,a.inputs[0]);color=a.outputs[0]
 nt.links.new(color,bs.inputs['Base Color']);nt.links.new(outs['Roughness'],bs.inputs['Roughness']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65 if stone else .75;nt.links.new(outs['NormalGL'],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
 if not stone:nt.links.new(outs['Metal'],bs.inputs['Metallic'])
 return m
for n,s,a in [('StoneSeat',True,False),('FrameMetal',False,False),('CivicOrnament',False,True)]:mats[n]=mat(n,s,a)
def activate(o):
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def mesh(name,v,f,mat,col,smooth=False):
 m=bpy.data.meshes.new(name);m.from_pydata(v,[],f);m.update();o=bpy.data.objects.new(name,m);col.objects.link(o);m.materials.append(mats[mat]);bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges),name;bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free();m.update()
 for p in m.polygons:p.use_smooth=smooth
 return o
def rounded(rectw,rectd,rad,n):
 arr=[]
 for j,(sx,sy)in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for i in range(n+1):
   t=math.pi/2*(j+i/n);arr.append((sx*(rectw-rad)+rad*math.cos(t),sy*(rectd-rad)+rad*math.sin(t)))
 return arr
def loft(name,rings,col,role,smooth=True):
 N=len(rings[0]);v=[a for b in rings for a in b];f=[]
 for j in range(len(rings)-1):
  for i in range(N):f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 f.extend([tuple(reversed(range(N))),tuple((len(rings)-1)*N+i for i in range(N))])
 return mesh(name,v,f,role,col,smooth)
def base_loft(name,x,levels,N,col,role):
 return loft(name,[[(x+u,v,z)for u,v in rounded(w,d,c,N)]for z,w,d,c in levels],col,role)
def rod(name,pts,N,role,col,rad=.016,depth=.021):
 # Continuous closed sculpted curved band; no cable/conduit/locking/engineering function.
 R=[]
 for i,(x,y,z) in enumerate(pts):
  a=pts[max(0,i-1)];b=pts[min(i+1,len(pts)-1)];dx=b[0]-a[0];dz=b[2]-a[2];L=math.hypot(dx,dz);nx=dz/L;nz=-dx/L
  R.append([(x+rad*nx*math.sin(t),y+depth*math.cos(t),z+rad*nz*math.sin(t)) for t in [math.tau*j/N for j in range(N)]])
 return loft(name,R,col,role,True)
def arch(name,rx,rz,base,rad,dep,N,segments,role,col,y=0.):
 pts=[(rx*math.cos(math.pi*j/segments),y,base+rz*math.sin(math.pi*j/segments))for j in range(segments+1)]
 return rod(name,pts,N,role,col,rad,dep)
def med(name,x,z,y,r0,N,col):
 # Raised physically stamped civic disc with a convex bevel and solid back/front, no signage or lock.
 rings=[]
 for dep,rr in [(y+.020,r0*.93),(y+.014,r0),(y-.012,r0),(y-.018,r0*.88)]:
  rings.append([(x+rr*math.cos(math.tau*i/N),dep,z+rr*math.sin(math.tau*i/N))for i in range(N)])
 return loft(name,rings,col,'CivicOrnament',True)
def leaf(name,x,z,angle,L,W,Y,N,col):
 # One pointed relief with real shaped bevel, not a printed image. Planar silhouette crafted from ten stations. Physical crown front.
 outline=[(0.,0.),(.12,.67),(.32,1.),(.62,.80),(.87,.46),(1.,0.),(.77,-.50),(.54,-.87),(.22,-.79),(.07,-.40)]
 if N<16:outline=[outline[i]for i in [0,1,2,4,5,7,8]]
 ca,sa=math.cos(angle),math.sin(angle)
 def lp(s,w,yy):return [(x+L*(.5+(u-.5)*s)*ca+W*v*w*(-sa),yy,z+L*(.5+(u-.5)*s)*sa+W*v*w*ca)for u,v in outline]
 return loft(name,[lp(1,1,Y),lp(.99,1,Y-.006),lp(.94,.55,Y-.013)],col,'CivicOrnament',True)
def join(name,objects):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objects:o.select_set(True)
 bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;return o
def unwrap(o,stone):
 m=o.data;uv=m.uv_layers.new(name='Local metric material UV0');scale=1/1.4 if stone else 1/.55
 for p in m.polygons:
  major=max(range(3),key=lambda i:abs(p.normal[i]));a,b=[j for j in range(3)if j!=major]
  for i in p.loop_indices:
   v=m.vertices[m.loops[i].vertex_index].co;uv.data[i].uv=(v[a]*scale,v[b]*scale)
 # Tiny actual local metric charts only if a near-planar bevel chart collapses under export. Native source is preserved.
 for f in m.polygons:
  q=np.asarray([uv.data[i].uv[:]for i in f.loop_indices]);a=q[1]-q[0];b=q[2]-q[0]
  if abs(a[0]*b[1]-a[1]*b[0])>1e-10:continue
  ps=np.asarray([m.vertices[m.loops[i].vertex_index].co[:]for i in f.loop_indices]);e=ps[1]-ps[0];e/=np.linalg.norm(e);u=np.cross(np.asarray(f.normal),e);coords=np.column_stack(((ps-ps[0])@e,(ps-ps[0])@u))*scale
  for i,k in zip(f.loop_indices,coords):uv.data[i].uv=k
 m.uv_layers.new(name='Metric UV2');m.uv_layers.active_index=1;activate(o);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.002,area_weight=.2,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');m.uv_layers.active_index=0;m.calc_loop_triangles();m.calc_tangents(uvmap=m.uv_layers[0].name)
records={}
for tier,N,arcN,cr in [('Near',20,36,3),('Far',10,14,1)]:
 col=bpy.data.collections.new(tier+' production');sc.collection.children.link(col);stone=[];frame=[];orn=[]
 for sign in [-1,1]:
  x=sign*.65
  # Shaped solid stone podium: articulated base, two narrow reveals, concave waist and broad softened crown.
  stone.append(base_loft('Molded stone seat '+str(sign),x,[(0,.126,.121,.012),(.011,.128,.123,.013),(.028,.122,.119,.014),(.040,.111,.108,.014),(.052,.103,.101,.016),(.078,.103,.101,.016),(.094,.096,.096,.015),(.244,.094,.093,.018),(.257,.104,.103,.015),(.271,.114,.111,.014),(.291,.120,.116,.017),(.309,.119,.114,.017),(.322,.108,.104,.014),(.333,.106,.103,.013)],cr,col,'StoneSeat'))
  # Actual fixed decorated metal upright without any locking/hinged hardware, no real structural details.
  frame.append(base_loft('Shaped civic upright '+str(sign),x,[(.333,.058,.056,.008),(.350,.061,.057,.01),(.372,.054,.050,.007),(.393,.045,.042,.009),(.430,.041,.038,.009),(.54,.039,.037,.009),(1.65,.034,.035,.008),(1.88,.037,.036,.008),(1.998,.039,.038,.008),(2.043,.045,.041,.011),(2.061,.045,.041,.009),(2.087,.043,.036,.009)],cr,col,'FrameMetal'))
  # Crown-side naturally sculpted curled visual ornament. Smooth living curve with no functional mechanical opening or movable feature.
  points=[]
  for k in range(arcN):
   t=k/(arcN-1);a=-.70+math.pi*1.42*t;rad=.092*(1-.72*t);cx=sign*(.55+.005*t)
   points.append((cx+sign*rad*math.cos(a),-.034,2.13+rad*math.sin(a)))
  orn.append(rod('Ornamental curled leaf stalk '+str(sign),points,N,'CivicOrnament',col,rad=.010,depth=.012))
  orn.append(leaf('Upper side crescent '+str(sign),sign*.59,2.14,1.2 if sign<0 else 1.94,.079,.021,-.025,N,col))
 # Main open arch is a continuous physically formed curving decorative band, at >2m above stock and does not contain doors or security hardware.
 frame.append(arch('Continuous open civic arch',.65,.445,2.07,.041,.035,N,arcN,'FrameMetal',col))
 orn.append(arch('Secondary narrow formed crown line',.654,.512,2.082,.014,.014,N,arcN,'CivicOrnament',col,-.035))
 # Solid decorative medallion at actual crest, continuous elegant leaf motif with real metal thickness.
 orn.append(med('Solid decorative crest disc',0.,2.625,-.022,.096,N,col))
 for angle,dx,zz in [(math.pi/2,0.,2.576),(.61,-.058,2.596),(2.53,.058,2.595)]:
  orn.append(leaf('Original crest relief',dx,zz,angle,.088,.018,-.047,N,col))
 groups=[join('StoneSeat',stone),join('FrameMetal',frame),join('CivicOrnament',orn)]
 for o in groups:unwrap(o,o.name.startswith('StoneSeat'))
 bpy.ops.object.select_all(action='DESELECT')
 for o in groups:o.select_set(True)
 bpy.context.view_layer.objects.active=groups[0];f=r/'production'/('Alderwick-'+tier+'.glb');bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_normals=True,export_tangents=True,export_texcoords=True)
 records[tier]={'roles':{o.name:len(o.data.loop_triangles)for o in groups},'bytes':f.stat().st_size,'sha256':sha(f)}
 if tier=='Far':
  for o in groups:o.hide_set(True);o.hide_render=True
f=r/'source/Alderwick-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(f));maps={}
for im in bpy.data.images:
 if im.source=='FILE':
  q=Path(bpy.path.abspath(im.filepath));assert q.is_file()and not im.packed_file;im.reload();assert min(im.size)>0;maps[q.name]=sha(q)
assert len(maps)==9
j={'asset_id':'D-GATE-002','name':'Alderwick Open Civic Portal','native_reference_receiver_position':[1.10,.099,-1.0],'visual_stone_base_centres':[-.65,.65],'scope':'Inert stationary open civic art, no gate leaves/security hardware, movement or real security design.','native_tiers':records,'stone_source_pins':pin,'source_reopen':{'sha256':sha(f),'bytes':f.stat().st_size,'images':maps}};(r/'production/Alderwick-physical-register.json').write_text(json.dumps(j,indent=2)+'\n');print('ALDERWICK',records,maps,flush=True)
