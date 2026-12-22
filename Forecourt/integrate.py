"""Build a separate contact review from the verified, unmodified v7 source."""
import bpy, sys, hashlib, json, random, math
from pathlib import Path
from mathutils import Vector
import numpy as np
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from contact import upgrade,join_wet_edges
s=bpy.context.scene
with open(bpy.data.filepath,'rb') as f:
    assert hashlib.file_digest(f,'sha256').hexdigest()=='991f83b836e5e33e82449c33b5166fbf6ee06de1b277dd552cfd2625dfa3b7b0'
def plain(name,color,rough):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs[0].default_value=(*color,1)
    bs.inputs['Roughness'].default_value=rough
    return mat
def add(collection,name,data,point):
    obj=bpy.data.objects.new(name,data)
    collection.objects.link(obj)
    obj.location=Vector(point)*.001
    return obj
old,new,rows=upgrade(bpy)
seam,stats=join_wet_edges(bpy,new)
# Treat the water above deep joints as optically dense to avoid seeing the bright world below.
deep=seam.data.materials[0].copy()
deep.name='Rain / dark submerged joint'
shader=deep.node_tree.nodes['Principled BSDF']
shader.inputs['Transmission Weight'].default_value=0
deep.node_tree.links.remove(shader.inputs[0].links[0])
shader.inputs[0].default_value=(.009,.012,.014,1)
seam.data.materials[0]=deep
seam.users_collection[0].name='Remedy / ground.901'
new.append(seam)
exec((P/'detail.py').read_text())
grit=chips()
stats['minerals']=grit['count']
new.append(grit)
new.append(backing())
(P/'records/installed.json').write_text(json.dumps(dict(surface=rows,joints=stats),indent=2))
s.render.engine='CYCLES'
s.cycles.samples=14
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.resolution_x=1280
s.render.resolution_y=800
s.render.image_settings.file_format='PNG'
s.render.use_border=False
s.render.use_persistent_data=True
for name,pos,target,lens in [
    ('stripe',(5190,-4170,451),(4700,-3300,-26),48),
    ('approach',(5700,-5400,980),(4700,-2890,255),31)]:
    d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.002
    cam=add(s.collection,'Contact / '+name,d,pos)
    cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
s.camera=s.objects['Contact / stripe']
for space in [a.spaces.active for a in bpy.context.screen.areas if a.type=='VIEW_3D']:
    space.region_3d.view_perspective='CAMERA';space.overlay.show_overlays=False
s['review']='HOLD • 03.5 • forecourt water and mineral trial'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'Freight-A-Contact.blend'),compress=True)
for name in ['stripe','approach']:
    s.camera=s.objects['Contact / '+name]
    for phase in (['after'] if '--after' in sys.argv else ['after','before']):
        for o in old:o.hide_render=o.hide_viewport=phase=='after'
        for o in new:o.hide_render=o.hide_viewport=phase=='before'
        s.render.filepath=str(P/'plates'/f'{name}-{phase}.png')
        bpy.ops.render.render(write_still=True)
