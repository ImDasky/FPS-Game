"""Actual imported native face geometry macro, physical scale and same lighting, original PBR vs neutral clay."""
from pathlib import Path
import json,sys,bpy,hashlib,numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];host=Path(sys.argv[sys.argv.index('--')+1]);source=json.loads((r/'tests/native-motion-primary.json').read_text());cust=json.loads((r/'source/original-host-custody.json').read_text());pins=cust['original_plaster_material_source_pin'];face=[np.array(a).reshape(-1,3,3)for a in source['actual_native_closed_face_vertices_by_role']];uv=[np.array(a).reshape(-1,3,2)for a in source['actual_native_face_uv_by_role']]
for k,v in pins.items():p=host/k;assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256']
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=720;sc.render.resolution_y=340;sc.render.resolution_percentage=100
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
sc.world=bpy.data.worlds.new('Neutral macro review environment');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.42,.46,.49,1);bg.inputs[1].default_value=.32
pbr=bpy.data.materials.new('Actual original shared plaster PBR');pbr.use_nodes=True;nt=pbr.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value=0.
maps={}
for k,v in pins.items():
 if k.endswith('_BaseColor.png')or k.endswith('_Roughness.png')or k.endswith('_NormalGL.png'):
  a=nt.nodes.new('ShaderNodeTexImage');a.image=bpy.data.images.load(str(host/k));a.image.colorspace_settings.name='sRGB'if k.endswith('_BaseColor.png')else 'Non-Color';maps[k.split('_')[-1]]=a
nt.links.new(maps['BaseColor.png'].outputs['Color'],bs.inputs['Base Color']);nt.links.new(maps['Roughness.png'].outputs['Color'],bs.inputs['Roughness']);norm=nt.nodes.new('ShaderNodeNormalMap');norm.inputs['Strength'].default_value=.25;nt.links.new(maps['NormalGL.png'].outputs['Color'],norm.inputs['Color']);nt.links.new(norm.outputs['Normal'],bs.inputs['Normal'])
clay=bpy.data.materials.new('Textureless neutral clay');clay.use_nodes=True;q=clay.node_tree.nodes.get('Principled BSDF');q.inputs['Base Color'].default_value=(.45,.45,.45,1);q.inputs['Roughness'].default_value=.78
objs=[]
for k,(s,x) in enumerate([([.031,.026,.031],-.023),([.027,.035,.027],.023)]):
 v=face[k].reshape(-1,3)*np.array(s);v=v[:,[0,2,1]];v[:,1]*=-1;v[:,0]+=x
 # Godot native face winding is clockwise. Flip index winding for Blender, preserving native UV mapping.
 triangles=[(j,j+2,j+1)for j in range(0,len(v),3)];m=bpy.data.meshes.new('Reopened actual Godot flake triangles '+str(k));m.from_pydata(v.tolist(),[],triangles);m.update()
 u=m.uv_layers.new(name='Native source UV');t=uv[k].reshape(-1,2)
 for poly in m.polygons:
  for loop_idx in poly.loop_indices:i=m.loops[loop_idx].vertex_index;u.data[loop_idx].uv=(float(t[i,0]),float(1.-t[i,1]))
 m.materials.append(pbr);o=bpy.data.objects.new('Actual native role '+str(k),m);sc.collection.objects.link(o);objs.append(o)
 o.location=(0,0,0)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for name,pos,power,width in [('Neutral macro key',(-.07,-.12,.095),.65,.09),('Soft side fill',(.08,.015,.09),.24,.06)]:
 l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=width;o=bpy.data.objects.new(name,l);sc.collection.objects.link(o);o.location=pos;aim(o,(0,0,0))
cam=bpy.data.cameras.new('Actual macro camera');o=bpy.data.objects.new('Actual macro camera',cam);sc.collection.objects.link(o);o.location=(.016,-.124,.085);aim(o,(0,0,0));cam.type='ORTHO';cam.ortho_scale=.095;cam.clip_start=.001;cam.clip_end=1;sc.camera=o
for tag,mat in [('pbr',pbr),('clay',clay)]:
 for ob in objs:ob.data.materials[0]=mat
 sc.render.filepath=str(r/'previews'/f'actual-native-flake-macro-{tag}.png');bpy.ops.render.render(write_still=True)
print('Actual source macro render of',sum(len(a.data.polygons)for a in objs),'native triangles, two real calibrated source meshes, actual original PBR texture path and matched neutral clay.')
