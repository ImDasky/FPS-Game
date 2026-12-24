"""Actual Blender proof only. Mesh and texture bytes are the same source ingested by Godot.
Invoked: blender -b -Y -t 3 --python author/render_ticket.py [-- beauty,clay_graze,...].
No postpaint; metric scale, Blender Z-up import from the OBJ's Godot Y-up coordinates.
"""
from pathlib import Path
import bpy,math,sys,json,hashlib
from mathutils import Vector
D=Path(__file__).resolve().parents[1]; A=D/'production'; P=D/'previews'; P.mkdir(exist_ok=True)
wanted=(sys.argv[sys.argv.index('--')+1].split(',') if '--' in sys.argv else None)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=160
s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.seed=404;s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.006;s.render.threads_mode='FIXED';s.render.threads=3
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_x=832;s.render.resolution_y=550;s.render.resolution_percentage=100
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.render.film_transparent=False
world=bpy.data.worlds.new('Neutral overcast fill');s.world=world;world.use_nodes=True;wb=world.node_tree.nodes.get('Background');wb.inputs[0].default_value=(.6,.69,.83,1);wb.inputs[1].default_value=.24
def simple(name,color,rough=.75):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;return m
def importobj(tier):
 f=next((A/'meshes').glob('*'+tier+'.obj'));bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y');o=bpy.context.selected_objects[0];o.name='SOURCE_'+tier
 for p in o.data.polygons:p.use_smooth=True
 return o
o=importobj('Near'); mf=simple('Paper from packed atlas',(.68,.59,.42));nt=mf.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['IOR'].default_value=1.46;bs.inputs['Specular IOR Level'].default_value=.24
for role,key in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(next((A/'textures').glob('*'+role+'.png'))));tx.image.colorspace_settings.name='sRGB' if role=='BaseColor' else 'Non-Color'
 if role=='NormalGL':
  norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=1.0;nt.links.new(tx.outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
 else:nt.links.new(tx.outputs['Color'],bs.inputs[key])
def setmat(obj,m):
 obj.data.materials.clear();obj.data.materials.append(m)
setmat(o,mf)
clay=simple('Textureless grey solid; no other inputs',(.34,.34,.34),.84)
wire=simple('Visible mesh topology',(.35,.35,.35));nw=wire.node_tree;w=nw.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs['Size'].default_value=.69;mix=nw.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.45,.51,.51,1);mix.inputs[2].default_value=(.011,.014,.015,1);nw.links.new(w.outputs[0],mix.inputs[0]);nw.links.new(mix.outputs[0],nw.nodes.get('Principled BSDF').inputs['Base Color'])
# A neutral approval surface is a proof fixture, not part of the asset.
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.000005));floor=bpy.context.object;floor.name='fixture_matte_support';setmat(floor,simple('Proof support',(.106,.128,.137),.80))
def point(obj,target):obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
camdata=bpy.data.cameras.new('Inspection');cam=bpy.data.objects.new('Camera',camdata);s.collection.objects.link(cam);s.camera=cam;camdata.clip_start=.00025;camdata.clip_end=60
def light(name,loc,power,size,col):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;d.color=col;l=bpy.data.objects.new(name,d);s.collection.objects.link(l);l.location=loc;point(l,(0,0,.001));return l
key=light('Warm side daylight',(-.155,-.072,.066),.80,.062,(1,.88,.75));fill=light('Window bounce',(.07,.05,.1),.24,.12,(.72,.82,1))
# Same-colored flat negative; identical plan outline, floor, light and camera.
flat=o.copy();flat.data=o.data.copy();s.collection.objects.link(flat);flat.name='control_same_projection_flat'
world=flat.matrix_world.copy(); inv=world.inverted()
for v in flat.data.vertices:
 pos=world@v.co;pos.z=.00001+.00015*pos.z/.01602;v.co=inv@pos
flat.data.normals_split_custom_set([(0.,0.,0.)]*len(flat.data.loops))
flat.data.update()
for p in flat.data.polygons:p.use_smooth=False
flat.hide_render=True
# Real-size bench rule is a diagnostics fixture; it is not distributed with the prop.
ruler=[]
def cube_rule(name,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);q=bpy.context.object;q.name=name;q.dimensions=dim;setmat(q,mat);q.hide_render=True;ruler.append(q)
rulemat=simple('Diagnostic ceramic scale',(.63,.62,.53),.76);tickmat=simple('Scale marks',(.017,.019,.019),.75)
cube_rule('proof_80mm_rule',(0,-.0330,.00012),(.082,.007,.00024),rulemat)
for mm in range(81):
 length=.0024 if mm%10==0 else .0015 if mm%5==0 else .00069
 cube_rule('proof_metric_'+str(mm),(-.04+mm*.001,-.0295-length/2,.000257),(.000075,length,.000025),tickmat)
for x,body in ((-.0398,'0'),(-.0003,'4'),(.0342,'8 cm')):
 curve=bpy.data.curves.new('Proof_label','FONT');curve.body=body;curve.size=.0021;q=bpy.data.objects.new('scale_'+body,curve);s.collection.objects.link(q);q.location=(x,-.0351,.00027);q.data.materials.append(tickmat);q.hide_render=True;ruler.append(q)
ledger={};alldef={
 'beauty':((.045,-.110,.093),(-.001,0,.004),.103,'color'),
 'alternate':((-.055,.096,.057),(-.001,.002,.004),.105,'color'),
 'neutral':((.014,-.064,.118),(-.001,0,.004),.098,'neutral'),
 'clay_graze':((.049,-.115,.030),(0,0,.0018),.098,'clay'),
 'flat_control':((.049,-.115,.030),(0,0,.0018),.098,'flat'),
 'wire':((.011,-.057,.104),(-.001,0,.004),.097,'wire'),
 'macro_tear':((.023,-.059,.037),(.023,.002,.005),.046,'color'),
 'scale_reference':((.020,-.057,.14),(-.001,-.011,.003),.103,'scale'),
 'reverse_detail':((.016,.062,-.105),(0,0,.004),.098,'reverse'),
 'eye_scale':((.01,-.53,1.56),(-.002,0,0),None,'standing'),
}
for name in (wanted if wanted else alldef):
 loc,target,ortho,mode=alldef[name]
 s.cycles.samples=160 if mode in ('color','neutral','reverse') else 96
 s.cycles.adaptive_threshold=.006 if s.cycles.samples==160 else .010
 s.render.resolution_percentage=100 if mode in ('color','neutral','reverse','scale') else 86
 floor.hide_render=mode=='reverse'
 for q in ruler:q.hide_render=mode!='scale'
 key.location=(-.155,-.072,-.066 if mode=='reverse' else .066);point(key,(0,0,.001))
 cam.location=loc;point(cam,target)
 cam.data.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.data.ortho_scale=ortho
 else:cam.data.angle=math.radians(70)
 o.hide_render=mode=='flat';flat.hide_render=mode!='flat';setmat(flat,clay);setmat(o,clay if mode=='clay' else wire if mode=='wire' else mf)
 key.data.energy=.8;fill.data.energy=.24;wb.inputs[1].default_value=.24
 if mode in ('clay','flat'):key.data.energy=1.0;fill.data.energy=.045;wb.inputs[1].default_value=.13
 if mode=='neutral':key.data.energy=.54;fill.data.energy=.42;wb.inputs[1].default_value=.36
 f=P/('transfer_'+name+'.png');s.render.filepath=str(f);bpy.ops.render.render(write_still=True)
 ledger[name]={'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'renderer':'Blender Cycles CPU, AgX, no denoiser','samples_max':s.cycles.samples,'adaptive_threshold':s.cycles.adaptive_threshold,'resolution_scale_percent':s.render.resolution_percentage,'source_obj':str(next((A/'meshes').glob('*Near.obj')).name),'lens':'ortho' if ortho else '70-degree landscape FOV, 1.56m camera','position_m_blender_z_up':loc,'target_m_blender_z_up':target,'ortho_width_m':ortho,'mode':mode}
 lf=D/'proof'/'camera-ledger.json'
 if lf.exists(): old=json.loads(lf.read_text());old.update(ledger);ledger=old
 lf.write_text(json.dumps(ledger,indent=2)+'\n')
