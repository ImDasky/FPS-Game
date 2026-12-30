"""Actual physical registered mesh, source Cycles CPU clinical/installation sample. No claim of native Godot GPU screenshots."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews'/'registered-wall-corrected';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=72;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.006;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=0.
def material(name,c,rgh):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.0);b.inputs['Roughness'].default_value=rgh;return m,b
def pbr(full=False):
 m,b=material('Real 2.1023159m registered photographed material',(.4,.35,.31),.8);n=m.node_tree.nodes;l=m.node_tree.links
 def tex(name,cs):t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/name),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
 c=tex('TEX_Tavernell_CastPanelAlbedo.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('TEX_Tavernell_FullNormalGL.jpg'if full else'TEX_Tavernell_ResidualNormalGL.png','Non-Color');x=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],x.inputs['Color']);l.new(x.outputs[0],b.inputs['Normal']);orm=tex('TEX_Tavernell_ORM.png','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
m=pbr();flatmat=pbr(True);clay,_=material('No texture/no normal neutral warm-gray clay',(.37,.37,.37),.82);side,_=material('Diagnostic carrier body only',(.25,.25,.23),.8);bg,_=material('Neutral surrounding floor stand-in only',(.19,.20,.19),.9)
surfaces=[]
for f in sorted(P.glob('*Near.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=2.1023159;bpy.context.view_layer.update();assert o.dimensions.z>1.0 and o.dimensions.y<.06;o.data.materials.clear();o.data.materials.append(m);surfaces.append(o)
 for shift in [2.1023159]:
  c=o.copy();c.data=o.data;c.location=o.location+Vector((shift,0,0));s.collection.objects.link(c);surfaces.append(c)
# substrate top lies BELOW the deepest relief, "flat negative" fully replaces both real geometry and normal maps; diagnostic cube not part of shipped asset.
def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
W=2.1023159
carrier=cube('Diagnostic wall receiver only, set behind all true mesh relief',(W,.092,W/2),(2*W,.14,W),side)
ground=cube('Neutral context floor',(W,-1.4,-.09),(10,5,.1),bg)
flat=cube('Truly planar no-map control covers real wall surface bounds',(W,.005,W/2),(2*W,.01,W),clay);flat.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=.38,location=(W,-.40,1.03))
sphere=bpy.context.object;sphere.name='Material sphere optical quality only, original full normal';sphere.data.materials.append(flatmat)
for p in sphere.data.polygons:p.use_smooth=True
sphere.hide_render=True
s.world=bpy.data.worlds.new('Outdoor sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.66,.73,.88,1);ambient.inputs['Strength'].default_value=.34
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sun_data=bpy.data.lights.new('Raking sun',type='SUN');sun_data.energy=2.8;sun_data.color=(1,.92,.79);sun_data.angle=.025;sun=bpy.data.objects.new('Direct sun low 14 degrees',sun_data);s.collection.objects.link(sun);sun.location=(-3.0,-1.5,4.5);aim(sun,(1,0,1))
ca=bpy.data.cameras.new('Fixed material comparison');ca.clip_start=.025;cam=bpy.data.objects.new('actual source view',ca);s.collection.objects.link(cam);s.camera=cam
spec=[
 ('01-actual-player-eye',(1.4,-2.8,1.62),(1.3,0,1.1),36,(760,540),'pbr','sun'),
 ('02-matched-cast-joint-contact',(1.05,-.9,1.63),(1.24,0,1.37),58,(720,480),'pbr','sun'),
 ('03-matched-neutral-clay',(1.05,-.9,1.63),(1.24,0,1.37),58,(720,480),'gray','sun'),
 ('04-matched-true-flat-no-maps',(1.05,-.9,1.63),(1.24,0,1.37),58,(720,480),'flat','sun'),
 ('05-actual-tiled-indirect',(2.35,-4.15,1.65),(2.10,0,1.1),34,(800,500),'pbr','overcast'),
 ('06-optical-material-sphere',(2.35,-1.75,1.22),(W,-.4,1.03),62,(630,630),'sphere','overcast')]
rows=[]
for name,loc,target,lens,pix,style,light in spec:
 for o in surfaces:o.hide_render=style in ['flat','sphere'];o.data.materials[0]=clay if style=='gray'else m
 flat.hide_render=style!='flat';sphere.hide_render=style!='sphere';carrier.hide_render=style=='sphere'
 if light=='overcast':sun_data.energy=.30;sun_data.angle=.30;ambient.inputs['Strength'].default_value=.86
 else:sun_data.energy=3.0;sun_data.angle=.025;ambient.inputs['Strength'].default_value=.62
 cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.png'))
 bpy.ops.render.render(write_still=True);p=O/(name+'.png');rows.append({'file':p.relative_to(r).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'camera_m':loc,'target_m':target,'lens_mm':lens,'pixels':pix,'style':style,'lighting':light});(r/'evidence/actual-registered-castwall-corrected-render.json').write_text(json.dumps({'renderer':'Blender Cycles CPU actual native authored mesh/actual registered maps, not Godot GPU. Matches native scene root vertical transform; actual local mesh orientation imported into Blender and then rotated +90° around X with +W vertical translation. ','diagnostic_support':'Plain side and floor are inspection context only, not delivered art. 2 copies of same licensed 2.1023159m cast wall period.','views':rows},indent=2)+'\n')
