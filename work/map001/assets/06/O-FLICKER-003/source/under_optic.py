"""Additional matched lens view: the first camera sees the wash, NOT the
diffuser. This separate actual close has 1,750 lens hits in the coarse native
mesh ray projection, so the negative control can genuinely test that channel."""
from pathlib import Path
import bpy,json,hashlib
src=Path(__file__).with_name('render_sorel_study.py')
ct={'__file__':str(src),'__name__':'original_fixture_setup'};exec(compile(src.read_text().split('rows=[]',1)[0],str(src),'exec'),ct)
sc=ct['sc'];ob=ct['ob'];rc=ct['rec'];out=ct['dst'];area=ct['lamp'];opal=ct['opal'];tr=ct['linear3'];h=ct['sh']
ct['ctx']['camera']((1.18,-.29,1.47),(1.06,-.101,1.795));sc.cycles.samples=148;sc.cycles.adaptive_min_samples=56;sc.cycles.adaptive_threshold=.018;sc.render.use_border=True;sc.render.use_crop_to_border=True
w,h0=sc.render.resolution_x,sc.render.resolution_y;sc.render.border_min_x=160/w;sc.render.border_max_x=448/w;sc.render.border_min_y=(h0-262)/h0;sc.render.border_max_y=(h0-102)/h0
recs=[]
for label,l,o in [('00-optic-original','source_start_end','optic_start_end'),('01-optic-paired','source_plateau','optic_plateau'),('02-optic-split','source_plateau','optic_start_end')]:
 area.color=tr(rc[l]);opal.inputs['Emission Color'].default_value=[*tr(rc[o]),1.];p=out/(label+'.png');sc.render.filepath=str(p);bpy.ops.render.render(write_still=True);recs.append({'file':p.name,'bytes':p.stat().st_size,'sha256':ct['sh'](p)})
(out/'under-states.json').write_text(json.dumps({'provenance':'Separate physically exposed underside of the actual R2 shelf. Common 628x392 source camera with central cropped render. No fake edge or recolor; remaining limits of primary study apply.','projected_rgb_crop':[160,102,448,262],'camera_blender_xyz':list(ob.location),'fixed_samples':sc.cycles.samples,'frames':recs},indent=2)+'\n')
