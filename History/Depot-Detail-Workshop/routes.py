"""Reproduce the approach, yard and next study baseline from the revised scene."""
import bpy,sys
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
s=bpy.context.scene
for name in sys.argv[sys.argv.index('--')+1:]:
 if name=='ground':
    data=bpy.data.cameras.new('Next square metre')
    cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam)
    cam.location=Vector((5.68,-3.35,1.04))
    cam.rotation_euler=(Vector((5.10,-2.09,-.018))-cam.location).to_track_quat('-Z','Y').to_euler()
    data.lens=32
    s.camera=cam
 else:s.camera=s.objects[{'entry':'View / eye','yard':'View / yard'}[name]]
 s.render.resolution_x,s.render.resolution_y,s.cycles.samples={'entry':(1440,900,32),'yard':(1840,1150,52),'ground':(1200,750,18)}[name]
 s.render.filepath=str(p/'plates'/(name+('-baseline' if name=='ground' else '-after')+'.png'))
 bpy.ops.render.render(write_still=True)
