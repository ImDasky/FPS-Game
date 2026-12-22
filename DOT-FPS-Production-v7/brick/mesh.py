"""Loaded by views.py in Blender."""
root=here/kind
meta=json.loads((root/'model.json').read_text())
with open(root/'mesh.f32','rb') as fh:
    nz,nx=np.fromfile(fh,dtype='<u4',count=2)
    yy=np.fromfile(fh,dtype='<f4').reshape(nz,nx)
x0,z0,wx,wz=meta['params']['patch_mm']
xx,zz=np.meshgrid(np.linspace(x0,x0+wx,nx,dtype='f'),np.linspace(z0,z0+wz,nz,dtype='f'))
xyz=np.stack([xx,-yy,zz],axis=-1).reshape(-1,3)/1000
indices=np.arange(nx*nz,dtype='i').reshape(nz,nx)[:-1,:-1].flatten()
quads=(indices[:,None]+np.array([0,1,nx+1,nx],dtype='i')).reshape(-1)
mesh=bpy.data.meshes.new('Fired brick + bedding compound • relief master')
mesh.vertices.add(len(xyz));mesh.vertices.foreach_set('co',xyz.ravel())
mesh.loops.add(len(quads));mesh.loops.foreach_set('vertex_index',quads)
mesh.polygons.add(len(indices));mesh.polygons.foreach_set('loop_start',np.arange(len(indices),dtype='i')*4)
mesh.polygons.foreach_set('use_smooth',np.ones(len(indices),dtype='?'))
mesh.update(calc_edges=True)
ob=bpy.data.objects.new('Depot 03 • Bonded face • study',mesh)
bpy.context.scene.collection.objects.link(ob)
layer=mesh.uv_layers.new(name='FaceProjection')
rows,cols=meta['sample_shape']
uv=np.stack([((xx-x0)/wx*(cols-1)+.5)/cols,((zz-z0)/wz*(rows-1)+.5)/rows],axis=-1).reshape(-1,2)
layer.data.foreach_set('uv',uv[quads].ravel())
mesh.update()
assert len(mesh.polygons)==(nx-1)*(nz-1) and mesh.polygons[10].normal.y<0
m=bpy.data.materials.new('Weathered red clay   /   warm lime joints')
m.use_nodes=True;mesh.materials.append(m)
N=m.node_tree.nodes;L=m.node_tree.links.new
bs=N.get('Principled BSDF');bs.location=(50,290)
N.get('Material Output').location=(385,290)
def tex(label,y,data=True):
    t=N.new('ShaderNodeTexImage')
    t.image=bpy.data.images.load(str(root/(label+'.png')))
    t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'
    t.image.pack();t.location=(-680,y);t.label=label;t.extension='EXTEND'
    return t.outputs['Color']
L(tex('fired-clay',470,False),bs.inputs['Base Color'])
L(tex('roughness',150),bs.inputs['Roughness'])
bs.inputs['Specular IOR Level'].default_value=.36
b=N.new('ShaderNodeBump');b.location=(-302,-145);b.label='Residual detail  •  3 mm full range'
b.inputs['Distance'].default_value=.003;b.inputs['Strength'].default_value=.82
L(tex('micro',-175),b.inputs['Height'])
L(b.outputs[0],bs.inputs['Normal'])
del indices,quads,xyz,xx,zz,yy,uv
# Switch steep flanks to object-space grain to limit planar texture stretching.
g=N.new('ShaderNodeNewGeometry');g.location=(-1610,-625)
sep=N.new('ShaderNodeSeparateXYZ');sep.location=(-1360,-620);L(g.outputs['Normal'],sep.inputs[0])
a=N.new('ShaderNodeMath');a.operation='ABSOLUTE';a.location=(-1150,-616);L(sep.outputs['Y'],a.inputs[0])
rmp=N.new('ShaderNodeMapRange');rmp.location=(-909,-636);L(a.outputs[0],rmp.inputs[0])
for j,n in enumerate([.25,.78,.84,0]):rmp.inputs[j+1].default_value=n
coord=N.new('ShaderNodeTexCoord');coord.location=(-1600,-1176)
noise=N.new('ShaderNodeTexNoise');noise.location=(-1250,-1170);L(coord.outputs['Object'],noise.inputs[0])
noise.inputs['Scale'].default_value=950;noise.inputs['Detail'].default_value=3.2
r=N.new('ShaderNodeValToRGB');r.location=(-895,-1034)
r.color_ramp.elements[0].position=.05;r.color_ramp.elements[0].color=(.05,.022,.013,1)
r.color_ramp.elements[1].position=.93;r.color_ramp.elements[1].color=(.44,.239,.139,1)
L(noise.outputs[0],r.inputs[0])
mix=N.new('ShaderNodeMixRGB');mix.location=(-266,470);L(rmp.outputs[0],mix.inputs[0])
L(bs.inputs['Base Color'].links[0].from_socket,mix.inputs[1]);L(r.outputs[0],mix.inputs[2]);L(mix.outputs[0],bs.inputs['Base Color'])
h=N.new('ShaderNodeMixRGB');h.location=(-434,-566);L(rmp.outputs[0],h.inputs[0])
L(b.inputs['Height'].links[0].from_socket,h.inputs[1]);L(noise.outputs[0],h.inputs[2]);L(h.outputs[0],b.inputs['Height'])
