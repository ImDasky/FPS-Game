import sys,bpy
from pathlib import Path
P=Path(__file__).resolve().parent
phase,width,samples,keys,*names=sys.argv[sys.argv.index('--')+1:]
for s in bpy.data.scenes:
 t=s.name[:2]
 if keys!='all' and t not in keys.split(','):continue
 s.render.resolution_x=int(width);s.render.resolution_y=round(int(width)*.625);s.cycles.samples=int(samples)
 s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 s.render.use_persistent_data=True
 for key in names:
  s.camera=s.objects[t+' '+key]
  s.render.filepath=str(P/'plates'/(t+'-'+key+'-'+phase+'.png'))
  bpy.ops.render.render(scene=s.name,write_still=True)
