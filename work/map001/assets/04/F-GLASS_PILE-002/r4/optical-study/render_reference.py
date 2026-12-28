"""Matched offline photographs of the delivered native OBJ data. Default previews isolate the actual portable FAR tinted-coverage model. The separately labelled optics-reference is a physical dielectric reference; neither is a native Godot screenshot or proof of the close screen-sampling result."""
from pathlib import Path
import bpy,math,os,sys,json
from mathutils import Vector
P=Path(__file__).resolve().parents[1];args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];host=Path(os.environ['COMBER_HOST']);O=P/'optical-study/reference';O.mkdir(exist_ok=True);matdefs=json.loads((P/'proof/material-spec.json').read_text())['.authored_display_tints']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('COMBER_SAMPLES','72'));s.cycles.use_denoising=False;s.cycles.max_bounces=7;s.cycles.transmission_bounces=5;s.cycles.transparent_max_bounces=7;s.render.resolution_x=840;s.render.resolution_y=570;s.render.resolution_percentage=int(os.environ.get('COMBER_PCT','100'));s.view_settings.view_transform='AgX';s.view_settings.exposure=-.22
world=bpy.data.worlds.new('open shopfront daylight');s.world=world;world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.81,.88,1,1);bg.inputs[1].default_value=.34
def mat(n,col,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*col,1);bs.inputs['Roughness'].default_value=r;return m
def load_im(nt,name,cs,uv=None):
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(name),check_existing=True);t.image.colorspace_settings.name=cs
 if uv:nt.links.new(uv,t.inputs[0])
 return t
def maths(nt,op,a,b):
 n=nt.nodes.new('ShaderNodeMath');n.operation=op
 for i,t in enumerate((a,b)):
  if isinstance(t,(int,float)):n.inputs[i].default_value=t
  else:nt.links.new(t,n.inputs[i])
 return n.outputs[0]
def makeglass(k,physical=False):
 face,edge,ext=matdefs[k];m=mat(k+(' dielectric study'if physical else' portable coverage study'),face,.13);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');out=nt.nodes['Material Output'];T=load_im(nt,P/'production/maps/Comber_Control.png','Non-Color');sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(T.outputs['Color'],sep.inputs['Color']);normal=load_im(nt,P/'production/maps/Comber_MicroNormalGL.png','Non-Color');nk=nt.nodes.new('ShaderNodeNormalMap');nk.inputs['Strength'].default_value=.7;nt.links.new(normal.outputs['Color'],nk.inputs['Color']);nt.links.new(nk.outputs[0],bs.inputs['Normal']);nt.links.new(sep.outputs[0],bs.inputs['Roughness']);bs.inputs['IOR'].default_value=1.52;bs.inputs['Specular IOR Level'].default_value=.55
 if physical:
  bs.inputs['Base Color'].default_value=(.975,.985,.98,1);bs.inputs['Transmission Weight'].default_value=1;ab=nt.nodes.new('ShaderNodeVolumeAbsorption');ab.inputs['Color'].default_value=(*face,1);ab.inputs['Density'].default_value=285 if k in ('Amber','Olive') else 125 if k=='Seafoam'else 36;nt.links.new(ab.outputs[0],out.inputs['Volume']);return m
 # Approximate the actual native optical coverage expression using Blender's own Fresnel/BRDF, not a claim that the two renderers match.
 fr=nt.nodes.new('ShaderNodeFresnel');fr.inputs[0].default_value=1.52;edgev=sep.outputs[2];f=maths(nt,'ADD',maths(nt,'MULTIPLY',edgev,.81),maths(nt,'MULTIPLY',fr.outputs[0],.13));mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(f,mix.inputs[0]);to_lin=lambda t: t/12.92 if t<.04045 else ((t+.055)/1.055)**2.4;mix.inputs[1].default_value=(*map(to_lin,face),1);mix.inputs[2].default_value=(*map(to_lin,edge),1);nt.links.new(mix.outputs[0],bs.inputs['Base Color']);a=maths(nt,'ADD',maths(nt,'ADD',ext,maths(nt,'MULTIPLY',edgev,.11+ext*.35)),maths(nt,'ADD',maths(nt,'MULTIPLY',fr.outputs[0],.61),maths(nt,'MULTIPLY',sep.outputs[1],.11)));transparent=nt.nodes.new('ShaderNodeBsdfTransparent');transparent.inputs[0].default_value=(1,1,1,1);wrap=nt.nodes.new('ShaderNodeMixShader');nt.links.new(a,wrap.inputs[0]);nt.links.new(transparent.outputs[0],wrap.inputs[1]);nt.links.new(bs.outputs[0],wrap.inputs[2]);geom=nt.nodes.new('ShaderNodeNewGeometry');front=nt.nodes.new('ShaderNodeMixShader');nt.links.new(geom.outputs['Backfacing'],front.inputs[0]);nt.links.new(wrap.outputs[0],front.inputs[1]);nt.links.new(transparent.outputs[0],front.inputs[2]);nt.links.new(front.outputs[0],out.inputs[0]);return m
g={k:makeglass(k)for k in matdefs};pg={k:makeglass(k,True)for k in matdefs};clay=mat('textureless no normals',(.33,.33,.33),.72);topo=mat('actual polygon layout',(.44,.44,.40),.74);wire=topo.node_tree.nodes.new('ShaderNodeWireframe');wire.inputs[0].default_value=.000055;mx=topo.node_tree.nodes.new('ShaderNodeMixRGB');mx.inputs[1].default_value=(.59,.57,.53,1);mx.inputs[2].default_value=(.023,.025,.032,1);topo.node_tree.links.new(wire.outputs[0],mx.inputs[0]);topo.node_tree.links.new(mx.outputs[0],topo.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
names={'AmberHeel':'Amber','SeafoamFinish':'Seafoam','OliveShoulder':'Olive','FlintPanel':'Flint','HoneyFoot':'Amber'};objects={}
for tier in ['Near','Far']:
 for n,k in names.items():
  bpy.ops.wm.obj_import(filepath=str(P/f'production/meshes/{tier}_{n}.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);ob=bpy.context.selected_objects[0];ob.name=tier+'_'+n;ob.data.materials.clear();ob.data.materials.append(g[k]);objects[tier,n]=ob
bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-.000020));floor=bpy.context.object;fm=mat('Actual recovered Concrete040 source on metre-scaled planar studio receiver, not game placement',(.35,.35,.30),.78);floor.data.materials.append(fm);nt=fm.node_tree;bs=nt.nodes.get('Principled BSDF');tc=nt.nodes.new('ShaderNodeTexCoord');mp=nt.nodes.new('ShaderNodeMapping');nt.links.new(tc.outputs['UV'],mp.inputs[0]);mp.inputs['Scale'].default_value=(2,2,1);mp.inputs['Location'].default_value=(.67,.36,0)
for ch,slot,cs in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=load_im(nt,host/'donors/textures'/f'TEX_URB_Concrete_Cast_001_{ch}.png',cs,mp.outputs[0]);t.extension='REPEAT'
 if ch=='NormalGL':
  nn=nt.nodes.new('ShaderNodeNormalMap');nn.inputs['Strength'].default_value=.55;nt.links.new(t.outputs[0],nn.inputs['Color']);nt.links.new(nn.outputs[0],bs.inputs['Normal'])
 else:nt.links.new(t.outputs[0],bs.inputs[slot])
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(name,pos,target,watts,w,h,col):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.name=name;o.data.shape='RECTANGLE';o.data.energy=watts;o.data.size=w;o.data.size_y=h;o.data.color=col;aim(o,target);return o
light('long street sky reflection',(-.12,.15,.29),(0,0,.01),5.3,.30,.085,(.79,.88,1));light('storefront window reflection',(.21,-.12,.17),(0,0,.01),3.1,.16,.036,(1,.87,.68));light('quiet upper fill',(-.24,-.20,.20),(0,0,.0),1.05,.29,.22,(.8,.87,1))
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam;cam.data.clip_start=.00025;cam.data.sensor_width=36
center=(-.006,.01,.004);poses={'beauty':((.088,-.201,.169),center,51),'direct':((-.01,.024,.272),center,56),'alternate':((-.139,.142,.116),center,50),'clay':((.088,-.201,.169),center,51),'topology':((.088,-.201,.169),center,51),'wrong-flat':((.088,-.201,.169),center,51),'far':((.088,-.201,.169),center,51),'scale':((-.01,.024,.282),center,52),'optics-reference':((.088,-.201,.169),center,51),'amber-heel':((-.085,-.085,.062),(-.043,.019,.009),56),'lip':((.06,.10,.05),(.006,.047,.006),70)}
poses['plate-hero']=poses['beauty'];poses['plate-alt']=poses['alternate'];poses['plate-lip']=poses['lip']
poses['physical-hero']=poses['beauty'];poses['physical-alt']=poses['alternate'];poses['physical-olive']=((.096,-.078,.055),(.042,-.014,.0065),75);poses['physical-amber']=poses['amber-heel']
for label in args or poses:
 if label not in poses:continue
 for (tier,n),ob in objects.items():
  ob.hide_render=label.startswith('plate-') or ((tier=='Far')!=(label=='far'));ob.scale.z=.012 if label=='wrong-flat'else 1.;ob.data.materials[0]=clay if label in ['clay','wrong-flat'] else topo if label=='topology' else pg[names[n]] if label=='optics-reference' or label.startswith('physical-') else g[names[n]]
 bars=[]
 if label=='scale':
  for i in range(10):
   bpy.ops.mesh.primitive_cube_add(size=1,location=(-.055+.01*i,-.0235,.00065));o=bpy.context.object;o.dimensions=(.01,.0035,.0013);o.data.materials.append(mat('metric '+str(i),(.72,)*3 if i%2==0 else (.028,)*3,.8));bars.append(o)
 cam.location,tgt,cam.data.lens=poses[label];aim(cam,tgt);s.render.filepath=str(O/(label+'.png'));bpy.ops.render.render(write_still=True);print('COMBER_SOURCE_FRAME',label,flush=True)
 for o in bars:bpy.data.objects.remove(o,do_unlink=True)
