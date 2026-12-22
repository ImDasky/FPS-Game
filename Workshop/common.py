"""Depot workshop. All fabrication coordinates are world millimetres."""
import bpy,sys,random,json,math,hashlib
from math import sin,cos,pi,tau
from mathutils import Vector
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
s=bpy.context.scene
R=random.Random(984)
M=bpy.data.materials
col={}
def newobj(n,d,fam):
 if fam not in col:
  col[fam]=bpy.data.collections.new('Remedy / '+fam+'.909');s.collection.children.link(col[fam])
 o=bpy.data.objects.new('Forge / '+n,d);col[fam].objects.link(o);return o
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
 m=src.copy() if src else M.new(n);m.name='Forge / '+n;m.use_nodes=True;tree=m.node_tree;pos=node('TexCoord').outputs['Object']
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
def scale(vec,f):
 n=node('VectorMath',vec,f);n.operation='MULTIPLY';return n.outputs[0]
def add(a,b):return mathop('ADD',a,b)
def mult(a,b):return mathop('MULTIPLY',a,b)
def sub(a,b):return mathop('SUBTRACT',a,b)
def minimum(a,b):return mathop('MINIMUM',a,b)
def randompos():
 n=node('ObjectInfo').outputs['Random'];return node('VectorMath',pos,mult(n,37)).outputs[0]
def metal(name,c,age=.45,rough=.46,metallic=.5):
 m,b=start(name);color=(*c,1);m.diffuse_color=color
 p=randompos();cloud=noise(3.9,5,p);scuff=noise(76,3,p);fine=noise(391,2,p);runs=noise(28,4,scale(p,(1.5,1.5,.115)))
 surface=mix(cloud,runs,.47)
 scratch=mix(mix(scuff,fine,.45),surface,.49)
 chip=remap(scratch,.72-.091*age,.75-.091*age)
 C=mix(color,remap(surface,.32,.68,1.0-age*.73,1.0+age*.53),1,'MULTIPLY')
 C=mix(C,remap(fine,.29,.71,.63,1.34),.64,'MULTIPLY')
 C=mix(C,(.136,.048,.021,1),chip)
 C=mix(C,(.296,.27,.235,1),remap(scratch,.759-.09*age,.79-.09*age))
 put(b.inputs[0],C);put(b.inputs['Metallic'],metallic)
 put(b.inputs['Roughness'],remap(mix(runs,scuff,.47),.29,.71,rough-.18,rough+.24))
 put(b.inputs['Normal'],bump(fine,.00045,.4,bump(sub(1,chip),.00071,.47)))
 return m
def glass(name,tint,age,depth=.025):
 m,b=start(name);tree.nodes.remove(b)
 out=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
 p=randompos()
 st=node('SeparateXYZ',node('TexCoord').outputs['Generated']).outputs
 dx=minimum(st[0],sub(1,st[0]));dz=minimum(st[2],sub(1,st[2]))
 flow=noise(39,4,scale(p,(1.28,1.28,.1)));speck=noise(638,2,p)
 edge=remap(minimum(dx,dz),.005,.127,1,0)
 rain=remap(mix(flow,speck,.38),.5,.66)
 grime=add(mult(edge,mix(.13,.91,flow)),mult(.48,rain))
 dirt=mult(age,add(grime,mult(remap(st[2],.31,0),.23)))
 # Distant straight lines deform with the waviness of each sheet and the angle of the observer.
 normal=bump(noise(8,3,p),.0032,.24)
 fres=node('Fresnel',1.69,normal).outputs[0]
 bounce=mathop('DIVIDE',mult(2,fres),add(1,fres))
 g=node('BsdfAnisotropic');put(g.inputs['Color'],(.987,.99,1,1));put(g.inputs['Roughness'],add(depth,mult(.24,dirt)));put(g.inputs['Normal'],normal)
 tr=node('BsdfTransparent',(*tint,1))
 film=node('MixShader',bounce,tr.outputs[0],g.outputs[0])
 dust=node('BsdfDiffuse',(.185,.161,.127,1),.74)
 put(out.inputs[0],node('MixShader',mult(dirt,.47),film.outputs[0],dust.outputs[0]).outputs[0])
 m.diffuse_color=(*tint,.28);m['construction']='Parallel thin sheet, two-interface Fresnel, traced gloss, transmission, mineral film'
 return m
def arrange():
 for m in M:
  if not m.use_nodes or not m.name.startswith('Forge /'):continue
  layers={};tr=m.node_tree
  def order(n,j):
   if layers.get(n,-1)>=j:return
   layers[n]=j
   for i in n.inputs:
    for lk in i.links:order(lk.from_node,j+1)
  for n in tr.nodes:
   if n.type=='OUTPUT_MATERIAL':order(n,0)
  rows={}
  for n in list(tr.nodes):
   if n not in layers:tr.nodes.remove(n);continue
   j=layers[n];row=rows.get(j,0);n.location=(-313*j,-row);rows[j]=row+(740 if n.type=='BSDF_PRINCIPLED' else 438)
steel=metal('Blackened steel',(.076,.084,.088),.62,.47,.74)
rust=metal('Dark patina',(.141,.043,.016),.78,.64,.44)
zinc=metal('Pickled zinc',(.361,.374,.362),.64,.438,.69)
nickel=metal('Bright alloy',(.535,.524,.496),.31,.32,.75)
ochre=metal('Saffron',(.725,.329,.03),.69,.44,.23)
teal=metal('Verde',(.028,.132,.134),.59,.56,.34)
iron=metal('Graphite',(.024,.034,.036),.44,.44,.46)
ink=finish('Rubber',(.008,.011,.011),.73,.02,.4)
bone=metal('Old porcelain',(.751,.692,.57),.31,.431,.11)
amber=finish('Warm diffuser',(.97,.573,.243),.38,.05,.13,4.7)
sky=finish('Frosted daylight',(.56,.8,1),.39,.03,.16,3.7)
