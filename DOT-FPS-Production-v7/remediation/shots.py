from pathlib import Path
import bpy,sys
from mathutils import Vector
P=Path(__file__).resolve().parent
s=bpy.context.scene
cams={'in04':((9973,972,1580),(10140,3770,791),20),
      'out04':((9973,5100,1160),(10035,760,920),20),
      'out03':((5553,5100,1160),(5830,760,950),20),
      'apron':((5680,-3350,1040),(5100,-2090,-18),32),
      'service':((8560,-2800,1430),(10040,150,1200),34),
      'post':((8120,-1690,883),(7330,-295,402),34),
      'steel':((12980,-1920,1976),(11300,-48,2540),40),
      'roof':((10830,-5320,5350),(7570,840,4120),33),
      'interior':((5450,-667,1460),(6270,3000,1315),31),
      'street':((1250,-4980,1730),(-1450,1030,1770),42),
      'route':((3170,-5400,1420),(6900,60,715),33)}
def create():
    for k,(pos,tgt,lens) in cams.items():
        name='Review / '+k
        if name in s.objects:continue
        d=bpy.data.cameras.new(name);d.lens=lens;d.clip_start=.004
        c=bpy.data.objects.new(name,d);s.collection.objects.link(c)
        c.location=Vector(pos)*.001;c.rotation_euler=(Vector(tgt)*.001-c.location).to_track_quat('-Z','Y').to_euler()
def render(args):
    create()
    for a in args:
        k,phase,w,samples=a.split('.')
        s.camera=s.objects[{'corner':'Inspect / corner','office':'QC office'}.get(k,'Review / '+k if k in cams else 'View / '+k)]
        s.render.resolution_x=int(w);s.render.resolution_y=round(int(w)*.625)
        s.cycles.samples=int(samples);s.view_layers[0].material_override=bpy.data.materials['clay'] if phase.startswith('clay') else None
        s.render.filepath=str(P/'plates'/(k+'-'+phase+'.png'))
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':render(sys.argv[sys.argv.index('--')+1:])
