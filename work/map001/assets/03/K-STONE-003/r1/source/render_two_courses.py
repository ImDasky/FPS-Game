"""Real authored Oriel meshes and original materials on the existing A-WALL-006 receiver. Matched physical/clay/flat tests; no map, game, target-GPU or approval claim."""
import bpy,sys,os,json,hashlib
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r=Path(args[0]).resolve();host=Path(args[1]).resolve();surf=Path(args[2]).resolve();out=Path(args[3]).resolve();out.mkdir(exist_ok=True,parents=True);P=r/'production';mode=args[4] if len(args)>4 else 'all'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def m(k,col=(.38,.38,.38),rough=.65):
 a=bpy.data.materials.new(k);a.use_nodes=True;b=a.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return a,b
def im(mat,p,cs):
 n=mat.node_tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p),check_existing=True);n.image.colorspace_settings.name=cs;return n.outputs[0]
def pbr(name,p,pre,own=False):
 mat,b=m(name);nodes=mat.node_tree.nodes;l=mat.node_tree.links
 l.new(im(mat,p/(('Oriel_CutStock'if own else pre+'_BaseColor')+'.png'),'sRGB'),b.inputs['Base Color'])
 n=nodes.new('ShaderNodeNormalMap');l.new(im(mat,p/(('Oriel_MicroGL' if own else pre+'_NormalGL')+'.png'),'Non-Color'),n.inputs[1]);l.new(n.outputs['Normal'],b.inputs['Normal'])
 g=nodes.new('ShaderNodeSeparateColor');l.new(im(mat,p/(('Oriel_ORM'if own else pre+'_Roughness')+'.png'),'Non-Color'),g.inputs[0]);l.new(g.outputs['Green'if own else'Red'],b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.43 if own else .5
 return mat
stone=pbr('Oriel warm weathered split face and drafted edge',P,'',True);plaster=pbr('Original A-WALL-006 body painted plaster',surf,'TEX_URB_Plaster_Painted_001');concrete=pbr('Original cast concrete three-sill material',surf,'TEX_URB_Concrete_Cast_001')
clay,b=m('Geometry only uniform neutral 38% clay',(.38,.38,.38),.85);b.inputs['Specular IOR Level'].default_value=.28
def load(f,mt,pos):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.name=f.stem;o.location=pos;o.data.materials.clear();o.data.materials.append(mt);return o
wall=load(host/'SM_URB_ThroughRibbonWall_006.obj',plaster,(-1.2,.25,-1.04));sill=load(host/'SM_URB_ThreeCastWeatherSills_006.obj',concrete,(-1.2,.25,-1.04));co,b=m('Context-only neutral gray for native frame, not source finish claim',(.14,.15,.14),.54)
fr=load(host/'SM_URB_HollowRibbonFrames_006.obj',co,(-1.2,.25,-1.04))
fa,se=m('Recessed native seal black',(.026,.030,.032),.78);seal=load(host/'SM_URB_RecessedGlazingSeals_006.obj',fa,(-1.2,.25,-1.04))
C={}
for l in ['Near','Far','Distant']:
 ob=load(P/('SM_URB_Oriel_DraftedStone_'+l+'.obj'),stone,(0,0,0));ob2=ob.copy();sc.collection.objects.link(ob2);ob2.location.x=.8;C[l]=[ob,ob2];ob.hide_render=True;ob2.hide_render=True
# Exact same native topology, all front vertices deliberately forced to one Z while the genuine joint is retained. Explicit failed control not a deliverable.
flat=[]
for ob in C['Near']:
 n=ob.copy();n.data=ob.data.copy();sc.collection.objects.link(n);n.hide_render=True
 for v in n.data.vertices:
  # OBJ importer stores orientation in object matrix; object-local coordinates match OBJ if object has axis conversion matrix.
  wp=n.matrix_world@v.co
  if -wp.y>.015:
   wp.y=-.020;v.co=n.matrix_world.inverted()@wp
 n.data.update()
 for q in n.data.polygons:q.use_smooth=False
 n.data.materials[0]=clay;flat.append(n)
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,kind,energy,col):
 d=bpy.data.lights.new(n,kind);d.energy=energy;d.color=col;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);return o
sun=light('Low 15-degree cross sun', 'SUN',2.2,(1.0,.97,.90));sun.data.angle=.030;sun.location=(-2.8,-.64,1.70);point(sun,(.45,0,.85))
ret=light('Cool broad window return', 'AREA',11.,(.9,.95,1.));ret.data.shape='DISK';ret.data.size=2.0;ret.location=(.68,-1.36,1.45);point(ret,(.55,0,.12))
wr=bpy.data.worlds.new('Neutral daylight fill');wr.use_nodes=True;wr.node_tree.nodes['Background'].inputs[0].default_value=(.66,.73,.85,1.);wr.node_tree.nodes['Background'].inputs[1].default_value=.29;sc.world=wr
cd=bpy.data.cameras.new('Source inspection');cd.clip_start=.012;cd.clip_end=32;cam=bpy.data.objects.new('Source inspection',cd);sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.environ.get('ORIEL_SAMPLES','56'));sc.cycles.adaptive_threshold=.018;sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('ORIEL_THREADS','5'));sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.18
frames=[];jfile=out/'source-render-index.json'
if jfile.exists():frames=json.loads(jfile.read_text())['frames']
def take(tag,l,style,loc,at,lens,size):
 for key,objs in C.items():
  for o in objs:o.hide_render=key!=l or style=='flat';o.data.materials[0]=clay if style=='clay'else stone
 for o in flat:o.hide_render=style!='flat'
 for o,mat in [(wall,plaster),(sill,concrete),(fr,co),(seal,fa)]:o.data.materials[0]=clay if style in ('clay','flat')else mat
 cam.location=loc;point(cam,at);cd.lens=lens;sc.render.resolution_x,sc.render.resolution_y=size;sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True)
 f=Path(sc.render.filepath);frames[:]=[j for j in frames if j['file']!=f.name];frames.append({'file':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'camera':loc,'target':at,'lens':lens,'size':size,'tier':l,'mode':style,'sun_location':list(sun.location),'sun_energy':sun.data.energy})
 jfile.write_text(json.dumps({'renderer':bpy.app.version_string+' Cycles CPU; actual authored OBJ + PBR, existing original wall/sill/body and actual original glazing frame geometry, contextual neutral frame finish. These are not native Godot pixels.','frames':frames},indent=2)+'\n');print('ORIEL_FRAME',tag,flush=True)
shots=[
('01-split-and-drafted-context','Near','pbr',(.273,-1.15,.447),(.66,0,.180),49,(760,460)),
('02-actual-raised-face-clay','Near','clay',(.778,-.27,.21),(.492,-.016,.145),59,(670,430)),
('03-zero-relief-matched-negative','Near','flat',(.778,-.27,.21),(.492,-.016,.145),59,(670,430)),
('04-edge-and-arris-source','Near','pbr',(.762,-.26,.227),(.49,-.016,.168),52,(680,460)),
('05-two-installed-modules','Far','pbr',(1.70,-2.14,.91),(.77,0,.29),47,(795,470)),
('06-low-distant-detail','Distant','pbr',(.273,-1.15,.447),(.66,0,.180),49,(760,460))]
for i,spec in enumerate(shots):
 if mode=='all' or str(i+1)in mode.split(','):take(*spec)
