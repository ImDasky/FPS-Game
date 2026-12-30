"""Actual matched CPU source views, not Godot GPU capture. Same original meshes and receiver, same source shader channels, camera, light and CPU samples as R1; swap only actual measured local patch for three selected placements. Candidate uses the actual exported shader-bound crop textures. One period remains exactly original. No full-period RGB copies or altered source files."""
from pathlib import Path
import sys,math,hashlib,json
import bpy
root=Path(sys.argv[-1]).resolve();old=root.parent/'terracotta-r1';original=(old/'source/render_bramridge.py').read_text()
argv=sys.argv[:];sys.argv[-1]=str(old);prior,_=original.split('rows=[]\n',1);exec(compile(prior,str(old/'source/render_bramridge.py'),'exec'),globals());sys.argv=argv
# The prior manufacturer fixture imports many shared objects. Per-object material links prevent altering any shared source mesh or affecting the intact period.
r=root;prod=r/'production';O=r/'previews/actual';O.mkdir(parents=True,exist_ok=True)
def patched(src):
 mm=src.copy();mm.name=src.name+' | local real scan donor';n=mm.node_tree.nodes;l=mm.node_tree.links;bs=n.get('Principled BSDF');base=bs.inputs['Base Color'].links[0].from_socket;rough=bs.inputs['Roughness'].links[0].from_socket
 uv=n.new('ShaderNodeTexCoord').outputs['UV'];sep=n.new('ShaderNodeSeparateXYZ');l.new(uv,sep.inputs[0])
 def calc(socket,offset,scale):
  sub=n.new('ShaderNodeMath');sub.operation='SUBTRACT';l.new(socket,sub.inputs[0]);sub.inputs[1].default_value=offset
  mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';l.new(sub.outputs[0],mul.inputs[0]);mul.inputs[1].default_value=scale;return mul.outputs[0]
 vec=n.new('ShaderNodeCombineXYZ');l.new(calc(sep.outputs['X'],1664/2048.,2048/160.),vec.inputs['X']);l.new(calc(sep.outputs['Y'],1.-1160/2048.,2048/172.),vec.inputs['Y'])
 def tex(f,cs):
  p=n.new('ShaderNodeTexImage');p.image=bpy.data.images.load(str(prod/f),check_existing=True);p.image.colorspace_settings.name=cs;p.image.alpha_mode='STRAIGHT';p.extension='CLIP';p.interpolation='Linear';l.new(vec.outputs[0],p.inputs['Vector']);return p
 t=tex('TEX_Bramridge_ActualScan_OpticalStainRepairCrop_RGBA.png','sRGB');q=tex('TEX_Bramridge_ActualScan_RoughnessRepairCrop.png','Non-Color')
 def mix(old,new,dst):
  x=n.new('ShaderNodeMixRGB');x.blend_type='MIX';l.new(t.outputs['Alpha'],x.inputs[0]);l.new(old,x.inputs[1]);l.new(new,x.inputs[2]);l.new(x.outputs[0],dst)
 mix(base,t.outputs['Color'],bs.inputs['Base Color']);mix(rough,q.outputs['Color'],bs.inputs['Roughness']);return mm
candidate=patched(m)
views=[('01-actual-player-eye-clean-variant',*spec[0][1:],True),('02-actual-2x2-neutral-tiling-clean-variant',*spec[5][1:],True)]
# Existing base period stays intact at (0,0); address another exact source tile in +X repeat for locked 70cm paired detail.
sx=2.26+1760./2048.*2.26;sy=-1034./2048.*2.26; focus=(sx,sy,0.); eye=(sx-.22,sy+.25,.67)
views+= [('03-original-scanned-dark-stain-close',eye,focus,49,(640,480),'pbr','day','Near',False),('04-actual-donor-clean-alternative-close',eye,focus,49,(640,480),'pbr','day','Near',True)]
rows=[]
for name,loc,tgt,lens,pix,style,light,tier,use in views:
 counts={"new_variant":0,"unchanged":0}
 for o,lod in surfaces:
  o.hide_render=lod!=tier;slot=o.material_slots[0];slot.link='OBJECT';corrected=use and abs(o.location.x)+abs(o.location.y)>1. and ("QuarryFloor_3_1_"in o.name or "QuarryFloor_3_2_" in o.name);slot.material=candidate if corrected else m
  if lod==tier:counts['new_variant'if corrected else'unchanged']+=1
 carrier.hide_render=False;ground.hide_render=False;flat.hide_render=True;sphere.hide_render=True
 if light=='overcast':sd.energy=.30;sd.angle=.35;ambient.inputs['Strength'].default_value=.92
 else:sd.energy=3.5;sd.angle=.035;ambient.inputs['Strength'].default_value=.70
 cam.location=loc;aim(cam,tgt);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=87;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg')
 rows.append({'file':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera':loc,'target':tgt,'lens_mm':lens,'pixels':pix,'same_native_geometry':True,'light':light,'corrected_optical_selection':use,'material_assignments':counts});(r/'evidence/actual-variant-render.json').write_text(json.dumps({'scope':'Actual CPU Cycles R1 source meshes, unaltered registered original source and physical geometry. Only exact small crop assets from R1.2 applied with same color-space and alpha mapping as intended Godot shader; CPU effect review, not GPU equivalence or in-engine screenshot. First two exact R1 original camera baselines, second two locked actual corrected-stain detail. One original period intact, three intentionally cleaned optical variants.','renderer':'Cycles CPU 96 samples, AgX, original fixture settings','views':rows},indent=2)+'\n')
