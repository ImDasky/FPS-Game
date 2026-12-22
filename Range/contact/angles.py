import sys,bpy
from pathlib import Path
P=Path(__file__).resolve().parent/'plates'
s=bpy.context.scene
s.render.use_persistent_data=True;s.cycles.samples=10
s.render.resolution_x=1024;s.render.resolution_y=640
screen=s.objects['Relay / Low screen']
keys=sys.argv[sys.argv.index('--')+1:] or 'Standing Low Outer Return Root Ground Edge Entry Exit Before Shift'.split()
for k in keys:
 screen.location.x={'Shift':-1.47,'Before':1.47}.get(k,1.47)
 screen.hide_render=k=='Before'
 s.camera=s.objects['Entry' if k in ('Shift','Before') else k]
 s.render.filepath=str(P/('relay-'+k+'.png'))
 bpy.ops.render.render(write_still=True)
