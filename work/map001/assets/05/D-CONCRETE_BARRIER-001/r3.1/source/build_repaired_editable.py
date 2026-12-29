"""Write a genuine fully self-contained Blender Fenwick R3.1 master. In addition to the actual repaired native meshes it uses explicit *world* projection for both positions, normal weights and signed face tangent bases. Standard Blender BOX accidentally selects a local face while receiving a world position on a rotated installation. With this source, a game-style rotated installation needs no transform bake to preserve the finish."""
from pathlib import Path
import sys
i=sys.argv.index('--reference-author');p=Path(sys.argv[i+1]);del sys.argv[i:i+2];code=p.read_text();sentinel='counts={}'
patch='''
# Source material graph in the same world-space convention at arbitrary native or authoring rotations.
for node in list(nt.nodes):
 if node.type not in ('BSDF_PRINCIPLED','OUTPUT_MATERIAL'):nt.nodes.remove(node)
bs=nt.nodes['Principled BSDF'];ng=nt.nodes.new('ShaderNodeNewGeometry');ng.name='World position and shading normal';N=ng.outputs['Normal'];P=ng.outputs['Position']
def put(socket,val):
 if isinstance(val,bpy.types.NodeSocket):nt.links.new(val,socket)
 else:socket.default_value=val
def vm(op,aa,bb=None,label=''):
 n0=nt.nodes.new('ShaderNodeVectorMath');n0.operation=op
 if label:n0.label=label
 put(n0.inputs[0],aa)
 if bb is not None:put(n0.inputs['Scale'] if op=='SCALE' else n0.inputs[1],bb)
 return n0.outputs['Value'] if op in ('DOT_PRODUCT','LENGTH','DISTANCE') else n0.outputs['Vector']
def fm(op,aa,bb=None):
 n0=nt.nodes.new('ShaderNodeMath');n0.operation=op;put(n0.inputs[0],aa)
 if bb is not None:put(n0.inputs[1],bb)
 return n0.outputs[0]
def sep(x):
 n0=nt.nodes.new('ShaderNodeSeparateXYZ');put(n0.inputs[0],x);return list(n0.outputs)
def combine(*xyz):
 n0=nt.nodes.new('ShaderNodeCombineXYZ')
 for j,v1 in enumerate(xyz):put(n0.inputs[j],v1)
 return n0.outputs[0]
def total_vec(items):
 acc=items[0]
 for x1 in items[1:]:acc=vm('ADD',acc,x1)
 return acc
nx,ny,nz=sep(N);px,py,pz=sep(vm('SCALE',P,1/1.4,'Real 1.4 m scan field'));ax,ay,az=[fm('ABSOLUTE',v1)for v1 in (nx,ny,nz)];weight_sum=fm('ADD',fm('ADD',ax,ay),az);weights=[fm('DIVIDE',v1,weight_sum)for v1 in (ax,ay,az)]
sx,sy,sz=[fm('SIGN',v1)for v1 in (nx,ny,nz)];sy=fm('MULTIPLY',sy,-1)
coords=[combine(fm('MULTIPLY',py,sx),pz,0),combine(fm('MULTIPLY',px,sy),pz,0),combine(fm('MULTIPLY',px,sz),py,0)]
tjets=[combine(0,sx,0),combine(sy,0,0),combine(sz,0,0)];mixes={};allnor=[]
for channel in ('BaseColor','NormalGL','Roughness','AO'):
 axes=[]
 for j in range(3):
  tx=nt.nodes.new('ShaderNodeTexImage');tx.name=channel+' world '+('XYZ'[j]);tx.image=bpy.data.images['Concrete040 '+channel];tx.projection='FLAT';tx.extension='REPEAT';put(tx.inputs['Vector'],coords[j]);c=tx.outputs['Color']
  if channel=='NormalGL':
   nr=vm('SUBTRACT',vm('SCALE',c,2.),(1.,1.,1.));xx,yy,zz=sep(nr)
   tang=vm('NORMALIZE',vm('SUBTRACT',tjets[j],vm('SCALE',N,vm('DOT_PRODUCT',N,tjets[j]))));bit=vm('CROSS_PRODUCT',N,tang);shade=total_vec([vm('SCALE',tang,fm('MULTIPLY',xx,.65)),vm('SCALE',bit,fm('MULTIPLY',yy,.65)),vm('SCALE',N,zz)]);allnor.append(vm('SCALE',shade,weights[j]))
  else:axes.append(vm('SCALE',c,weights[j]))
 if axes:mixes[channel]=total_vec(axes)
mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.18;put(mix.inputs[1],mixes['BaseColor']);put(mix.inputs[2],mixes['AO']);put(bs.inputs['Base Color'],mix.outputs['Color']);put(bs.inputs['Roughness'],mixes['Roughness']);put(bs.inputs['Normal'],vm('NORMALIZE',total_vec(allnor),label='Reoriented world-frame NormalGL'));m.name='Fenwick | signed world-metric Concrete040 PBR';m['independent_texture_projections']=12;m['world_position_factor']=1/1.4;m['unchanged_native_optical_art']='Actual native world triplanar and 4 source maps remain unchanged; author implementation is not a GPU parity test.'
'''
assert code.count(sentinel)==1;code=code.replace(sentinel,patch+'\n'+sentinel)
exec(compile(code,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})
