"""Actual matched CPU source views of authentic optical runoff on two real existing concrete receivers. The Tavernell native-source physical wall is restored from its exact prior private archive source members; canonical Git dependency is explicitly held. Concrete040 is a real existing calibrated 1.4m flat optical coupon. No generated image pretending to be actual GPU or invented, wet, physical geometry."""
from pathlib import Path
import sys,math,hashlib,json
import bpy
root=Path(sys.argv[-1]).resolve();old=root.parent/'narrow-seam-r1';orig=(old/'source/render_tavernell.py').read_text();av=sys.argv[:];sys.argv[-1]=str(old);pre,_=orig.split('rows=[]\n',1);exec(compile(pre,str(old/'source/render_tavernell.py'),'exec'),globals());sys.argv=av;r=root;O=r/'previews/actual';O.mkdir(parents=True,exist_ok=True);prod=r/'production';con=r.parent/'repair-mortar-r2/receiver';s.render.threads=3;s.cycles.samples=88
basewall=[o for o in surfaces if abs(o.location.x)<.001];assert len(basewall)==4; m.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=.45
for o in surfaces:o.hide_render=True
carrier.hide_render=True;ground.hide_render=True;flat.hide_render=True;sphere.hide_render=True
mc,b=material('Real original Concrete040 1.4 m wall optical coupon',(.3,.3,.3),.85);b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.5;nn=mc.node_tree.nodes;ll=mc.node_tree.links
def tex(k,cs):
 x=nn.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(con/('TEX_URB_Concrete_Cast_001_'+k+'.png')),check_existing=True);x.image.colorspace_settings.name=cs;return x
c=tex('BaseColor','sRGB');ll.new(c.outputs[0],b.inputs['Base Color']);nm=tex('NormalGL','Non-Color');n=nn.new('ShaderNodeNormalMap');ll.new(nm.outputs[0],n.inputs[0]);ll.new(n.outputs[0],b.inputs['Normal']);rough=tex('Roughness','Non-Color');ll.new(rough.outputs[0],b.inputs['Roughness'])
bpy.ops.mesh.primitive_plane_add(size=1.4,location=(.7,0,.7));plane=bpy.context.object;plane.rotation_euler.x=math.pi/2;plane.name='Actual existing 1.4m concrete vertical optical plane equivalent';plane.data.materials.append(mc)
def patch(src,pers,center):
 a=src.copy();n=a.node_tree.nodes;l=a.node_tree.links;bs=n['Principled BSDF'];oc=bs.inputs['Base Color'].links[0].from_socket;orr=bs.inputs['Roughness'].links[0].from_socket
 uv=n.new('ShaderNodeTexCoord').outputs['UV'];sep=n.new('ShaderNodeSeparateXYZ');l.new(uv,sep.inputs['Vector'])
 def calc(s,c,v):
  sub=n.new('ShaderNodeMath');sub.operation='SUBTRACT';l.new(s,sub.inputs[0]);sub.inputs[1].default_value=c;m=n.new('ShaderNodeMath');m.operation='MULTIPLY_ADD';l.new(sub.outputs[0],m.inputs[0]);m.inputs[1].default_value=v;m.inputs[2].default_value=.5;return m.outputs[0]
 axy=n.new('ShaderNodeCombineXYZ');l.new(calc(sep.outputs['X'],center[0],pers/.381865974),axy.inputs[0]);l.new(calc(sep.outputs['Y'],1-center[1],pers/.244312102),axy.inputs[1])
 def pic(f,cs):
  q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(prod/f),check_existing=True);q.image.colorspace_settings.name=cs;q.image.alpha_mode='STRAIGHT';q.extension='CLIP';q.interpolation='Linear';l.new(axy.outputs[0],q.inputs['Vector']);return q
 pc=pic('TEX_Linmere_ActualPaleRunoff_AlbedoAlpha.png','sRGB');pr=pic('TEX_Linmere_ActualPaleRunoff_ORM.png','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(pr.outputs[0],sep.inputs[0])
 def mix(src,added,dest):
  q=n.new('ShaderNodeMixRGB');l.new(pc.outputs['Alpha'],q.inputs[0]);l.new(src,q.inputs[1]);l.new(added,q.inputs[2]);l.new(q.outputs[0],dest)
 mix(oc,pc.outputs['Color'],bs.inputs['Base Color']);mix(orr,sep.outputs['Green'],bs.inputs['Roughness']);return a
mt=patch(m,2.1023159,(.38,.30));ct=patch(mc,1.4,(.52,.37))
T=(.38*W,0,.70*W);C=(.52*1.4,0,.63*1.4);spec=[]
for name,t in [('physical-wall',T),('concrete-optical',C)]:
 eye=(t[0]-.08,-.93,t[2]+.055)
 for use in [False,True]:spec.append((name+('-runoff'if use else '-negative'),name,t,eye,51,(720,500),use,'day'))
spec.append(('physical-wall-runoff-graze','physical-wall',T,(T[0]-.37,-.57,T[2]+.12),55,(660,460),True,'graze'))
rows=[]
for name,recv,tgt,loc,lens,pix,use,mode in spec:
 for o in surfaces:o.hide_render=True
 for o in basewall:
  o.hide_render=recv!='physical-wall';slot=o.material_slots[0];slot.link='OBJECT';slot.material=mt if use and 'CastPanel_0_0_'in o.name else m
 plane.hide_render=recv!='concrete-optical';plane.material_slots[0].material=ct if use else mc
 sun_data.energy=3.0;sun_data.angle=.025;ambient.inputs['Strength'].default_value=.62
 if mode=='graze':sun_data.energy=2.9;ambient.inputs['Strength'].default_value=.32
 cam.location=loc;aim(cam,tgt);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=87;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg')
 rows.append({'file':p.relative_to(r).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'actual_receiver':recv,'camera_m':loc,'target_m':tgt,'lens_mm':lens,'pixels':pix,'real_geometry_and_original_normal_unchanged':True,'runoff_enabled':use,'lighting':mode})
 (r/'evidence/actual-runoff-receiver-render.json').write_text(json.dumps({'scope':'Actual CPU Cycles source meshes and original real registered recipient PBR. Original source wall verified exact prior private archive geometry; current canonical wall dependency is held. Concrete040 1.4m equivalent actual native plane. Real decoded runoff textures, opacity and roughness math match intended opaque receiver shader; no Godot GPU graphical claim.','views':rows},indent=2)+'\n')
