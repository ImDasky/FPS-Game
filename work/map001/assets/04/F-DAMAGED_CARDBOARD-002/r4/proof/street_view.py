"""Blender CPU uses actual frozen carton OBJ and actual extracted native sidewalk near mesh, not a reimagined map."""
from pathlib import Path
import sys,os,runpy,bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parents[1];args=sys.argv[sys.argv.index('--')+1:];src=Path(args[0]).resolve();don=Path(args[1]).resolve();tags=args[2:]
os.environ['CARTON_OUTPUT']='street';sys.argv=['rig','--','no_views'];g=runpy.run_path(str(P/'author'/'render.py'));S=g['S'];obs=g['obs'];cam=g['cam'];aim=g['aim']
S.view_settings.exposure=-.18;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=2
S.render.resolution_x=900;S.render.resolution_y=640
for ob in list(S.objects):
 if ob.type=='MESH' and ob.name not in obs:ob.hide_render=True  # hides only the generic prior demonstration ground
mnames=[('Concrete_Cast_001','BaseColor','NormalGL'),('Curb_Limestone_001','Base','NormalGL'),('Concrete_Cast_001','BaseColor','NormalGL')]
for si,(stub,color,norm) in enumerate(mnames):
 bpy.ops.wm.obj_import(filepath=str(src/f'paving-{si}.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False)
 o=bpy.context.selected_objects[0];o.name=f'DetachedNativePavingSurface_{si}';o.location=(-.6,-1.53,-.1)
 m=g['mat']('Source_paving_'+str(si),(.3,.3,.3),.82);b=m.node_tree.nodes['Principled BSDF'];nt=m.node_tree
 for ch,port in [(color,'Base Color'),('Roughness','Roughness'),(norm,'Normal')]:
  tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(don/'textures'/f'TEX_URB_{stub}_{ch}.png'),check_existing=True)
  tex.image.colorspace_settings.name='sRGB' if port=='Base Color' else 'Non-Color'
  if port=='Normal':n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=.65;nt.links.new(tex.outputs[0],n.inputs['Color']);nt.links.new(n.outputs[0],b.inputs['Normal'])
  else:nt.links.new(tex.outputs[0],b.inputs[port])
 o.data.materials.clear();o.data.materials.append(m)
# Original installed position as in host; physical stand-off remains unchanged.
world=S.world.node_tree.nodes['Background'];world.inputs[0].default_value=(.72,.78,.86,1);world.inputs[1].default_value=.48
key=g['key'];key.location=(-.9,.55,1.44);key.data.energy=76;key.data.size=.45;aim(key,(0,0,.09))
g['rim'].data.energy=10;g['fill'].data.energy=15
poses={'standing':((.51,-.65,1.55),(.0,0.,.09),42),'reach':((.697,-.36,.35),(.015,0.,.115),44),'rear-reach':((.46,.62,.40),(0,0,.12),47),'seam':((.20,-.33,.092),(.126,-.174,.063),60)}
for t in tags:
 loc,target,ln=poses[t];cam.location=loc;aim(cam,target);cam.data.lens=ln;S.render.filepath=str(P/'proof'/'street'/(t+'.png'));bpy.ops.render.render(write_still=True)
