"""Two deliberately unequal fixed entrance sidelights, not recolours of work on sash-window modules.
Sweep the project-proven physical rounded-ring primitive only; original door, jamb, glass and metal
geometry are not copied. Each pressed housing has a 42mm docking rebate, separate EPDM return and
6.0mm real glazing with a retained 6mm interlock, on individual raised weather stones."""
from pathlib import Path
import sys,json,hashlib
import math
lib,prior,root=map(Path,sys.argv[1:]);raw=prior.read_text();assert hashlib.sha256(raw.encode()).hexdigest()=='c3d82f9d6a406221eb667eac8879bd9f3500b626279d15a92fe29c7cae0691be'
assert hashlib.sha256((lib/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(lib));import part_io as io
io.OUT=root/'native';methods=raw[raw.index('def tri('):raw.index('def emit(')]
# Only the reusable verified sweep/contour writer is borrowed, not a sash profile or pane layout.
methods=methods.replace('z-.0058,z','z-.006,z')
context={'math':math};exec(methods,context);ring=context['ring'];pane=context['pane']
# From outer weather face forward to the captured glazing and back again. End widths/registered bottoms
# directly match the separate left and right actual authored seats at z .103 (deeper than the street face).
profiles={'FixedPressedSides':[(0,.036),(.003,.033),(.045,.033),(.047,.035),(.047,.047),(.041,.047),(.041,.072),(.053,.072),(.053,.078),(.049,.081),(.043,.081),(.043,.092),(.035,.095),(.009,.095),(.006,.099),(.002,.098),(0,.095)],
 'RetainedGlazingBeads':[(.035,.090),(.038,.087),(.045,.087),(.045,.083),(.052,.083),(.058,.088),(.058,.092),(.055,.094),(.042,.094),(.041,.097),(.035,.097)],
 'ContinuousSealBeds':[(.048,.0791),(.053,.0774),(.064,.0774),(.066,.0790),(.064,.0811),(.058,.0811),(.055,.0827),(.050,.0827)]}
# Separate donor and syntax labels for downstream 150mm open interior-compatible door behind this facade.
windows=[('West',.893,1.397,.05747,2.238),('East',2.645,3.094,.06447,2.238)]
reports={}
for far in [False,True]:
 geom={k:io.Mesh() for k in [*profiles,'FixedSixMillimetrePanes']};rects=[]
 for lab,l,r,b,h in windows:
  bounds=(l,r,b,h);segment=3 if far else 7
  for k,seq in profiles.items():ring(geom[k],bounds,seq,.0105,segment,.78)
  # Authentic finite sheet and bevel. Its physical margin is behind the front bead/EPDM overlap.
  glass=(l+.057,r-.057,b+.057,h-.057);pane(geom['FixedSixMillimetrePanes'],glass,.0845,far)
  rects.append({'name':lab,'rebate_outer_rect_xy':bounds,'true_glass_rect_xy':glass,'pane_z_front_m':.0845,'pane_z_back_m':.0785,'native_stone_seat_y_at_z_0_103':b})
 parts={}
 for role,m in geom.items():
  fn='SM_URB_Wicklow'+role+('_LOD1' if far else '')+'_008.obj';res=m.save(fn);f=root/'native'/fn;f.write_text(f.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Wicklow Court fixed sidelight: separate pressed housing, glazing bead, compression seal or true pane.'))
  parts[role]=res|{'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size}
 reports['Far' if far else 'Near']={'component_files':parts,'original_sidelights':rects,'supplied_weather_seal_m':.006}
(root/'checks/original-fixed-sidelights.json').write_text(json.dumps(reports,indent=2)+'\n');print([(k,[p['triangles'] for p in v['component_files'].values()]) for k,v in reports.items()])
