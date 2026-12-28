"""Actual same-lens four-stone façade with one worked corner. Pair images alternate only between old and physically clipped A source; old donor maps and architecture are unchanged."""
from pathlib import Path
import bpy,runpy,sys,os,json,hashlib,math
from mathutils import Matrix
a=sys.argv[sys.argv.index('--')+1:];r,host,surf,out=map(lambda q:Path(q).resolve(),a[:4]);out.mkdir(exist_ok=True,parents=True);orig=r.parents[1];prev=r.parent/'clean-course';script=orig/'source/render_two_courses.py';save=sys.argv[:];sys.argv=[str(script),'--',str(orig),str(host),str(surf),str(out),'none'];src=runpy.run_path(str(script));sys.argv=save
sc=src['sc'];cam=src['cam'];cd=src['cd'];A=src['pbr']('Same original PBR for before and after',prev/'production/A','',True);B=src['pbr']('Original companion PBR',prev/'production/B','',True)
old=src['load'](prev/'production/A/SM_URB_Oriel_DraftedStone_Near.obj',A,(0,0,0));new=src['load'](r/'production/A/SM_URB_Oriel_DraftedStone_Near.obj',A,(0,0,0));comp=src['load'](prev/'production/B/SM_URB_Oriel_DraftedStone_Near.obj',B,(0,0,0));bpy.context.view_layer.update();comp.matrix_world=Matrix.Translation((1.60,0,.24))@Matrix.Rotation(math.pi,4,'Y')@comp.matrix_world
sc.cycles.samples=int(os.getenv('ORIEL_SAMPLES','52'));sc.cycles.adaptive_threshold=.017
frames=[]
def render(tag,state,clay,eye,tgt,lens,res):
 old.hide_render=state!='uncut';new.hide_render=state=='uncut'
 for o,m in [(old,A),(new,A),(comp,B),(src['wall'],src['plaster']),(src['sill'],src['concrete']),(src['fr'],src['co']),(src['seal'],src['fa'])]:o.data.materials[0]=src['clay']if clay else m
 cam.location=eye;src['point'](cam,tgt);cd.lens=lens;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True);f=Path(sc.render.filepath);frames.append({'state':state,'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size,'camera':eye,'target':tgt,'lens_mm':lens,'pixels':res,'clay':clay});(out/'frame-registration.json').write_text(json.dumps({'renderer':bpy.app.version_string+' Cycles CPU; actual imported R11 and clipped R12 Near OBJ. Identical finish parameters, sphere and light arrays, existing actual receiver. Nothing is composited into the renders; no native GPU claim.','frames':frames},indent=2)+'\n');print('ORIEL_REAL_CORNER',tag)
for group,clay,eye,target,lens,size in [('eyeline',False,(.641,-.708,.388),(.498,-.015,.213),54,(690,440)),('clay-side',True,(.655,-.194,.302),(.496,-.015,.221),60,(630,420)),('close-face',False,(.655,-.194,.302),(.496,-.015,.221),60,(630,420))]:
 for state,name in [('uncut','R11'),('worked','R12')]:render(group+'-'+name,state,clay,eye,target,lens,size)
