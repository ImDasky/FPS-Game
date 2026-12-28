"""Actual finite Ashdown material under two controlled, opposed real lighting rigs; show a deliberate 2×2 repeat as a negative, not as a tileable terrain claim."""
from pathlib import Path
import os,sys,bpy,json,hashlib,numpy as np
from mathutils import Vector
r=Path(sys.argv[sys.argv.index('--')+1]).resolve();P=r/'production';O=r/'previews'/'controlled';O.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
def lit(name,rgb,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;node=m.node_tree.nodes['Principled BSDF'];node.inputs['Base Color'].default_value=(*rgb,1);node.inputs['Roughness'].default_value=rough;return m,node
mat,b=lit('Actual Ashdown R2 photographic finite surface',(.22,.14,.09),.8);n=mat.node_tree.nodes;l=mat.node_tree.links
def tex(file,space):
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/file),check_existing=True);t.image.colorspace_settings.name=space;t.extension='EXTEND';return t.outputs[0]
l.new(tex('Ashdown_ClayPhotograph.png','sRGB'),b.inputs['Base Color']);nm=n.new('ShaderNodeNormalMap');l.new(tex('Ashdown_MineralGL.png','Non-Color'),nm.inputs['Color']);l.new(nm.outputs[0],b.inputs['Normal']);sep=n.new('ShaderNodeSeparateColor');l.new(tex('Ashdown_ORM.png','Non-Color'),sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);l.new(sep.outputs['Blue'],b.inputs['Metallic'])
block,bb=lit('Neutral matte swatch table',(.11,.13,.13),.88)
bpy.ops.mesh.primitive_plane_add(size=200);bpy.context.object.data.materials.append(block)
def face(name,x,y,z,w,h):
 a=[(x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z)];M=bpy.data.meshes.new(name);M.from_pydata(a,[],[(0,1,2,3)]);M.update();M.uv_layers.new();M.uv_layers.active.data.foreach_set('uv',[0,0,1,0,1,1,0,1]);o=bpy.data.objects.new(name,M);s.collection.objects.link(o);M.materials.append(mat);return o
flat=face('Same finite joined photo physically flat (lighting only, no displacement)',.0,.0,.009,.57,.97)
bpy.ops.mesh.primitive_uv_sphere_add(segments=112,ring_count=72,radius=.335,location=(-.79,.01,.335));sphere=bpy.context.object;sphere.name='Actual sampled photo normal/BRDF on smooth UV sphere; no shape-displacement claim';sphere.data.materials.append(mat);[setattr(x,'use_smooth',True)for x in sphere.data.polygons]
bpy.ops.wm.obj_import(filepath=str(P/'SM_URB_Ashdown_Sediment_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);real=bpy.context.selected_objects[0];real.name='Actual inspected closed, displaced Ashdown Near mesh';real.location=(.76-.285,-.485,-.035);real.data.materials.clear();real.data.materials.append(mat)
copies=[]
for i in range(2):
 for j in range(2):copies.append(face('Deliberate duplicate stock control %s,%s'%(i,j),(i-.5)*.57,(j-.5)*.97,.012,.57,.97))
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Controlled neutral open neutral field');s.world.use_nodes=True;bg=s.world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.76,.79,.83,1)
sun=bpy.data.objects.new('Directional finite key light',bpy.data.lights.new('physics study SUN','SUN'));s.collection.objects.link(sun);sun.data.angle=.068
cam=bpy.data.objects.new('Locked swatch camera',bpy.data.cameras.new('same optics'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.005
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=50;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.adaptive_threshold=.019;s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('ASHDOWN_THREADS','4'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_percentage=100;s.view_settings.view_transform='AgX';s.view_settings.exposure=0
receipts={}
for tag,vec,e,w,rep in [('A-neutral-daylight',(-.9,-1.5,2.8),2.,.38,False),('B-low-grazing',(.75,.85,.28),1.65,.17,False),('C-deliberate-2x2-repetition',(-.9,-1.5,2.8),2.,.38,True)]:
 for c in copies:c.hide_render=not rep
 for c in [flat,sphere,real]:c.hide_render=rep
 sun.location=vec;point(sun,(0,0,0));sun.data.energy=e;bg.inputs[1].default_value=w
 cam.location=(0,-2.95,2.)if not rep else(0,-.23,3.);target=(0,.04,.12)if not rep else(0,0,0);point(cam,target);cam.data.ortho_scale=(2.44 if not rep else 2.23);s.render.resolution_x,s.render.resolution_y=((858,440)if not rep else(544,602))
 dest=O/(tag+'.png');s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);receipts[tag]={'image':dest.name,'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'sun_position_m':vec,'sun_energy_W_m_inverse':e,'environment_scale':w,'view_transform':'AgX 0 EV','scene':'deliberate 2×2 repetition control' if rep else 'original RGB/tangent normal/roughness/metal mapped on curved lighting sphere, undisplaced single flat chart and actual registered displaced Near OBJ','glossy/diffuse_bounces':'Cycles physical transport, local software only'}
 (O/'controlled-images.json').write_text(json.dumps({'basis':'Direct offline registered-source material analysis, not a reference image or native Godot capture. AO/height are not baked into the geometry control. A plain repeat is intentionally visible; not sold as a roadway tile.','maps':{k.name:hashlib.sha256(k.read_bytes()).hexdigest()for k in [P/'Ashdown_ClayPhotograph.png',P/'Ashdown_MineralGL.png',P/'Ashdown_ORM.png',P/'SM_URB_Ashdown_Sediment_Near.obj']},'inspections':receipts},indent=2)+'\n')
