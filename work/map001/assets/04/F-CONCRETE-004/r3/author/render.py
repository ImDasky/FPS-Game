"""CPU Cycles directly from original packed Veynor geometry and genuine PBR with matched clay / entire bedding removed. Macro is explicitly not player eye height. Embedded donor original floor skin is separately restored for the ground receiver; still frames, not target hardware or Godot GPU evidence."""
from pathlib import Path
from mathutils import Vector
import bpy,os,sys,math
p=Path(os.environ['VEYNOR_COMPARISON_SOURCE']).resolve() if 'VEYNOR_COMPARISON_SOURCE' in os.environ else Path(__file__).resolve().parents[1];out=Path(os.environ['VEYNOR_OUTPUT']).resolve() if 'VEYNOR_OUTPUT'in os.environ else p/'proof/visual';out.mkdir(parents=True,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=str(p/'author/Veynor_EDITABLE.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.environ.get('VEYNOR_SAMPLES','36'));s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.cycles.seed=17;s.render.resolution_x=820;s.render.resolution_y=590;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=.10
s.world=bpy.data.worlds.new('neutral overcast urban fill');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.77,.84,.92,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.47
def mat(n,c,r):
 m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;return m
clay=mat('untextured solid gray',(.39,.39,.39),.82);wire=mat('topology outlines',(.38,.38,.38),.78);t=wire.node_tree;w=t.nodes.new('ShaderNodeWireframe');w.use_pixel_size=True;w.inputs[0].default_value=.50;mix=t.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.38,.385,.39,1);mix.inputs[2].default_value=(.023,.043,.055,1);t.links.new(w.outputs[0],mix.inputs[0]);t.links.new(mix.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
fmat=mat('Original CC0 concrete calibration shelf / registered photo crop calibration floor',(.32,.32,.31),.79);t=fmat.node_tree;b=t.nodes['Principled BSDF'];coord=t.nodes.new('ShaderNodeTexCoord');v=t.nodes.new('ShaderNodeVectorMath');v.operation='SCALE';v.inputs['Scale'].default_value=1/.17;t.links.new(coord.outputs['Object'],v.inputs[0])
for ch,role in [('BaseColor','Base Color'),('Roughness','Roughness'),('NormalGL','Normal')]:
 n=t.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p/'author/stock'/('bottom_'+{'BaseColor':'c','Roughness':'r','NormalGL':'n'}[ch]+'.png')));n.image.colorspace_settings.name='sRGB'if ch=='BaseColor'else'Non-Color';t.links.new(v.outputs[0],n.inputs[0])
 if ch=='NormalGL':
  nt=t.nodes.new('ShaderNodeNormalMap');nt.inputs['Strength'].default_value=.5;t.links.new(n.outputs[0],nt.inputs['Color']);t.links.new(nt.outputs[0],b.inputs[role])
 else:t.links.new(n.outputs[0],b.inputs[role])
bpy.ops.mesh.primitive_plane_add(size=15,location=(0,0,-.000016));floor=bpy.context.object;floor.name='actual_scale_material_receiving_plane';floor.data.materials.append(fmat)
obj={k:bpy.data.objects['Veynor_'+k]for k in ('Near','Far','NoSeamControl')};orig=obj['Near'].data.materials[0]
for ob in obj.values():ob.hide_viewport=False
bpy.context.view_layer.update()
def look(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.light_add(type='SUN',location=(.65,-.8,.37));sun=bpy.context.object;sun.data.energy=2.3;sun.data.angle=.085;sun.data.color=(1,.91,.81);look(sun,(0,0,0))
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.clip_start=.002;cam.data.clip_end=45;s.camera=cam;cam.data.sensor_width=36
# True 100 mm scale witness, deliberately visible in only the separate scale camera.
bars=[]
for j in range(10):
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.05+(j+.5)*.01,-.069,.002));q=bpy.context.object;q.scale=(.01,.008,.004);q.data.materials.append(mat('scale-'+str(j),(.83,.83,.83) if j%2==0 else (.025,.025,.025),.8));bars.append(q)
# Game Godot -Z face orientation corresponds to positive Blender Y after +Y-up import. One real light and overcast fill; no viewport overlay crops.
views={'beauty':((.200,.300,.160),(.0,0,.023),62),'alternate':((-.19,-.30,.14),(0,-.001,.020),60),'bedding':((-.145,.270,.106),(-.011,-.002,.018),65),'clay':((-.145,.270,.106),(-.011,-.002,.018),65),'flat-seam-control':((-.145,.270,.106),(-.011,-.002,.018),65),'neutral':((.172,.220,.151),(0,0,.020),61),'topology':((-.19,.3,.152),(-.004,0,.021),61),'far':((.172,.220,.151),(0,0,.020),61),'macro-left':((-.14,.16,.088),(-.057,.012,.030),88),'macro-right':((.13,.17,.089),(.053,.011,.030),88),'macro-left-clay':((-.14,.16,.088),(-.057,.012,.030),88),'macro-right-clay':((.13,.17,.089),(.053,.011,.030),88),'clean-neutral':((.200,.300,.160),(0.,0,.023),62),'scale':((.235,.32,.19),(0,0,.018),62),'player-ground':((.25,.75,1.57),(0,0,.018),39)}
for label in (sys.argv[sys.argv.index('--')+1:] if '--'in sys.argv else views):
 loc,target,lens=views[label];
 for bar in bars:bar.hide_render=label!='scale'
 cam.location=loc;cam.data.lens=lens;look(cam,target);use='Far'if label=='far'else 'NoSeamControl'if label=='flat-seam-control'else'Near';gray=label in('clay','flat-seam-control','topology','macro-left-clay','macro-right-clay')
 for k,ob in obj.items():ob.hide_render=k!=use;ob.data.materials.clear();ob.data.materials.append(wire if label=='topology'else clay if gray else orig)
 floor.data.materials[0]=clay if gray or label=='clean-neutral' or label.startswith('macro') else fmat
 p0=(.50,.70,.22)if label in ('clay','flat-seam-control','bedding','macro-left','macro-right','macro-left-clay','macro-right-clay')else (.52,.07,.456) if label=='neutral'else (-.89,.71,.53)
 sun.location=p0;look(sun,(0,0,0));sun.data.color=(1,1,1)if gray or label=='neutral'else(1,.92,.82);sun.data.angle=.047 if gray else .085;sun.data.energy=2.1
 s.render.filepath=str(out/(label+'.png'));bpy.ops.render.render(write_still=True);print('VEYNOR_FRAME',label,flush=True)
