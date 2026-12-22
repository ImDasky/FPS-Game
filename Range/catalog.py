from pathlib import Path
import bpy,math,json,uuid,numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent;D=P/'thumbs';D.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
defs=json.load(open(P/'records/assets.json'))
with bpy.data.libraries.load(str(P/'Environments.blend'),assets_only=True,link=False) as (src,dst):
 dst.collections=sorted(defs)
assert len(dst.collections)==150
s.render.engine='CYCLES';s.cycles.samples=4;s.cycles.use_denoising=True
s.render.resolution_x=s.render.resolution_y=288;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.world=bpy.data.worlds.new('Studio');s.world.color=(.63,.72,.79)
def add(n,d,p,target=Vector()):
 o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
for n,energy,loc,c in [('Key',3.25,(-5,-5,9),(1,.879,.73)),('Rim',2.95,(3,3,4),(.62,.79,1))]:
 d=bpy.data.lights.new(n,'SUN');d.energy=energy;d.angle=.18;d.color=c;add(n,d,loc)
camera=bpy.data.cameras.new('Axonometric');camera.type='ORTHO';camera.clip_end=520;s.camera=add('View',camera,(6,-10,6))
obj=add('Module',None,(0,0,0));obj.instance_type='COLLECTION'
groups=sorted(set(v['role'] for v in defs.values()))
ids={name:str(uuid.uuid5(uuid.NAMESPACE_URL,'urn:dot:range:'+name)) for name in groups}
(P/'blender_assets.cats.txt').write_text('VERSION 1\n\n'+''.join(f'{v}:DOT/Range/{k}:{k}\n' for k,v in ids.items()))
for c in dst.collections:
 k=c.name;entry=defs[k];obj.instance_collection=c
 mid=Vector([(lo+hi)*.0005 for lo,hi in entry['bounds']])
 s.camera.location=mid+Vector((5,-10,18 if entry['role'] in ('Terrain','Approach','Interior') else 5.7))*12
 s.camera.rotation_euler=(mid-s.camera.location).to_track_quat('-Z','Y').to_euler()
 inv=s.camera.rotation_euler.to_matrix().transposed()
 corners=[inv@(o.matrix_world@Vector(p)-mid) for o in c.objects if o.type=='MESH' for p in o.bound_box]
 camera.ortho_scale=2.21*max(max(abs(p.x),abs(p.y)) for p in corners)
 path=D/(entry['code']+'-'+entry['role']+'.png')
 if not path.exists() or path.stat().st_mtime<(P/'Environments.blend').stat().st_mtime:
  s.render.filepath=str(path);bpy.ops.render.render(write_still=True)
 c.asset_data.catalog_id=ids[entry['role']]
 im=bpy.data.images.load(str(path));im.scale(192,192)
 rgba=np.asarray(im.pixels[:],dtype='f').reshape((-1,4))
 rgba[:,:3]=np.clip(rgba[:,:3],0,1)**(1/2.2)
 rgba[:,:3]*=rgba[:,3:]
 pv=c.preview_ensure();pv.image_size=(192,192);pv.image_pixels_float=rgba.ravel()
 assert pv.image_size[0]==192
 bpy.data.images.remove(im)

for o in list(s.objects):bpy.data.objects.remove(o,do_unlink=True)
offsets=[0]
for role in groups:
 offsets.append(offsets[-1]+max(max(abs(v) for v in e['bounds'][0]) for e in defs.values() if e['role']==role)*.002+3)
for j,c in enumerate(dst.collections):
 c.use_fake_user=True
 a=bpy.data.objects.new(c.name,None);s.collection.objects.link(a);a.instance_type='COLLECTION';a.instance_collection=c
 k=groups.index(defs[c.name]['role'])
 a.location=((offsets[k]+offsets[k+1]-offsets[-1])/2,(4.5-j//15)*74,0)
print('Previews',sum(c.preview.image_size[0]>0 for c in dst.collections))
s.name='Asset index'
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.region_3d.view_distance=533
  a.spaces.active.overlay.show_overlays=False
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Range-Library.blend'),compress=True)
