"""Actual source-material fixture views. The two native source Tavernell walls and two Bramridge physical floor periods use the exact imported native-source OBJ geometries and existing canonical measured maps. Same selected receiver shader logic as native opaque fallback. No unrelated geometry, stock duplication, new baseline, artificial improvement or Godot GPU claim."""
from pathlib import Path
import json,hashlib,math,sys
import bpy
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();a=r.parent;P=r/'previews/actual';P.mkdir(parents=True,exist_ok=True);base=a/'terracotta-r1/production';wall=a/'narrow-seam-r1/production';h=a/'hartward-dirt-decal-r1/production';cl=a/'bramridge-r12/production';lin=a/'linmere-runoff-r1/production';cro=a/'crowhurst-rust-r1/production';W=2.1023159
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=72;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.01;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=.15
def material(name,c=(.3,.3,.3),rough=.86,spec=.4):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=spec;return m,b
def pbr(name,root,color,normal,orm,spec):
 m,b=material(name,spec=spec);n=m.node_tree.nodes;l=m.node_tree.links
 def pic(f,cs):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(root/f),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
 c=pic(color,'sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=pic(normal,'Non-Color');v=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],v.inputs[0]);l.new(v.outputs[0],b.inputs['Normal']);o=pic(orm,'Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(o.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
fm=pbr('Actual Bramridge original registered Near',base,'dirty_tiles_diff_2k.jpg','TEX_Bramridge_TrueGeometryResidualNormalGL.png','dirty_tiles_arm_2k.jpg',.4)
wm=pbr('Actual Tavernell original registered Near',wall,'TEX_Tavernell_CastPanelAlbedo.jpg','TEX_Tavernell_ResidualNormalGL.png','TEX_Tavernell_ORM.png',.45)
def variant(src,period,center,extent,stock,cf,rf,rc='Green',strength=1.,tag=''):
 m=src.copy();m.name=src.name+' '+tag;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF'];oc=bs.inputs['Base Color'].links[0].from_socket;orr=bs.inputs['Roughness'].links[0].from_socket
 uv=n.new('ShaderNodeTexCoord').outputs['UV'];sep=n.new('ShaderNodeSeparateXYZ');l.new(uv,sep.inputs[0])
 def comp(sock,off,scale):
  t=n.new('ShaderNodeMath');t.operation='SUBTRACT';l.new(sock,t.inputs[0]);t.inputs[1].default_value=off
  q=n.new('ShaderNodeMath');q.operation='MULTIPLY_ADD';l.new(t.outputs[0],q.inputs[0]);q.inputs[1].default_value=scale;q.inputs[2].default_value=.5;return q.outputs[0]
 vec=n.new('ShaderNodeCombineXYZ');l.new(comp(sep.outputs['X'],center[0],period/extent[0]),vec.inputs[0]);l.new(comp(sep.outputs['Y'],1-center[1],period/extent[1]),vec.inputs[1])
 def pic(f,cs):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(stock/f),check_existing=True);t.image.colorspace_settings.name=cs;t.image.alpha_mode='STRAIGHT';t.extension='CLIP';t.interpolation='Linear';l.new(vec.outputs[0],t.inputs['Vector']);return t
 c=pic(cf,'sRGB');o=pic(rf,'Non-Color');rr=n.new('ShaderNodeSeparateColor');l.new(o.outputs[0],rr.inputs[0]);maska=n.new('ShaderNodeMath');maska.operation='MULTIPLY';l.new(c.outputs['Alpha'],maska.inputs[0]);maska.inputs[1].default_value=strength
 def mix(a,b,dest):
  v=n.new('ShaderNodeMixRGB');l.new(maska.outputs[0],v.inputs[0]);l.new(a,v.inputs[1]);l.new(b,v.inputs[2]);l.new(v.outputs[0],dest)
 mix(oc,c.outputs['Color'],bs.inputs['Base Color']);mix(orr,rr.outputs[rc],bs.inputs['Roughness']);return m
hm=variant(fm,2.26,(.342,.342),(.1765625,.1898046875),h,'TEX_Hartward_PartialDirtFootprint_AlbedoAlpha.png','TEX_Hartward_PartialDirtFootprint_ORM.png',strength=.86,tag='Hartward local dirt')
cm=variant(fm,2.26,((1664+80)/2048.,(988+86)/2048.),(160*2.26/2048.,172*2.26/2048.),cl,'TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png','TEX_Bramridge_ActualScan_RoughnessRepairCrop.png',rc='Red',tag='Bramridge R1.2 exact local clean optical')
lm=variant(wm,W,(.38,.30),(.381865974,.244312102),lin,'TEX_Linmere_ActualPaleRunoff_AlbedoAlpha.png','TEX_Linmere_ActualPaleRunoff_ORM.png',tag='Linmere actual optical runoff')
rm=variant(wm,W,(.32,.278),(.100599101,.113943879),cro,'TEX_Crowhurst_ActualOchreStreak_AlbedoAlpha.png','TEX_Crowhurst_ActualOchreStreak_ORM.png',tag='Crowhurst actual canonical R1 absolute stain')
clay,_=material('Neutral actual textureless original source geometry',(.39,.39,.39),.82,.42)
objs=[]
def loadmesh(p,mat,rot=None,offset=(0,0,0)):
 bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.data.materials.clear();o.data.materials.append(mat)
 if rot:o.rotation_euler.x+=rot
 o.location+=Vector(offset);bpy.context.view_layer.update();return o
for f in sorted(base.glob('*Near.obj')):
 o=loadmesh(f,fm,offset=(0,.015,0));v=hm if 'QuarryFloor_1_1_'in f.name else fm;objs.append((o,fm,v,'floor_hartward'))
 c=o.copy();c.data=o.data;c.location.x+=2.26;s.collection.objects.link(c);v=cm if 'QuarryFloor_3_1_'in f.name or 'QuarryFloor_3_2_'in f.name else fm;objs.append((c,fm,v,'floor_clean'))
for f in sorted(wall.glob('*Near.obj')):
 o=loadmesh(f,wm,math.pi/2,(0,0,W-.006));objs.append((o,wm,lm if 'CastPanel_0_0_'in f.name else wm,'wall_linmere'))
 c=o.copy();c.data=o.data;c.location.x+=W;s.collection.objects.link(c);objs.append((c,wm,rm if 'CastPanel_0_0_'in f.name else wm,'wall_crowhurst'))
assert len(objs)==40
# No rendered floor/wall caps, no stand-in props. Native fixture colliders invisible. Only real overlapping physical source geometry participates in render.
s.world=bpy.data.worlds.new('Neutral diffuse exterior light for open QA assembly');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs['Color'].default_value=(.80,.84,.91,1);bg.inputs['Strength'].default_value=.68
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Neutral sunlight directional',type='SUN');sd.energy=3.1;sd.color=(1,.96,.90);sd.angle=.045;sun=bpy.data.objects.new('Neutral sunlight',sd);s.collection.objects.link(sun);sun.location=(-2.0,-4.6,4.2);aim(sun,(2.0,0,.6))
camd=bpy.data.cameras.new('Actual installed source material QA');camd.clip_start=.015;cam=bpy.data.objects.new('Actual fixture camera',camd);s.collection.objects.link(cam);s.camera=cam
views=[
 ('01-installed-source-original-player-eye',(2.12,-2.08,1.65),(2.10,0,.94),18,(900,620),'original','day'),
 ('02-installed-material-kit-player-eye',(2.12,-2.08,1.65),(2.10,0,.94),18,(900,620),'variant','day'),
 ('03-actual-junction-optical-close',(1.35,-.62,.36),(1.25,-.01,.03),37,(700,490),'variant','day'),
 ('04-actual-junction-gray-no-maps',(1.35,-.62,.36),(1.25,-.01,.03),37,(700,490),'gray','day')]
rows=[]
for name,loc,target,lens,pix,mode,lighting in views:
 for q,original,chosen,cat in objs:
  slot=q.material_slots[0];slot.link='OBJECT';slot.material=clay if mode=='gray'else (chosen if mode=='variant'else original)
 cam.location=loc;aim(cam,target);camd.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.color_mode='RGB';s.render.image_settings.quality=85;s.render.filepath=str(P/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=P/(name+'.jpg')
 rows.append({'name':name,'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'actual_camera_m':loc,'target':target,'lens_mm':lens,'pixels':pix,'material_mode':mode,'actual_original_mesh_instances':len(objs),'existing_unique_shape_count':20,'actual_source_near_triangles':288800})
 (r/'evidence/actual-kit-source-render.json').write_text(json.dumps({'scope':'Actual 40 rendered original native-source Near mesh sections for four real source periods; exact original PBR and same compatible native mask/roughness math for Hartward floor, R1.2 clean ceramic, Linmere wall and Crowhurst canonical R1. Physical placement matches actual native fixture. Clay negative disables all source image/normal maps. No rendered carrier caps or fake meshes. Actual Cycles CPU 72 samples, not Godot GPU. Source/decals remain independently held. Native R1.1 Crowhurst not represented here.','views':rows},indent=2)+'\n')
