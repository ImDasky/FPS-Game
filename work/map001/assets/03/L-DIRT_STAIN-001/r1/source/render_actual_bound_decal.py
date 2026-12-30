"""Actual CPU rendering of unique extracted optical decal on two already existing registered native source receivers. Exact source cloth-like tread alpha not invented; native scenes use same textures/uniform material math. No Godot GPU/native graphical Decal screenshot claims. Rendered geometry is actual original ceramic OBJ and flat diagnostic concrete native-plane equivalent at true 1.4m source scale. All references external; no duplicate stock saved."""
from pathlib import Path
import sys,math,hashlib,json
import bpy
root=Path(sys.argv[-1]).resolve();old=root.parent/'terracotta-r1';orig=(old/'source/render_bramridge.py').read_text();argv=sys.argv[:];sys.argv[-1]=str(old);prior,_=orig.split('rows=[]\n',1);exec(compile(prior,str(old/'source/render_bramridge.py'),'exec'),globals());sys.argv=argv;r=root;O=r/'previews/actual';O.mkdir(parents=True,exist_ok=True);prod=r/'production';con=r.parent/'repair-mortar-r2/receiver';s.render.threads=3;s.cycles.samples=96
source_shapes=[(o,lod)for o,lod in surfaces if o.location.length<.001];assert len(source_shapes)==32
for o,lo in surfaces:o.hide_render=True
carrier.hide_render=True;ground.hide_render=True;sphere.hide_render=True;flat.hide_render=True
# Exact stock source normal and independent roughness/AO map. Physically calculated direct/indirect transport; do not multiply source AO into Cycles albedo, matches prior source-rendering methodology.
mc,b=material('Actual existing Concrete040 1.4m dry floor',(.3,.3,.3),.8);b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.5;cn=mc.node_tree.nodes;cl=mc.node_tree.links
def item(nme,colorspace):
 x=cn.new('ShaderNodeTexImage');x.image=bpy.data.images.load(str(con/('TEX_URB_Concrete_Cast_001_'+nme+'.png')),check_existing=True);x.image.colorspace_settings.name=colorspace;return x
colorc=item('BaseColor','sRGB');cl.new(colorc.outputs[0],b.inputs['Base Color']);nn=item('NormalGL','Non-Color');nnn=cn.new('ShaderNodeNormalMap');cl.new(nn.outputs[0],nnn.inputs['Color']);cl.new(nnn.outputs[0],b.inputs['Normal']);roughc=item('Roughness','Non-Color');cl.new(roughc.outputs[0],b.inputs['Roughness'])
bpy.ops.mesh.primitive_plane_add(size=1.4,location=(0.7,-0.7,0));plane=bpy.context.object;plane.name='Native PlaneMesh equivalent 1.4 m real concrete receiver';plane.data.materials.append(mc)
# UV orientation Blender +V versus actual Godot top-left UV. Shader crop is a complete independent stamp fit; angle zero in native examples.
def variant(source,period,center,strength):
 mat=source.copy();n=mat.node_tree.nodes;l=mat.node_tree.links;bs=n['Principled BSDF'];oldcolor=bs.inputs['Base Color'].links[0].from_socket;oldrough=bs.inputs['Roughness'].links[0].from_socket
 uv=n.new('ShaderNodeTexCoord').outputs['UV'];sep=n.new('ShaderNodeSeparateXYZ');l.new(uv,sep.inputs[0])
 def scalar(sock,c,s):
  fn=n.new('ShaderNodeMath');fn.operation='SUBTRACT';l.new(sock,fn.inputs[0]);fn.inputs[1].default_value=c
  t=n.new('ShaderNodeMath');t.operation='MULTIPLY_ADD';l.new(fn.outputs[0],t.inputs[0]);t.inputs[1].default_value=s;t.inputs[2].default_value=.5;return t.outputs[0]
 vec=n.new('ShaderNodeCombineXYZ');l.new(scalar(sep.outputs['X'],center,period/.1765625),vec.inputs['X']);l.new(scalar(sep.outputs['Y'],1-center,period/.1898046875),vec.inputs['Y'])
 def image(path,cs):
  tex=n.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(prod/path),check_existing=True);tex.image.colorspace_settings.name=cs;tex.image.alpha_mode='STRAIGHT';tex.extension='CLIP';tex.interpolation='Linear';l.new(vec.outputs[0],tex.inputs['Vector']);return tex
 dirty=image('TEX_Hartward_PartialDirtFootprint_AlbedoAlpha.png','sRGB');dr=image('TEX_Hartward_PartialDirtFootprint_ORM.png','Non-Color');green=n.new('ShaderNodeSeparateColor');l.new(dr.outputs[0],green.inputs[0]);alpha=n.new('ShaderNodeMath');alpha.operation='MULTIPLY';alpha.inputs[1].default_value=strength;l.new(dirty.outputs['Alpha'],alpha.inputs[0])
 def mix(a,c,target):
  v=n.new('ShaderNodeMixRGB');l.new(alpha.outputs[0],v.inputs[0]);l.new(a,v.inputs[1]);l.new(c,v.inputs[2]);l.new(v.outputs[0],target)
 mix(oldcolor,dirty.outputs['Color'],bs.inputs['Base Color']);mix(oldrough,green.outputs['Green'],bs.inputs['Roughness'])
 return mat
vcer=variant(m,2.26,.342,.86);vcon=variant(mc,1.4,.5,.46)
# Identical camera/light pair per receiver plus alternate grazing detail. Lighting includes low sun/direct and broad environment. No new geometry for a thin dirt film.
spec=[];center=(.342*2.26,-.342*2.26,0);co=(.7,-.7,0)
for key,tar in [('ceramic',center),('concrete',co)]:
 loc=(tar[0]-.22,tar[1]+.19,.60)
 for use in [False,True]:spec.append((f'{key}-'+('actual-dirt'if use else'clean-negative'),key,tar,loc,55,(640,470),use,'day'))
spec.append(('ceramic-actual-low-angle-dirt','ceramic',center,(center[0]-.33,center[1]+.20,.27),52,(600,440),True,'rake'))
rows=[]
for name,key,tgt,loc,lens,pix,use,light in spec:
 for o,lo in surfaces:
  o.hide_render=True
 for o,lo in source_shapes:
  o.hide_render=key!='ceramic' or lo!='Near';slot=o.material_slots[0];slot.link='OBJECT';  slot.material=vcer if use and 'QuarryFloor_1_1_' in o.name else m
 plane.hide_render=key!='concrete';plane.material_slots[0].material=vcon if use else mc
 sd.energy=3.5;sd.angle=.035;ambient.inputs['Strength'].default_value=.70
 if light=='rake':sd.angle=.021;ambient.inputs['Strength'].default_value=.31
 cam.location=loc;aim(cam,tgt);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=87;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg')
 rows.append({'path':p.relative_to(r).as_posix(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'actual_receiver':key,'target_m':tgt,'camera_m':loc,'lens_mm':lens,'pixels':pix,'actual_shared_source_mesh':key=='ceramic','decal_present':use,'source_strength':.86 if key=='ceramic'else .46,'lighting':light})
 (r/'evidence/actual-decal-receiver-pair-render.json').write_text(json.dumps({'scope':'Actual Cycles CPU source renders with exact authored projected stamp textures and same intended receiver shader mathematics. Ceramic physically modeled R1 OBJ at true native scale. Concrete exact existing 1.4m photo source on equivalent diagnostic flat PlaneMesh matching native receiver. Direct/indirect Cycles; no Godot GPU. Camera/light and physical geometry fixed within each pair.','views':rows},indent=2)+'\n')
