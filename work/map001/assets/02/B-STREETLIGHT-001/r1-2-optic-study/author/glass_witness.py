"""One-frame physically sampled trial from the true packed original. A control makes only the existing jacket invisible to establish the separate opal-core outline. Source images are unretouched; tone map and camera identical between physical candidates. No see-through cue painted into the maps."""
import bpy,sys,math
from mathutils import Vector
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];root=Path(args[0]);variant=args[1];pose=args[2];prefix=Path(args[3]);prefix.mkdir(exist_ok=True,parents=True);s=bpy.context.scene;c=s.camera;obj=next(o for o in s.objects if o.name.startswith('SM_Thornmere_optic_'));mat=obj.data.materials[0];nodes=mat.node_tree;bs=nodes.nodes.get('Principled BSDF');nearproj=next(o for o in s.objects if o.name.startswith('SM_Thornmere_opal_'));assert len(obj.data.polygons)>8000 and len(nearproj.data.polygons)>500
if variant=='candidate':
 tx=next(n for n in nodes.nodes if n.type=='TEX_IMAGE'and n.image and 'BaseColor'in n.image.name);basepath=root/'production/Map001/Props/B-STREETLIGHT-001/textures/Thornmere_NeutralClearShell_BaseColor.png';tx.image=bpy.data.images.load(str(basepath),check_existing=True);tx.image.colorspace_settings.name='sRGB';rough=bs.inputs['Roughness'];old=rough.links[0].from_socket;mul=nodes.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=.47;nodes.links.new(old,mul.inputs[0]);nodes.links.new(mul.outputs[0],rough);nm=next(n for n in nodes.nodes if n.type=='NORMAL_MAP');nm.inputs['Strength'].default_value=.17;bs.inputs['Transmission Weight'].default_value=.985;mat.name='Neutral-clear moulded jacket over protected separate opal core'
 if pose=='pack':bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'Thornmere_Passage_ClearOuter_Optic_R1-2.blend'),compress=True);sys.exit()
elif variant=='negative':obj.hide_render=True
elif variant!='prior':raise ValueError(variant)
# Same actual jacket and internal opal drum. Main/key light left the soft-lit core front visible; right-hand sky aperture forms a clean transmitted rim. Explicit proof setup, not emitted project light.
if pose=='registered':
 c.location=(.707,-1.23,3.385);target=Vector((0,0,3.385));c.data.lens=61
 for o in s.objects:
  if o.type=='LIGHT' and 'Cool street'in o.name:o.data.energy=700.
 s.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.285
elif pose=='polished':
 c.location=(.78,-1.49,3.348);target=Vector((0,0,3.471));c.data.lens=54
else:raise ValueError(pose)
c.rotation_euler=(target-c.location).to_track_quat('-Z','Y').to_euler();s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=208;s.cycles.adaptive_threshold=.011;s.cycles.use_denoising=False;s.cycles.seed=7432;s.cycles.max_bounces=9;s.cycles.transmission_bounces=7;s.cycles.transparent_max_bounces=7;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.render.resolution_x=438;s.render.resolution_y=374;s.render.resolution_percentage=100;s.render.filepath=str(prefix/(pose+'.png'));bpy.ops.render.render(write_still=True);print('THORNMERE_GENUINE_CALIBRATED',variant,pose,flush=True)
