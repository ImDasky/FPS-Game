import bpy,sys,json
from pathlib import Path
P=Path(__file__).resolve().parent
phase,width,samples,*keys=sys.argv[sys.argv.index('--')+1:]
allshots={}
for s in bpy.data.scenes:
 n=s.name[:2]
 allshots[s.name]=[(o.instance_collection.name,[round(f,3) for f in o.location]) for o in s.objects if o.instance_collection]
 if keys and n not in keys:continue
 s.render.resolution_x=int(width);s.render.resolution_y=int(int(width)*.625);s.cycles.samples=int(samples)
 s.render.filepath=str(P/'plates'/(phase+n+'.png'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
 bpy.ops.render.render(scene=s.name,write_still=True)
assert len(allshots)==10
assert len({c for l in allshots.values() for c,p in l})==60
(P/'records/placements.json').write_text(json.dumps(allshots,indent=1))
