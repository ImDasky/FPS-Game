"""Freight A • production study 8. All fabrication coordinates are world millimetres."""
import bpy,sys,random,json,math,hashlib
from math import sin,cos,pi,tau
from mathutils import Vector
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
s=bpy.context.scene
R=random.Random(984)
rec=json.load(open(P.parent/'Forecourt/records/full/candidate.json'))['records']
bounds=json.load(open(P/'records/bounds.json'))
assert hashlib.file_digest(open(bpy.data.filepath,'rb'),'sha256').hexdigest()=='c05cd8ac67675edd214c449322a4bafe1221a18d49f5085d717738ba2c70e540'
M=bpy.data.materials
col={}
def newobj(n,d,fam):
 if fam not in col:
  col[fam]=bpy.data.collections.new('Remedy / '+fam+'.908');s.collection.children.link(col[fam])
 o=bpy.data.objects.new('Mill / '+n,d);col[fam].objects.link(o);return o
def put(slot,v):
 if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,slot)
 elif slot.type=='RGBA' and isinstance(v,(float,int)):slot.default_value=(v,v,v,1)
 else:slot.default_value=v
def node(k,*args):
 n=tree.nodes.new('ShaderNode'+k)
 for i,v in enumerate(args):
  if v is not None:put(n.inputs[i],v)
 return n
def mathop(k,*args):
 n=node('Math',*args);n.operation=k;return n.outputs[0]
def mix(a,b,fac,op='MIX'):
 n=node('MixRGB',fac,a,b);n.blend_type=op;return n.outputs[0]
def remap(v,a,b,x=0,y=1):return node('MapRange',v,a,b,x,y).outputs[0]
def noise(size,detail=4,p=None):
 n=node('TexNoise',pos if p is None else p);n.inputs['Scale'].default_value=size;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.64;return n.outputs[0]
def bump(v,h,strength,base=None):
 n=node('Bump',strength,h,v);put(n.inputs['Normal'],base) if base is not None else None
 return n.outputs[0]
def start(n,src=None):
 global tree,pos
 m=src.copy() if src else M.new(n);m.name='Mill / '+n;m.use_nodes=True;tree=m.node_tree;pos=node('NewGeometry').outputs['Position']
 return m,next((n for n in tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
def feed(b,slot):
 i=b.inputs[slot];v=i.links[0].from_socket if i.is_linked else i.default_value
 return tuple(v) if isinstance(v,bpy.types.bpy_prop_array) else v
def finish(n,c,r=.52,met=.2,wear=.55,emit=0):
 m,b=start(n);C=(*c,1);m.diffuse_color=C
 a=noise(5);f=noise(166,3)
 sh=mix(C,remap(a,.27,.73,1-wear,1+wear),1,'MULTIPLY')
 put(b.inputs[0],mix(sh,remap(f,.29,.71,.64,1.24),wear,'MULTIPLY'))
 put(b.inputs['Metallic'],met);put(b.inputs['Roughness'],remap(f,.27,.72,r-.16,r+.16))
 put(b.inputs['Normal'],bump(f,.00052,wear*.67))
 if emit:put(b.inputs['Emission Color'],C);put(b.inputs['Emission Strength'],emit)
 return m
steel=finish('Blued steel',(.075,.096,.103),.42,.73)
rust=finish('Oxide',(.135,.048,.019),.7,.27,.84)
zinc=finish('Galvanised',(.37,.396,.375),.46,.72,.73)
nickel=finish('Rubbed edges',(.56,.52,.42),.31,.81,.35)
ochre=finish('Old signal yellow',(.75,.35,.039),.46,.22)
teal=finish('Machine green',(.029,.162,.168))
iron=finish('Gunmetal',(.019,.026,.027),.46,.53)
coat=finish('Oxide primer',(.32,.078,.033),.61,.2)
bone=finish('Enamel',(.78,.72,.53),.47,.11,.32)
ink=finish('Carbon',(.013,.012,.009),.78,0,.26)
card=finish('Manila',(.64,.46,.255),.81,0,.46)
cement=finish('Schist',(.19,.176,.16),.82,0,.66)
amber=finish('Tungsten',(.96,.57,.235),.39,.1,.08,2.4)
sky=finish('Daylight',(.36,.58,.74),.4,.1,.13,1.35)
# Compatible shader copies. Keep the parent UVs, packed maps and normal response where present.
def vary(src,k):
 m,b=start(k,src);a=noise(8);fine=noise(210,2);mid=noise(52,4)
 color=feed(b,0);rough=feed(b,'Roughness');metal=feed(b,'Metallic')
 normal=feed(b,'Normal') if b.inputs['Normal'].is_linked else None
 if k=='larch':
  def tex(name):
   im=bpy.data.images.load(str(P/(name+'.png')));im.pack()
   if name=='tooling':im.colorspace_settings.name='Non-Color'
   t=node('TexImage');t.image=im;return t.outputs[0]
  color=tex('larch');chan=node('SeparateColor',tex('tooling'))
  rough=chan.outputs[1];normal=bump(chan.outputs[0],.0016,.66);metal=.015
  color=mix(color,remap(node('ObjectInfo').outputs['Random'],0,1,.68,1.29),1,'MULTIPLY')
 elif k in ('deck','concrete'):
  color=mix(color,(.19,.18,.16,1),.37)
  normal=bump(mid,.0018,.43,normal)
  rough=remap(mid,.25,.75,.52,.91)
 elif k=='roof':
  color=mix(color,(.21,.25,.25,1),.66)
  rough=remap(mid,.25,.75,.37,.77)
 if k in ('paint','galvanic','larch','cabinet'):
  # Two four-sided corner fields, interpolated in metres. Their minimum gives the nearest cut edge.
  attrs=[]
  for name in ('Near','Far'):
   attr=node('Attribute');attr.attribute_name='Mill '+name
   v=node('SeparateXYZ',attr.outputs['Vector'])
   attrs.append(mathop('MINIMUM',v.outputs[0],v.outputs[1]))
  dist=mathop('MINIMUM',*attrs)
  chip=mix(mix(mid,fine,.47),a,.23)
  w=.003 if k=='cabinet' else .008
  rise=mathop('ADD',chip,remap(dist,0,w,.218,0))
  cut=remap(rise,.716,.75);edge=remap(rise,.64,.69)
  if k=='larch':
   color=mix(color,(.43,.252,.102,1),edge);color=mix(color,(.112,.049,.015,1),cut)
  else:
   color=mix(color,(.155,.052,.018,1) if k!='galvanic' else (.12,.091,.067,1),edge)
   color=mix(color,(.349,.307,.246,1),cut)
   rough=mix(rough,.34,cut);metal=mix(metal,.79,cut)
  normal=bump(edge,.00045,.32,normal)
  tree.nodes[normal.node.name].invert=True
 color=mix(color,remap(a,.25,.75,.67,1.25),.74,'MULTIPLY')
 color=mix(color,remap(fine,.28,.72,.55,1.36),.53,'MULTIPLY')
 put(b.inputs[0],color);put(b.inputs['Metallic'],metal)
 put(b.inputs['Roughness'],mix(rough,remap(fine,.27,.73,.23,.89),.26))
 put(b.inputs['Normal'],bump(fine,.00068,.32,normal))
 return m
def fields(o,wood):
 d=o.data
 a,b=[d.attributes.new('Mill '+n,'FLOAT_VECTOR','CORNER') for n in ('Near','Far')]
 a=d.attributes['Mill Near'];b=d.attributes['Mill Far']
 if wood:
  uv=d.uv_layers.active
  if not uv:uv=d.uv_layers.new()
  a=d.attributes['Mill Near'];b=d.attributes['Mill Far']
 v=np.array([o.matrix_world@p.co for p in d.vertices])
 for face in d.polygons:
  points=v[list(face.vertices)];length=np.ptp(points,axis=0);axes=length.argsort()[::-1][:2]
  if length[axes[1]]<.000001:continue
  st=points[:,axes]-points[:,axes].min(0);mx=st.max(0)
  off=np.array([R.random()*max(0,1.273-mx[0]),R.random()*max(0,1.531-mx[1])])
  for i,p in zip(face.loop_indices,st):
   a.data[i].vector=(*p,0);b.data[i].vector=(*(mx-p),0)
   if wood:uv.data[i].uv=(p+off)/[1.28,1.536]
cache={}
for n,info in sorted(rec.items()):
 o=s.objects[n];fam=info['family'];sh=info['sheet']
 if fam=='masonry' or o.type!='MESH' or not o.data.materials:continue
 mat=o.data.materials[0];k=None
 if sh=='wood':k='larch'
 elif sh=='deck':k='deck'
 elif sh in ['fuel','yellow','steel','zinc','oxide','wall','pale','hazard','rubber','locker'] and mat.name=='Foundry / stock':
  k='roof' if n.startswith(('Monitor','Cooler','Corrugated','Adjoining','Ribs','Rolling steel','Raised seam')) else ('galvanic' if sh in ['zinc','steel'] else 'paint')
  if len(o.data.vertices)!=8:k='scale'
 elif fam=='concrete' and mat.name in ('Registered / pier','Proof / concrete'):k='concrete'
 elif fam in ('switch','meter','room','office trim','window','signs','lining','lights','structure','services','barriers','vents','context') and mat.name in ('Proof / body','Proof / grip','Proof / lip','Proof / tin','Proof / alu','Proof / putty','Shop / Return paint','Shop / Worn nickel','Shop / Ivory enamel','edge','iron','slate','blue','Foundry / Hot dipped','Foundry / Black sheeting','Foundry / Contact edge'):
  k='cabinet' if len(o.data.vertices)==8 else 'scale'
 if not k or not mat.use_nodes or not any(t.type=='BSDF_PRINCIPLED' for t in mat.node_tree.nodes):continue
 if o.data.users>1:o.data=o.data.copy()
 if k in ('paint','galvanic','cabinet','larch'):fields(o,k=='larch')
 key=(mat.name,k)
 if key not in cache:cache[key]=vary(mat,k)
 o.data.materials[0]=cache[key]
 if k=='larch':o['sheet_mapping']='larch / 0.5 mm'
# Batch small solid parts by assembly, stock and eased edge radius
batches={}
def group(f,n):global fam,part;fam=f;part=n
def mesh(mat,verts,faces,bevel=0):
 vs,fs=batches.setdefault((fam,part,mat,bevel),([],[]));i=len(vs)
 vs.extend([tuple(Vector(v)*.001) for v in verts]);fs.extend([tuple(i+k for k in f) for f in faces])
def box(m,x,y,z,w,d,h,b=0,ang=0):
 mesh(m,[(x+i*w*.5*cos(ang)-j*d*.5*sin(ang),y+j*d*.5*cos(ang)+i*w*.5*sin(ang),z+k*h*.5) for k in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],b)
def turn(m,p,q,profile,N=24):
 a=Vector(p);v=(Vector(q)-a).normalized();u=v.orthogonal().normalized();w=v.cross(u);vs=[];fs=[]
 for h,r in profile:
  for j in range(N):vs.append(a+h*v+r*(u*cos(j*tau/N)+w*sin(j*tau/N)))
 for k in range(len(profile)):
  for j in range(N):
   i=k*N;l=(k+1)%len(profile)*N
   fs.append((i+j,i+(j+1)%N,l+(j+1)%N,l+j))
 mesh(m,vs,fs)
def rod(m,p,q,r,N=12):
 a=Vector(p);v=Vector(q)-a;u=v.orthogonal().normalized();w=v.normalized().cross(u)
 mesh(m,[a+v*k+r*(u*cos(j*tau/N)+w*sin(j*tau/N)) for k in (0,1) for j in range(N)],[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
def line(m,pts,r,N=10):
 for a,b in zip(pts,pts[1:]):rod(m,a,b,r,N)
def ring(m,p,q,r,t,h,N=40):
 turn(m,p,q,[(0,r),(h,r),(h,r-t),(0,r-t)],N)
def title(m,x,y,z,txt,size,rot=0,scale=1):
 d=bpy.data.curves.new(txt,'FONT');d.body=txt;d.align_x='CENTER';d.align_y='CENTER';d.size=size*.001;d.extrude=.00024;d.resolution_u=6;d.materials.append(m)
 o=newobj(part+' '+txt,d,fam);o.location=Vector((x,y,z))*.001;o.rotation_euler=(pi/2,0,rot);o.scale.x=scale
def flush():
 for (f,n,m,r),(vs,fs) in batches.items():
  d=bpy.data.meshes.new(n);d.from_pydata(vs,[],fs);d.materials.append(m);d.update()
  o=newobj(n,d,f)
  if r:
   mod=o.modifiers.new('Rolled edge','BEVEL');mod.width=r*.001;mod.segments=2;mod.harden_normals=True
 batches.clear()
for fn in ['bays','street','hardware']:
 path=P/(fn+'.py')
 exec(compile(path.read_text(),str(path),'exec'))
 flush()
# Store inspection cameras in the working file, leaving the original cameras unchanged.
exec(compile((P/'views.py').read_text().split('phase,width,count')[0],'views.py','exec'))
s.camera=s.objects['View / yard']
s['review']='HOLD • 03.5 • Mill'
s.render.filepath='//plates/yard-user.png'
s.render.resolution_x=1280;s.render.resolution_y=800
for m in M:
 if not m.use_nodes or not m.name.startswith(('Mill /','Shop / Foundry glass','Shop / Dispatch • glazing')):continue
 layers={};tree=m.node_tree
 def order(n,j):
  if layers.get(n,-1)>=j:return
  layers[n]=j
  for i in n.inputs:
   for l in i.links:order(l.from_node,j+1)
 for n in tree.nodes:
  if n.type=='OUTPUT_MATERIAL':order(n,0)
 rows={}
 for n in list(tree.nodes):
  if n not in layers:tree.nodes.remove(n);continue
  j=layers[n];row=rows.get(j,0);n.location=(-340*j,-row);rows[j]=row+(740 if n.type=='BSDF_PRINCIPLED' else 490)
for n in rec:
 if s.objects[n].hide_render:s.objects[n].hide_viewport=True

s['Study']='Freight A • Mill | 03.5 | HOLD for visual and motion review'
if 'draft' in sys.argv:
 sys.argv[sys.argv.index('--')+1:] = ['draft','720','6']+sys.argv[sys.argv.index('draft')+1:]
 exec(compile((P/'views.py').read_text(),'views.py','exec'))
else:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-A-Mill.blend'),compress=True)
