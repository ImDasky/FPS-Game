from pathlib import Path
import bpy,sys
from mathutils import Vector
P=Path(__file__).resolve().parent
s=bpy.context.scene
cams={'corner':((913,-715,1456),(727,-16,1162),49),
      'cross':((1715,-710,1760),(1250,5,1813),52),
      'elevation':((1800,-4910,1875),(1800,0,1875),51),
      'ribbon':((4276,-2680,3140),(2390,1210,4040),41),
      'angle':((3704,-2140,1786),(2150,0,1740),42),
      'sign':((580,-1860,2150),(1630,-70,2770),40)}
def create():
    for k,(pos,tgt,f) in cams.items():
        name='Inspect / '+k
        if name in s.objects:continue
        cam=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,cam);s.collection.objects.link(o)
        o.location=Vector(pos)*.001;o.rotation_euler=(Vector(tgt)*.001-o.location).to_track_quat('-Z','Y').to_euler();cam.lens=f;cam.clip_start=.005
def render(outs):
    create()
    for name in outs:
        k,mode,w,smp=name.split('.')
        s.camera=s.objects['Inspect / '+k if k in cams else ('QC office' if k=='office' else 'View / '+k)]
        s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*.625);s.cycles.samples=int(smp)
        s.view_layers[0].material_override=bpy.data.materials['clay'] if 'clay' in mode else None
        s.render.filepath=str(P/'plates'/(k+'-'+mode+'.png'));bpy.ops.render.render(write_still=True)
if __name__=='__main__':render(sys.argv[sys.argv.index('--')+1:])
