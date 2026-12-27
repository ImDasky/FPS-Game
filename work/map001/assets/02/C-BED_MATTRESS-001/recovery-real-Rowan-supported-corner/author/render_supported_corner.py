"""Matched actual source with genuine complete floor geometry. Uses existing source-stage camera/lights unchanged; replaces only the explicit studio datum with 4 native original parquet modules. Can produce a separate wider source view without mislabeling it as the matched control."""
import runpy,sys,math,json
from pathlib import Path
import numpy as np,bpy
from mathutils import Vector,Matrix
ix=sys.argv.index('--');r,old,bed=map(lambda x:Path(x).resolve(),sys.argv[ix+1:ix+4]);wide=len(sys.argv)>ix+4 and sys.argv[ix+4]=='wide';sys.argv=sys.argv[:ix+1]+[str(old),str(bed)]
source=old/'author/render_room_fixture.py';text=source.read_text();defer='bpy.ops.render.render(write_still=True)';assert text.count(defer)==1
# Defer exporting that old observation until the genuine replacement geometry is installed. Original authored file is unchanged.
g={'__file__':str(source),'__name__':'source_stage_before_observation'};exec(compile(text.replace(defer,'None  # observation deferred'),str(source),'exec'),g)
s=g['s'];ntmake=g['make'];tx=g['tx'];normal=g['normal'];registered=json.load(open(r/'proof/real-arrays/native-floor-geometry-register.json'));host=r/'host'
# G->Blender right-handed vector transform, same as original room and rooted asset imports.
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def T(j):
 return Matrix(((j[0][0],j[1][0],j[2][0],j[3][0]),(j[0][1],j[1][1],j[2][1],j[3][1]),(j[0][2],j[1][2],j[2][2],j[3][2]),(0,0,0,1)))
false_ground=[o for o in bpy.data.objects if o.type=='MESH' and any(m and m.name=='Neutral plane (not part of bed)'for m in o.data.materials)]
assert len(false_ground)==1; bpy.data.objects.remove(false_ground[0],do_unlink=True)
def channel(nt,c,ch):
 sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(c,sep.inputs[0]);return [sep.outputs['Red'],sep.outputs['Green'],sep.outputs['Blue']][ch]
for nm,e in registered['assets'].items():
 raw=(r/'proof/real-arrays'/(nm+'.bin')).read_bytes();n=e['vertices'];i=e['indices'];v=np.frombuffer(raw,np.dtype('<f4'),n*3,0).reshape(-1,3);N=np.frombuffer(raw,np.dtype('<f4'),n*3,n*12).reshape(-1,3);uv=np.frombuffer(raw,np.dtype('<f4'),n*2,n*24).reshape(-1,2);j=np.frombuffer(raw,np.dtype('<i4'),i,n*32).reshape(-1,3)[:,[0,2,1]];assert i*4+n*32==len(raw)
 # Native local coordinates are retained on the mesh, so the same complete imported mesh can be instanced with matrix C @ native global.
 me=bpy.data.meshes.new('Actual Godot '+nm);me.from_pydata(v.tolist(),[],j.tolist());me.update();uvlay=me.uv_layers.new(name='Native primary coordinates');ids=np.array([l.vertex_index for l in me.loops]);coords=uv[ids].copy();coords[:,1]=1.-coords[:,1];uvlay.data.foreach_set('uv',coords.ravel());me.polygons.foreach_set('use_smooth',[True]*len(me.polygons));me.normals_split_custom_set_from_vertices(N.tolist())
 mat,bs,nt=ntmake('Original Godot-fitted '+nm,tuple(e['albedo']),e['roughness']);tex=e['textures'];ln=nt.links
 if tex.get('albedo_texture'):
  def path(k):return host/tex[k].removeprefix('res://')
  color=tx(nt,path('albedo_texture'),'sRGB')
  if tex.get('ao_texture'):
   # Native AO is an ambient term; conventional modest cavity modulation here matches the underlying source inspection setup. Not Godot illumination.
   m=nt.nodes.new('ShaderNodeMixRGB');m.blend_type='MULTIPLY';m.inputs[0].default_value=.35;ln.new(color,m.inputs[1]);ln.new(channel(nt,tx(nt,path('ao_texture'),'Non-Color'),e['ao_channel']),m.inputs[2]);color=m.outputs[0]
  ln.new(color,bs.inputs['Base Color'])
  if tex.get('roughness_texture'):ln.new(channel(nt,tx(nt,path('roughness_texture'),'Non-Color'),e['rough_channel']),bs.inputs['Roughness'])
  if tex.get('normal_texture'):normal(nt,tx(nt,path('normal_texture'),'Non-Color'),bs,e['normal_scale'])
 me.materials.append(mat)
 for name,bay in registered['bays'].items():
  ob=bpy.data.objects.new(nm+' '+name,me);bpy.context.collection.objects.link(ob);ob.matrix_world=C @ T(bay) @ T(e['local_transform'])
if wide:
 eye=g['eye'];eye.location=g['C']((-2.56,1.57,-3.75));g['aim'](eye,g['C']((-.91,.43,-.92)));g['cam'].lens=35;s.render.filepath=str(r/'previews/actual-room-context-wide.png')
else:s.render.filepath=str(r/'previews/actual-same-camera-parquet-room.png')
s.cycles.samples=144;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;bpy.ops.render.render(write_still=True);print('TRUE_SUPPORTED_ROOM',len(registered['bays']),registered['assets']['NearParquet']['indices']//3,s.render.filepath,flush=True)
