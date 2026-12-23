from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Vector
root=Path(__file__).resolve().parents[1]; out=root/'native-preview';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.01;sc.cycles.max_bounces=3;sc.cycles.seed=17
sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=1056;sc.render.resolution_y=792;sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.image_settings.color_depth='8';sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.35
world=bpy.data.worlds.new('Controlled studio');world.use_nodes=True;sc.world=world;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.18,.18,.18,1)
def plain(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=c;bs=m.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;return m
mat=plain('MAT_URB_Wood_Utility_001',(.48,.48,.48,1),.55);n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n['Principled BSDF'];bs.inputs['Metallic'].default_value=0;bs.inputs['IOR'].default_value=1.48
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=n.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(root/'production'/'textures'/f'TEX_URB_Wood_Utility_001_{role}.png'));t.image.colorspace_settings.name=space;t.extension='REPEAT'
 if role=='NormalGL':
  q=n.new('ShaderNodeNormalMap');l.new(t.outputs['Color'],q.inputs['Color']);l.new(q.outputs['Normal'],bs.inputs['Normal'])
 else:l.new(t.outputs['Color'],bs.inputs[target])
clay=plain('Neutral clay no textures no normal',(.48,.48,.48,1),.78)
def mesh(name,vs,fs,material,uv_size=2.0):
 m=bpy.data.meshes.new(name);m.from_pydata(vs,[],fs);m.update();uv=m.uv_layers.new(name='Metre locked UV')
 for lp in m.loops:
  co=m.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(co.x/uv_size,co.z/uv_size)
 o=bpy.data.objects.new(name,m);sc.collection.objects.link(o);m.materials.append(material)
 return o
tile=mesh('2.0 metre utility wooden planks PBR A',[(0,0,0),(2.0,0,0),(2.0,0,2.0),(0,0,2.0)],[(0,1,2,3)],mat);tiles=[tile]
for col,row in [(1,0),(0,1),(1,1)]:
 o=bpy.data.objects.new('Exact linked tile %d %d'%(col,row),tile.data);sc.collection.objects.link(o);o.location=(2.0*col,0,2.0*row);tiles.append(o)
# Real source image decoded in Blender, exact height grid generated from source data by numpy prior to Blender.
h=np.load(root/'source'/'coupon-height.npy');rows,cols=h.shape;pitch=2/2048;spanx=(cols-1)*pitch;spanz=(rows-1)*pitch;origin=620*pitch;originz=(2047-1150)*pitch;median=float(np.median(h[h>.88]))
verts=[(origin+i*pitch,-.0143*(float(h[j,i])-median),originz+j*pitch) for j in range(rows) for i in range(cols)]
faces=[(j*cols+i,j*cols+i+1,(j+1)*cols+i+1,(j+1)*cols+i) for j in range(rows-1) for i in range(cols-1)]
coupon=mesh('Registered finite-valley gray height coupon, not an open deck',verts,faces,clay)
for po in coupon.data.polygons:po.use_smooth=True
flat=mesh('Exact flat wrong control',[(origin,0,originz),(origin+spanx,0,originz),(origin+spanx,0,originz+spanz),(origin,0,originz+spanz)],[(0,1,2,3)],clay)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.47,location=(.7,0,.7));sphere=bpy.context.object;sphere.name='PBR sphere';sphere.data.materials.append(mat)
for p in sphere.data.polygons:p.use_smooth=True
def area(name,pos,target,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Key',(1,-3,3),(1,0,1.2),275,2);fill=area('Fill',(3,-2.5,1.8),(1,0,1.2),100,2)
camd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',camd);sc.collection.objects.link(cam);sc.camera=cam;camd.clip_start=.015
def shot(name,loc,target,focal,show,keypos,keypower,keysize,fillpower,amb):
 for ob in tiles+[coupon,flat,sphere]:ob.hide_render=ob not in show
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=focal
 key.location=keypos;key.rotation_euler=(Vector(target)-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=keypower;key.data.size=keysize;fill.data.energy=fillpower;world.node_tree.nodes['Background'].inputs['Strength'].default_value=amb
 sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-four-tile-neutral',(2.8,-6.5,2.0),(2.0,0,2.0),42,tiles,(1,-3,3),500,2,150,.35)
shot('02-sphere-neutral',(1,-2.2,.9),(.7,0,.7),52,[sphere],(1,-2.1,2.2),250,1.2,75,.28)
shot('03-flat-neutral',(1.0,-3.0,1.0),(1.0,0,1.0),52,[tile],(1,-2.6,2.4),380,2,110,.30)
shot('04-close-bright',(.52,-.75,1.1),(.815,0,1.045),62,[tile],(.2,-1.5,1.8),480,1.2,90,.3)
shot('05-close-low',(.52,-.75,1.1),(.815,0,1.045),62,[tile],(.2,-1.5,1.8),100,1.2,30,.14)
shot('06-coupon-physical-clay',(.60,-.34,1.11),(.815,0,1.045),60,[coupon],(.24,-.18,1.07),35,.18,0,.10)
shot('07-coupon-flat-clay',(.60,-.34,1.11),(.815,0,1.045),60,[flat],(.24,-.18,1.07),35,.18,0,.10)
shot('08-coupon-physical-reverse',(.60,-.34,1.11),(.815,0,1.045),60,[coupon],(1.36,-.22,1.07),35,.18,0,.10)
shot('09-coupon-flat-reverse',(.60,-.34,1.11),(.815,0,1.045),60,[flat],(1.36,-.22,1.07),35,.18,0,.10)
for ob in tiles:ob.hide_render=False
for ob in [sphere,coupon,flat]:ob.hide_render=True
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source'/'K-WOOD-001-R2-Utility-Editable.blend'))
(root/'evidence/blender-proof.json').write_text(json.dumps({'renderer':'Cycles CPU96 adaptive, actual source data, no native graphics','tile_m':2,'coupon_pitch_mm':pitch*1000,'coupon_span_m':[spanx,spanz],'vertices':len(coupon.data.vertices),'authored_depth_mm':14.3,'scope':'actual finite source-registered continuous valleys, no through-open board/underside or vendor depth calibration claim','images':sorted(p.name for p in out.glob('*.png'))},indent=2))
