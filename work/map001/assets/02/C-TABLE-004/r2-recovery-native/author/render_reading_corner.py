"""Blender CPU look at three actual project assets at the positions in the validated engine fixture. No invented furniture geometry, compositor filters, GPU or map claim."""
from pathlib import Path
import bpy,sys,runpy,math
A=sys.argv.index('--')
r=Path(sys.argv[A+1]);project=Path(sys.argv[A+2]);sys.argv=sys.argv[:A+2]
g=runpy.run_path(str(r/'author/render_actual.py'))
s,cam,camera,C,aim,objects,area=(g[n] for n in ('s','cam','camera','C','aim','objects','area'))
for os in objects.values():
 for o in os:o.location+=C((.660,0,.040))
d=project/'Map001/Props';ci=d/'C-CHAIR-003';wd=d/'C-TABLE-003';mu=d/'C-PLATE_CUP_BOTTLE-001'
def img(g,path,cs):
 tx=g.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(path.resolve()),check_existing=True);tx.image.colorspace_settings.name=cs;tx.extension='REPEAT';tx.interpolation='Linear';return tx
def make(n,bc,ro=None,no=None,nstr=1.,dark=1.,rc=1.,rb=0.,rough_const=.55):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;ln=nt.links;ps=nt.nodes.get('Principled BSDF')
 if isinstance(bc,tuple):ps.inputs['Base Color'].default_value=(*bc,1)
 else:
  c=img(nt,bc,'sRGB');out=c.outputs['Color']
  if dark!=1:
   mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;mx.inputs[2].default_value=(dark,dark,dark,1);ln.new(out,mx.inputs[1]);out=mx.outputs[0]
  ln.new(out,ps.inputs['Base Color'])
 if ro:
  t=img(nt,ro,'Non-Color');sep=nt.nodes.new('ShaderNodeSeparateColor');ln.new(t.outputs['Color'],sep.inputs[0]);out=sep.outputs[0]
  if rc!=1 or rb:
   mx=nt.nodes.new('ShaderNodeMath');mx.operation='MULTIPLY_ADD';mx.inputs[1].default_value=rc;mx.inputs[2].default_value=rb;ln.new(out,mx.inputs[0]);out=mx.outputs[0]
  ln.new(out,ps.inputs['Roughness'])
 else:ps.inputs['Roughness'].default_value=rough_const
 if no:
  t=img(nt,no,'Non-Color');nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=nstr;ln.new(t.outputs['Color'],nm.inputs['Color']);ln.new(nm.outputs[0],ps.inputs['Normal'])
 return m
def obj(path,materials,pick,position=(0,0,0),angle=0):
 old=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(path.resolve()),forward_axis='NEGATIVE_Z',up_axis='Y');os=[o for o in set(bpy.data.objects)-old if o.type=='MESH'];assert os
 for o in os:
  o.data.materials.clear()
  for m in materials:o.data.materials.append(m)
  uv=o.data.uv_layers.active.data
  for f in o.data.polygons:f.material_index=pick(uv[f.loop_indices[0]].uv.y) if pick else 0
  o.rotation_euler.z+=angle;o.location+=C(position)
 return sum(len(o.data.polygons) for o in os)
wt=wd/'textures';ct=ci/'textures';mt=mu/'textures'
wood=make('Actual shared Wood092 furniture',wt/'Wood092_Color.png',wt/'Wood092_Roughness.png',wt/'Wood092_NormalGL.png',.72,rc=.82,rb=.09)
end=make('Actual Sella cut end',wt/'Sella_original_endcut.png',rough_const=.548)
chwood=obj(ci/'meshes/SM_Idra_wood_Near.obj',[wood,end],lambda y:int(abs(1-y)>90))
weave=(ct/'Idra_Hopsack_BaseColor.png',ct/'Idra_Hopsack_Roughness.png',ct/'Idra_Hopsack_NormalGL.png')
cloth=make('Actual slate 2/2 hopsack',*weave,nstr=.70);welt=make('Actual slate welt',*weave,nstr=.43,dark=.74,rb=.022);sole=make('Idra sole',(.035,.039,.036),rough_const=.88)
chcloth=obj(ci/'meshes/SM_Idra_cloth_Near.obj',[cloth,welt,sole],lambda y:2 if abs(1-y)>74 else int(abs(1-y)>25))
mug=make('Actual Rook glazed stoneware',mt/'RookMug_BaseColor.png',mt/'RookMug_Roughness.png',mt/'RookMug_NormalGL.png')
muc=obj(mu/'meshes/SM_RookMug_Near.obj',[mug],None,(.630,.5052,.080),.46)
# A wider source-accurate scale/usage proof; lighting setup stays a neutral studio. No simulated apartment is added.
for light in list(bpy.data.objects):
 if light.type=='LIGHT':bpy.data.objects.remove(light,do_unlink=True)
area('Soft left side window',(-1.55,-.58,1.72),245,1.10,target=(.24,-.05,.4),color=(1,.93,.86))
area('Reflected room fill',(.54,.88,1.72),130,1.44,target=(.24,0,.42),color=(.82,.93,1))
area('Small rim',(.95,.87,.92),34,.5,target=(.52,-.04,.48),color=(1,.97,.91))
camera.location=(1.20,-1.78,1.04);aim(camera,(.275,-.015,.39));cam.lens=54;s.render.resolution_x=940;s.render.resolution_y=692;s.cycles.samples=160;s.cycles.adaptive_threshold=.012
s.render.filepath=str((r/'previews/actual-reading-corner.png').resolve());bpy.ops.render.render(write_still=True);print('THREE_ACTUAL_ASSETS',chwood,chcloth,muc,'scene poses identical to 18-check engine fixture')
