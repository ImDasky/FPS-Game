"""Real dual-stock assembly, same frozen atelier light, same imported original A-WALL-006 receiver and crop as R1. No post color grading or painting of source screenshots."""
from pathlib import Path
import bpy,runpy,sys,os,json,hashlib,math
from mathutils import Vector,Matrix
a=sys.argv[sys.argv.index('--')+1:];r,host,surf,out=map(lambda x:Path(x).resolve(),a[:4]);out.mkdir(exist_ok=True,parents=True);orig=r.parents[1];script=orig/'source/render_two_courses.py'
keep=sys.argv[:];sys.argv=[str(script),'--',str(orig),str(host),str(surf),str(out),'none'];src=runpy.run_path(str(script));sys.argv=keep
sc=src['sc'];cd=src['cd'];cam=src['cam'];for_center=Vector((.80,0,.12));orig_pair=src['C']
sets={};stock={}
for k in ['A','B']:
 p=r/'production'/k;mt=src['pbr']('Actual registered sandstone '+k,p,'',True);stock[k]=mt
 for l in ['Near','Far','Distant']:
  o=src['load'](p/('SM_URB_Oriel_DraftedStone_'+l+'.obj'),mt,(0,0,0));bpy.context.view_layer.update()
  if k=='B':o.matrix_world=Matrix.Translation((1.60,0,.240))@Matrix.Rotation(math.pi,4,'Y')@o.matrix_world
  sets[k,l]=o;o.hide_render=True
bpy.context.view_layer.update()
sc.cycles.samples=int(os.getenv('ORIEL_SAMPLES','65'));sc.cycles.adaptive_threshold=.017
d=[]
def take(tag,tier,typ,eye,at,lens,dim):
 for (s,l),o in sets.items():
  o.hide_render=tier!=l;o.data.materials[0]=src['clay']if typ=='clay' else stock[s]
 for objs in orig_pair.values():
  for o in objs:o.hide_render=True
 if typ=='repeat-original':
  for o in orig_pair[tier]:o.hide_render=False;o.data.materials[0]=src['stone']
  for o in sets.values():o.hide_render=True
 for o,mat in [(src['wall'],src['plaster']),(src['sill'],src['concrete']),(src['fr'],src['co']),(src['seal'],src['fa'])]:o.data.materials[0]=src['clay'] if typ=='clay'else mat
 cam.location=eye;src['point'](cam,at);cd.lens=lens;sc.render.resolution_x,sc.render.resolution_y=dim;sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True);fp=Path(sc.render.filepath);d.append({'frame':fp.name,'lens':lens,'eye':eye,'target':at,'render_size':dim,'source':typ,'LOD':tier,'bytes':fp.stat().st_size,'sha256':hashlib.sha256(fp.read_bytes()).hexdigest()});(out/'raw-source-render-index.json').write_text(json.dumps({'engine':bpy.app.version_string+' original Cycles CPU; original A-WALL-006 structure/sill/frames, four real independently registered source solids. No GPU-native or whole-game visual claim.','transform_B_native':'rotation 180° about +Z, origin [1.60,0.24,0] m. R1 and R1.1 shots use exactly matched camera and source illumination.','frames':d},indent=2)+'\n');print('ORIEL_4x',tag,flush=True)
frames=[
('01-buff-registered-player','Near','new pair',(.273,-1.15,.447),(.66,0,.180),49,(760,460)),
('02-buff-actual-split-detail','Near','new pair',(.762,-.26,.227),(.49,-.016,.168),52,(680,460)),
('03-four-unique-installed','Far','new pair',(1.70,-2.14,.91),(.77,0,.29),47,(795,470)),
('04-true-clay-registered','Near','clay',(.671,-.388,.227),(.489,-.016,.133),54,(740,480)),
('05-four-r1-original-matched','Near','repeat-original',(.16,-1.95,.30),(.77,0,.18),51,(945,470)),
('06-four-buff-r11-matched','Near','new pair',(.16,-1.95,.30),(.77,0,.18),51,(945,470)),
('07-far-tier-player','Distant','new pair',(.273,-1.15,.447),(.66,0,.180),49,(760,460))]
for f in frames:take(*f)
