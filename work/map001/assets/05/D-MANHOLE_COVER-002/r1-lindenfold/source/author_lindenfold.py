"""Lindenfold R1: fictional ornamental square folio cover on a cut of the retained shared sidewalk. Game art only, not an installation, a load-rated cover or design for real infrastructure.
Run blender -b -P this.py -- OUTPUT ORIGINAL_STOCK_STAGING HOLLINWICK_INPUT REDMARSH_INPUT GLENWICK_INPUT after make_surface. No existing source is modified."""
from pathlib import Path
import sys,math,hashlib,json
r,foundation,zinc,rr,g=map(lambda a:Path(a).resolve(),sys.argv[sys.argv.index('--')+1:]);helper=g/'source/author_glenwick.py'
assert hashlib.sha256(helper.read_bytes()).hexdigest()=='0a1503c94595c667f6f02c14fe1ed375e729a2a51ea1b18e53baf20899920ba7'
sys.argv=['blender','--',str(r),str(foundation),str(zinc),str(rr)]
# Pinned, previously verified reusable original existing-stock ingest + UV preservation only; never run the Glenwick asset generation.
code=helper.read_text().split('def rectloop(')[0];exec(compile(code,str(helper),'exec'))
bpy.context.preferences.filepaths.save_version=0
CX=1.162;CY=1.189;HW=HL=.35;BOX=(CX-HW,CX+HW,CY-HL,CY+HL)
newmaps={'BaseColor':'Lindenfold_face_base.jpg','Roughness':'Lindenfold_face_rough.png'}
materialspec={'OuterCasting':(1.22,1.17,1.10),'CoverFace':(1.,1.,1.),'LeafRelief':(1.26,1.20,1.13)}
def metal(name,tint):
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=.86
 for ch in ['BaseColor','Roughness','NormalGL','Metallic','AO']:
  if ch in newmaps:fname=newmaps[ch];p=r/'production/finish'/fname;rel='//../production/finish/'+fname
  else:fname='TEX_URB_Zinc_Weathered_001_'+ch+'.png';p=r/'source/textures'/fname;rel='//textures/'+fname
  im=bpy.data.images.load(str(p.resolve()),check_existing=True);im.colorspace_settings.name='sRGB' if ch=='BaseColor'else 'Non-Color';im.filepath_raw=rel;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=im;tx.label=ch
  if ch=='BaseColor':
   op=nt.nodes.new('ShaderNodeVectorMath');op.operation='MULTIPLY';op.inputs[1].default_value=tint;nt.links.new(tx.outputs['Color'],op.inputs[0]);nt.links.new(op.outputs[0],bs.inputs['Base Color'])
  elif ch=='Roughness':nt.links.new(tx.outputs[0],bs.inputs['Roughness'])
  elif ch=='NormalGL':nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.36;nt.links.new(tx.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
  elif ch=='Metallic':mult=nt.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=.86;nt.links.new(tx.outputs[0],mult.inputs[0]);nt.links.new(mult.outputs[0],bs.inputs['Metallic'])
 return m
for k,v in materialspec.items():mats[k]=metal(k,v)
def physical_uv(o):
 m=o.data
 while len(m.uv_layers):m.uv_layers.remove(m.uv_layers[0])
 layer=m.uv_layers.new(name='Physical cap footprint UV0')
 for p in m.polygons:
  n=p.normal;i=max(range(3),key=lambda j:abs(n[j]))
  for li in p.loop_indices:
   v=m.vertices[m.loops[li].vertex_index].co
   layer.data[li].uv=((v.x-CX)/.70+.5,(v.y-CY)/.70+.5)if i==2 else (((v.y-CY)if i==0 else(v.x-CX))/.70+.5,v.z/.70+.3)
def profile(name,loops,faces,mat,col):
 n=len(loops[0]);v=[v for lp in loops for v in lp];f=[]
 for j in range(len(loops)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 if faces=='solid':f.extend([tuple(reversed(range(n))),tuple((len(loops)-1)*n+i for i in range(n))])
 elif faces=='loop':
  for i in range(n):f.append(((len(loops)-1)*n+i,(len(loops)-1)*n+(i+1)%n,(i+1)%n,i))
 o=mesh_obj(name,v,f,mat,col);manifold(o);physical_uv(o);return o
def sq(h,r,z,res,box=False):
 out=[]
 for ci,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
  for i in range(res+1):
   a=math.pi*.5*(ci+i/res);c,s=math.cos(a),math.sin(a)
   if box:c,s=c/max(abs(c),abs(s)),s/max(abs(c),abs(s))
   out.append((CX+x*(h-r)+r*c,CY+y*(h-r)+r*s,z))
 return out
def square(name,rows,cap,role,col,res):
 return profile(name,[sq(h,rad,z,res,isbox)for h,rad,z,isbox in rows],cap,role,col)
def leaf(name,points,top,width,col,res):
 # Swept pointed cast leaf: three local cross sections triangulate to a convex six-sided crown; no overlay images or flat strip meshes.
 x0,y0,x1,y1=points;dx=x1-x0;dy=y1-y0;le=math.hypot(dx,dy);tx,ty=dx/le,dy/le;nx,ny=-ty,tx
 # Ten perimeter stations; restrained bevel leaves a rounded toe (near) or simplified wedge (far).
 shape=[(.00,0.),(.08,.62),(.24,1.),(.78,.82),(.94,.46),(1.,0.),(.93,-.50),(.66,-.90),(.22,-.88),(.056,-.46)]
 if res<=2:shape=[shape[i]for i in [0,2,3,5,7,8]]
 def lp(sh,half,z):
  return [(CX+x0+dx*(.5+(s-.5)*sh)+nx*w*width*half,CY+y0+dy*(.5+(s-.5)*sh)+ny*w*width*half,z)for s,w in shape]
 return profile(name,[lp(1.,1.,.0936),lp(1.,1.,.0950),lp(.972,.863,top-.0013),lp(.937,.45,top)],'solid','LeafRelief',col)
def diamond(name,rad,width,low,high,col):
 def lp(rd,z):return [(CX+rd*math.cos(math.pi/2*i),CY+rd*math.sin(math.pi/2*i),z)for i in range(4)]
 return profile(name,[lp(rad,low),lp(rad,high-.001),lp(rad-.0015,high),lp(rad-width+.0015,high),lp(rad-width,high-.001),lp(rad-width,low)],'loop','LeafRelief',col)
def join_parts(objs,name):
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=bpy.context.object;o.name=name;manifold(o);physical_uv(o);return o
records={};samples=[];samp_flat=[];all_roles=['ReceiverCastSlab','ReceiverWalkJoint','SeatCast','OuterCasting','CoverFace','LeafRelief']
for tier,res in [('Near',6),('Far',2)]:
 col=bpy.data.collections.new('Actual '+tier+' production geometry');sc.collection.children.link(col);parts=[];receipt={}
 for i,role in enumerate(['CastSlab','WalkJoint']):
  vals=read(foundation/('D-SIDEWALK-001-'+tier+'.glb'))[i];o,rec=cut_stock(*vals,role,col);o.name='Receiver'+role;parts.append(o);receipt[role]=rec
 seat=square('SeatCast',[(.35,.014,-.027,True),(.35,.014,.100,True),(.339,.013,.097,False),(.337,.013,.058,False),(.292,.012,.058,False),(.292,.012,.032,False),(.285,.011,.029,False)],'solid','CastSlab',col,res);parts.append(seat)
 rim=square('OuterCasting',[(.336,.013,.058,False),(.336,.013,.0946,False),(.3348,.012,.0970,False),(.3326,.012,.0989,False),(.316,.010,.0989,False),(.3142,.010,.0975,False),(.313,.010,.0954,False),(.311,.010,.0940,False),(.310,.010,.074,False),(.285,.015,.074,False),(.285,.015,.058,False)],'loop','OuterCasting',col,res);parts.append(rim)
 face=square('CoverFace',[(.3032,.016,.074,False),(.3061,.016,.076,False),(.3061,.016,.0912,False),(.3048,.016,.0933,False),(.3018,.015,.094,False)],'solid','CoverFace',col,res);parts.append(face)
 leaves=[];q=[]
 for rotation in range(4):
  ca,sa=math.cos(rotation*math.pi/2),math.sin(rotation*math.pi/2)
  def rot(x,y):return (x*ca-y*sa,x*sa+y*ca)
  # A four-way civic foliate motif. Matched pairs branch off diagonal stems and stop progressively below the corner. Blank strips retain a legible silhouette in perspective.
  a,b=rot(.055,.055),rot(.245,.245)
  pts=(*a,*b);h=.0992;leaves.append(leaf('Quarter vein '+str(rotation),pts,h,.0065,col,res));q.append((a,b,h))
  for i,(t,wing) in enumerate([(.091,.060),(.123,.076),(.156,.080),(.187,.073),(.216,.054)]):
   for flip in [0,1]:
    x0,y0=t+.005,t+.017;x1,y1=t+.015,t+wing
    if flip:x0,y0,x1,y1=y0,x0,y1,x1
    a,b=rot(x0,y0),rot(x1,y1);h=.0978+(i%3)*.00045;leaves.append(leaf('Folio '+str([rotation,i,flip]),(*a,*b),h,.0077-.00035*i,col,res));q.append((a,b,h))
 leaves.append(diamond('Raised municipal medallion',.051,.009,.0936,.0988,col));leaves.append(diamond('Inner municipal device',.029,.006,.0936,.0975,col))
 relief=join_parts(leaves,'LeafRelief');parts.append(relief)
 if tier=='Near':
  for a,b,h in q:samples.append({'x':CX+(a[0]+b[0])*.5,'z':-(CY+(a[1]+b[1])*.5),'crest':h})
  for f in [.07,.12,.18,.22,.26]:
   for side in [1.,-1.]:samp_flat.append([CX+side*f,-CY+.022]);samp_flat.append([CX-.022,-CY+side*f])
 for o in parts[2:]:
  lightmap(o);o.data.calc_loop_triangles();o.data.calc_tangents(uvmap=o.data.uv_layers[0].name)
 for o in parts:
  o.data.calc_loop_triangles();assert len(o.data.uv_layers)==2
 bpy.ops.object.select_all(action='DESELECT')
 for o in parts:o.select_set(True)
 bpy.context.view_layer.objects.active=parts[0];pp=r/'production'/('Lindenfold-'+tier+'.glb');bpy.ops.export_scene.gltf(filepath=str(pp),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True)
 records[tier]={'actual_receiver_cut_scope':receipt,'native_glb':{'sha256':sha(pp),'bytes':pp.stat().st_size},'source_roles':{o.name:len(o.data.loop_triangles) for o in parts},'original_stock_source_sha256':sha(foundation/('D-SIDEWALK-001-'+tier+'.glb'))}
 if tier=='Far':
  for o in parts:o.hide_render=True;o.hide_set(True)
f=r/'source/Lindenfold-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(f));checks={}
for im in bpy.data.images:
 if im.source=='FILE':
  pp=Path(bpy.path.abspath(im.filepath));assert pp.is_file() and im.packed_file is None and min(im.size)>0,(im.name,str(pp));checks[im.name]=sha(pp)
rec={'name':'Lindenfold Folio Square','asset_id':'D-MANHOLE_COVER-002','static_art':True,'center_x_blender_y':[CX,CY],'native_tiers':records,'receiver_cut_half_width':HW,'leaf_samples':samples,'flat_face_controls':samp_flat,'source_reopened':{'sha256':sha(f),'bytes':f.stat().st_size,'exact_images':checks},'shared_helper_sha256':sha(helper),'tints':materialspec}
(r/'production/Lindenfold-physical-register.json').write_text(json.dumps(rec,indent=2)+'\n');print('LINDENFOLD REOPEN',[(k,v['source_roles'])for k,v in records.items()],checks,flush=True)
