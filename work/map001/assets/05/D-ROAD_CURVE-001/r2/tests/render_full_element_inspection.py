"""Full-object inspection series. Fixed camera selected by projecting the actual surveyed 12m street footprint before rendering; matte, wire and real surface use identical framing."""
import runpy,sys
from pathlib import Path
from mathutils import Vector
sys.argv+=['--views','__prepare_source_only__'];r=runpy.run_path(str(Path(__file__).resolve().with_name('render_palmer.py')),run_name='__main__');sc=r['sc'];cam=r['obj'];assets=r['first'];invisible=r['wrong']+r['other']
for o in invisible:o.hide_render=True
for o in assets:o.hide_render=False
cam.location=(-6.4,-4.1,9.4);cam.rotation_euler=(Vector((2.6,2.25,-.36))-cam.location).to_track_quat('-Z','Y').to_euler();r['camera'].lens=33.;sc.cycles.samples=48
for name,mat in [('06-complete-element',None),('04-complete-topology',r['wire']),('07-complete-real-clay',r['gray'])]:
 for o in assets:
  for sl in o.material_slots:
   if mat:sl.link='OBJECT';sl.material=mat
   else:sl.link='DATA'
 sc.render.filepath=str(r['k'].out/(name+'.png'));r['bpy'].ops.render.render(write_still=True)
