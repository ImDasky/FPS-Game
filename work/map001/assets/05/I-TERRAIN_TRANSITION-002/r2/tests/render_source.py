"""Inspect the REAL imported Godot triangles and UVs through Blender Cycles CPU. Same camera normal-off controls. Native frame/GPU not claimed."""
from pathlib import Path
import json,sys,math
import bpy,numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];E=r/'evidence';P=r/'previews';T=r/'source/textures';A=r.parent/'sources/donors/stage-asphalt';P.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=48;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
sc.render.resolution_x=740;sc.render.resolution_y=480;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Neutral open-sky diffuse fill');sc.world.use_nodes=True
b=sc.world.node_tree.nodes.get('Background');b.inputs['Color'].default_value=(.73,.80,.93,1.);b.inputs['Strength'].default_value=.46
def simple(name,c,R):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1.);bs.inputs['Roughness'].default_value=R;return m
def asset_mat(name,paths,normal_strength,pack):
 m=simple(name,(.4,.4,.4),.8);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 def tex(p,s):
  n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p));n.image.colorspace_settings.name=s;n.extension='EXTEND' if pack else 'REPEAT';n.interpolation='Linear';return n
 color=tex(paths[0],'sRGB');normal=tex(paths[1],'Non-Color');rough=tex(paths[2],'Non-Color')
 nt.links.new(color.outputs['Color'],bs.inputs['Base Color'])
 if pack:
  split=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(rough.outputs['Color'],split.inputs['Color']);nt.links.new(split.outputs['Green'],bs.inputs['Roughness'])
 else:nt.links.new(rough.outputs['Color'],bs.inputs['Roughness'])
 # Actual physical contact comes from the mesh/path tracer. The independent AO source remains native; no baked dark stripe is painted on.
 n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=normal_strength;nt.links.new(normal.outputs['Color'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],bs.inputs['Normal'])
 return m
mat=[asset_mat('Exact established Asphalt033',[A/('Asphalt033_2K-PNG_'+s+'.png') for s in ['Color','NormalGL','Roughness']],.75,False),asset_mat('Single native-scale worn mineral edge',[T/('gravel_edge_'+n+'.png') for n in ['color','normal_gl','orm']],.78,True)]
gray=simple('Neutral clay / absolutely no textures or normal map',(.38,.37,.35),.79);base=simple('Inspection stand only',(.17,.186,.193),.86)
def rot(v):return (v[0],-v[2],v[1])
def model(kind):
 o=[]
 for i,s in enumerate(json.loads((E/('Near-'+kind+'.json')).read_text())):
  vs=[rot(v) for v in s['p']];norm=np.asarray([rot(v) for v in s['n']]);ix=np.asarray(s['i'],dtype=int).reshape(-1,3)[:,[0,2,1]];me=bpy.data.meshes.new(kind+' surface '+str(i));me.from_pydata(vs,[],ix.tolist());me.update()
  ids=np.empty(len(me.loops),dtype=np.int32);me.loops.foreach_get('vertex_index',ids);uv=np.asarray(s['uv'])[ids].copy();uv[:,1]=1-uv[:,1];me.uv_layers.new(name='Registered native UV').data.foreach_set('uv',uv.astype('float32').reshape(-1))
  for poly in me.polygons:poly.use_smooth=True
  me.normals_split_custom_set([tuple(v) for v in norm[ids]]);obj=bpy.data.objects.new(kind+(' actual hard pavement' if i==0 else ' actual compact earth'),me);sc.collection.objects.link(obj);me.materials.append(mat[i]);o.append(obj)
 return o
mods={k:model(k) for k in ['native','no-hard-lip','macro-only','no-breakout']}
bpy.ops.mesh.primitive_plane_add(size=180,location=(1.,1.,-.1365));stage=bpy.context.object;stage.name="Unrelated neutral inspection stand, not game geometry";stage.data.materials.append(base)
lamp=bpy.data.lights.new('14.5 degree broad daylight','SUN');lamp.energy=2.34;lamp.angle=.073;lamp.color=(1.,.966,.91);key=bpy.data.objects.new('Directional key',lamp);sc.collection.objects.link(key)
def light(direction):key.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler()
light((-1.55,.50,-.423))
cam=bpy.data.cameras.new('Source inspection camera');cam.clip_start=.009;cam.clip_end=180;o=bpy.data.objects.new('Camera',cam);sc.collection.objects.link(o);sc.camera=o
icam=(1.78,.49,.27);iat=(1.238,.909,-.011)
jobs=[
 ('10-breakout-smoke-clay',(1.68,.581,.164),(1.187,.877,-.008),53,'native',True,False),
 ('11-matched-clay-no-breakout',(1.68,.581,.164),(1.187,.877,-.008),53,'no-breakout',True,False),
 ('01-actual-eroded-shoulder-close',icam,iat,44,'native',False,False),
 ('12-breakout-scan-under-rake',(1.68,.581,.164),(1.187,.877,-.008),53,'native',False,False),
 ('02-matched-true-clay',icam,iat,44,'native',True,False),
 ('03-matched-physical-lip-removed',icam,iat,44,'no-hard-lip',True,False),
 ('04-true-module-standing',(2.38,-1.38,1.57),(1.04,.96,-.015),33,'native',False,False),
 ('05-source-rock-and-dirt-grazing',(1.83,1.32,.088),(1.45,1.115,-.017),41,'native',False,True),
 ('06-source-clay-mineral-relief',(1.83,1.32,.088),(1.45,1.115,-.017),41,'native',True,True),
 ('07-control-mineral-relief-removed',(1.83,1.32,.088),(1.45,1.115,-.017),41,'macro-only',True,True),
 ('08-inspection-opposite-corner',(.49,2.35,.77),(1.31,1.02,-.013),38,'native',False,True),
]
selected=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for title,loc,aim,lens,which,isgray,reverse in jobs:
 if selected and title[:2] not in selected:continue
 for kind,objs in mods.items():
  for ob in objs:ob.hide_render=kind!=which
 sc.view_layers[0].material_override=gray if isgray else None
 light((.75,-.92,-.311) if reverse else (-1.55,.50,-.423))
 o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
 sc.render.filepath=str(P/(title+'.png'));bpy.ops.render.render(write_still=True);print('REAL_SOURCE_RENDER',title,flush=True)
