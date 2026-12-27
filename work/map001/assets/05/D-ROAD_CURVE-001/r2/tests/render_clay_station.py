"""Additional actual uniform-gray source optic. No texture, roughness or normal map contributes to any asset pixel."""
import runpy,sys
from pathlib import Path
from mathutils import Vector
sys.argv+=['--views','__prepare_actual_scene_only__']
s=runpy.run_path(str(Path(__file__).resolve().with_name('render_palmer.py')),run_name='__main__')
for o in s['first']+s['other']+s['wrong']:
 o.hide_render=o not in s['first']
 if o in s['first']:
  for m in o.material_slots:m.link='OBJECT';m.material=s['gray']
cam=s['obj'];cam.location=(-6.4,-4.1,9.4);cam.rotation_euler=(Vector((4.2,2.1,0))-cam.location).to_track_quat('-Z','Y').to_euler();s['camera'].lens=31.;s['sc'].render.filepath=str(s['k'].out/'07-untextured-single.png')
s['bpy'].ops.render.render(write_still=True)
