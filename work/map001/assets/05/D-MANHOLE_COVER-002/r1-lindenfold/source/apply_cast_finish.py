"""Apply the R1.1 finish to the exact original editable file after opening it; texture paths stay relative. This uses the same editable mesh objects, no duplicates."""
from pathlib import Path
import bpy
def adopt(root):
 root=Path(root).resolve()
 for role,rough,metal,scale in [('CoverFace',1.,.76,.88),('OuterCasting',.89,.83,.72),('LeafRelief',.82,.87,.54)]:
  m=bpy.data.materials[role];nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');chans={'BaseColor':'Lindenfold_cast_base.jpg','Roughness':'Lindenfold_cast_rough.jpg','NormalGL':'Lindenfold_cast_normal.jpg'}
  for n in nt.nodes:
   if n.type!='TEX_IMAGE'or n.label not in chans:continue
   f=chans[n.label];im=bpy.data.images.get('R11_'+f)
   if im is None:im=bpy.data.images.load(str(root/'production/finish-r11'/f),check_existing=False);im.name='R11_'+f;im.filepath_raw='//../production/finish-r11/'+f;im.colorspace_settings.name='sRGB'if n.label=='BaseColor'else'Non-Color'
   n.image=im
  b=bs.inputs['Roughness'];old=b.links[0].from_socket;mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=rough;nt.links.new(old,mul.inputs[0]);nt.links.new(mul.outputs[0],b)
  for n in nt.nodes:
   if n.type=='NORMAL_MAP':n.inputs['Strength'].default_value=scale
   if n.type=='MATH' and n!=mul:n.inputs[1].default_value=metal
 return [bpy.data.materials[name]for name in ('CoverFace','OuterCasting','LeafRelief')]
if __name__=='__main__':
 import sys
 r=Path(sys.argv[sys.argv.index('--')+1]).resolve();bpy.ops.wm.open_mainfile(filepath=str(r/'source/Lindenfold-Editable.blend'));mats=adopt(r);bpy.data.libraries.write(str(r/'source/Lindenfold-R11-Cast-Finishes.blend'),set(mats),path_remap='NONE',fake_user=True,compress=True)
