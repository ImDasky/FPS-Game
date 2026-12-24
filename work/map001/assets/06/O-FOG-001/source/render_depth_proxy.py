"""Blender-only camera depth response proxy, from actual authored native preset values
and exact geometry/distance fixture poses. This is NOT Godot's shader or pixels.
Use simplified pow-clamped-depth blend to illustrate the chosen bounded max haze."""
import bpy,json,math,re,os
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parents[1];poses=json.loads((r/'evidence/fixture-poses.json').read_text())
props={}
for line in (r/'production/ENV_URB_HazeExterior_001.tres').read_text().splitlines():
 if ' = ' in line:
   k,v=line.split(' = ',1);props[k]=v
q=lambda key:float(props[key])
def lin(c):return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
fogcol=[lin(float(x)) for x in re.search(r'Color\(([^)]+)',props['fog_light_color']).group(1).split(',')[:3]]
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
world=bpy.data.worlds.new('Fixed neutral outdoor ambient');scene.world=world;world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.49,.58,.62,1);bg.inputs[1].default_value=.5
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=112;scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_threshold=.016;scene.cycles.max_bounces=4
scene.render.resolution_x=1000;scene.render.resolution_y=550;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast'
density_slots=[]
def mat(n,col,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True
 nt=m.node_tree;nodes=nt.nodes;b=nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*[lin(x) for x in col],1);b.inputs['Roughness'].default_value=rough
 out=nodes.get('Material Output')
 depth=nodes.new('ShaderNodeCameraData')
 mapping=nodes.new('ShaderNodeMapRange');mapping.clamp=True;mapping.inputs['From Min'].default_value=q('fog_depth_begin');mapping.inputs['From Max'].default_value=q('fog_depth_end');mapping.inputs['To Min'].default_value=0.;mapping.inputs['To Max'].default_value=1.;nt.links.new(depth.outputs['View Z Depth'],mapping.inputs['Value'])
 ease=nodes.new('ShaderNodeMath');ease.operation='POWER';ease.inputs[1].default_value=q('fog_depth_curve');nt.links.new(mapping.outputs['Result'],ease.inputs[0])
 scale=nodes.new('ShaderNodeMath');scale.operation='MULTIPLY';nt.links.new(ease.outputs[0],scale.inputs[0]);density_slots.append(scale.inputs[1])
 # Restrict the illustrative depth blend to camera visibility. Non-camera light
 # transport keeps the original receiver diffuse response, no faked volume/GI.
 ray=nodes.new('ShaderNodeLightPath');camera_factor=nodes.new('ShaderNodeMath');camera_factor.operation='MULTIPLY';nt.links.new(ray.outputs['Is Camera Ray'],camera_factor.inputs[0]);nt.links.new(scale.outputs[0],camera_factor.inputs[1])
 e=nodes.new('ShaderNodeEmission');e.inputs['Color'].default_value=(*fogcol,1);e.inputs['Strength'].default_value=q('fog_light_energy')
 mix=nodes.new('ShaderNodeMixShader');nt.links.new(camera_factor.outputs[0],mix.inputs[0]);nt.links.new(b.outputs[0],mix.inputs[1]);nt.links.new(e.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
 return m
dark=mat('Actual diagnostic dark input',(.15,.18,.19),.89);light=mat('Actual diagnostic light input',(.68,.67,.62),.89);pave=mat('Actual diagnostic ground input',(.36,.38,.38),.92)
def place(v):return Vector((v[0],-v[2],v[1]))
def cube(n,pt,size,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=place(pt));o=bpy.context.object;o.name=n;o.scale=(size[0],size[2],size[1]);o.data.materials.append(m)
cube('NeutralGround',(0,-.05,-69),(170,.10,160),pave)
for p in poses:
 for j,m in enumerate((dark,light)):
  c=list(p['center']);c[0]+=p['width']*(-.25 if j==0 else .25)
  cube(p['id']+('_dark' if j==0 else '_light'),c,(p['width']/2,p['height'],p['depth']),m)
sun=bpy.data.lights.new('Fixed directional proxy','SUN');s=bpy.data.objects.new('Fixed directional proxy',sun);scene.collection.objects.link(s);s.rotation_euler=(.62,0,-.61);sun.energy=1.28;sun.color=(1,.91,.79)
camd=bpy.data.cameras.new('Fixed eye');cam=bpy.data.objects.new('Fixed eye',camd);scene.collection.objects.link(cam);scene.camera=cam;cam.location=place((0,1.55,0));cam.rotation_euler=(place((0,1.55,-1))-cam.location).to_track_quat('-Z','Y').to_euler();camd.lens=20;camd.clip_end=180;camd.sensor_fit='VERTICAL';camd.sensor_height=24;camd.lens=22.57
def render(name,density):
 for f in density_slots:f.default_value=density
 scene.render.filepath=str(r/'previews'/name);bpy.ops.render.render(write_still=True)
render('R1-01-depth-haze-off.png',0.)
render('R1-02-depth-haze-preset.png',q('fog_density'))
render('R1-03-exaggerated-depth-negative.png',.85)
print('Actual authored neutral diagnostic geometry with simplified Blender-only camera-depth source-parameter blend. No volumetric/Godot brightness claim.')
