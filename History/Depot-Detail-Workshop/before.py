import bpy,sys
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
s=bpy.context.scene
cams={
 'switch':((7615,-1280,1607),(8178,-65,1457),46),
 'office':((470,-3690,1830),(1850,0,1940),41),
 'meter':((2710,-1330,1714),(3210,-83,1660),47),
 'grip':((8280,-740,1549),(8040,-183,1443),47)}
def add_cams():
 for n,(loc,tgt,lens) in cams.items():
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new('QC '+n,d);s.collection.objects.link(o)
    o.location=Vector(loc)*.001;o.rotation_euler=(Vector(tgt)*.001-o.location).to_track_quat('-Z','Y').to_euler();d.lens=lens;d.clip_start=.005
def render(name,kind,size=1440,samples=30):
    s.camera=bpy.data.objects['QC '+name];s.cycles.samples=samples
    s.render.resolution_x=size;s.render.resolution_y=int(size*.625)
    s.view_layers[0].material_override=bpy.data.materials['clay'] if kind.endswith('clay') else None
    s.render.filepath=str(P/'plates'/(name+'-'+kind+'.png'));bpy.ops.render.render(write_still=True)
if __name__=='__main__':
 add_cams()
 for n in cams:render(n,'before',1440,34)
