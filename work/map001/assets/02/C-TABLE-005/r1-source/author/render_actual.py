"""Actual Elsen raw native OBJ + original finish and two real donor sets. Blender Cycles CPU photographs, not native Godot pixels. The neutral inspection ground and optional scale marks are photography aids."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector
ix=sys.argv.index('--');r=Path(sys.argv[ix+1]).resolve();packed=Path(sys.argv[ix+2]).resolve();views=sys.argv[ix+3:];P=r/'production/Map001/Props';A=P/'C-TABLE-005';bpy.ops.wm.read_factory_settings(use_empty=True)
def make(n,base,rou):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*base,1);bs.inputs['Roughness'].default_value=rou;return m,bs,nt
def tx(nt,p,cs):
 n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p),check_existing=True);n.image.colorspace_settings.name=cs;n.interpolation='Linear';n.extension='REPEAT';return n.outputs['Color']
def normal(nt,c,b,q):
 n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=q;nt.links.new(c,n.inputs['Color']);nt.links.new(n.outputs[0],b.inputs['Normal'])
def aim(o,v):o.rotation_euler=(Vector(v)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,loc,target,power,span,col):
 d=bpy.data.lights.new(n,'AREA');d.shape='DISK';d.energy=power;d.size=span;d.color=col;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=loc;aim(o,target)
w,bs,nt=make('Original Sella real licensed wood',(.46,.23,.14),.56);tex=P/'C-TABLE-003/textures';nt.links.new(tx(nt,tex/'Wood092_Color.png','sRGB'),bs.inputs['Base Color']);f=nt.nodes.new('ShaderNodeMath');f.operation='MULTIPLY_ADD';f.inputs[1].default_value=.82;f.inputs[2].default_value=.09;nt.links.new(tx(nt,tex/'Wood092_Roughness.png','Non-Color'),f.inputs[0]);nt.links.new(f.outputs[0],bs.inputs['Roughness']);normal(nt,tx(nt,tex/'Wood092_NormalGL.png','Non-Color'),bs,.72)
cut,bs,nt=make('Genuine original shared timber end role',(.35,.20,.11),.55);nt.links.new(tx(nt,tex/'Sella_original_endcut.png','sRGB'),bs.inputs['Base Color'])
sheet,bs,nt=make('Elsen actual separately authored sage linoleum',(.21,.30,.21),.56);lt=nt.links;ts=A/'textures';lt.new(tx(nt,ts/'Elsen_PressedSheet_BaseColor.png','sRGB'),bs.inputs['Base Color']);sp=nt.nodes.new('ShaderNodeSeparateColor');lt.new(tx(nt,ts/'Elsen_PressedSheet_ARH.png','Non-Color'),sp.inputs[0]);lt.new(sp.outputs['Green'],bs.inputs['Roughness']);normal(nt,tx(nt,ts/'Elsen_PressedSheet_NormalGL.png','Non-Color'),bs,.85)
clay,_,_=make('Neutral entirely textureless inspection material',(.36,.36,.36),.68)
with bpy.data.libraries.load(str(packed),link=False) as (src,dst):dst.materials=[n for n in src.materials if n in ('Tressa original frame','Tressa original rubber','Tressa original zinc')]
by={m.name.rsplit(' ',1)[-1]:m for m in dst.materials};assert len(by)==3
roles={'wood':[w,cut],'edge':[w],'top':[sheet],'paint':[by['frame']],'polymer':[by['rubber']],'zinc':[by['zinc']]}
os={};ntri=0
for role,ms in roles.items():
 pre=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Elsen_{role}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');obs=[o for o in set(bpy.data.objects)-pre if o.type=='MESH'];assert obs
 for o in obs:
  o.data.materials.clear()
  for m in ms:o.data.materials.append(m)
  if role=='wood':
   uv=o.data.uv_layers.active.data
   for p in o.data.polygons:p.material_index=int(abs(1-uv[p.loop_indices[0]].uv.y)>90.)
  ntri+=len(o.data.polygons)
 os[role]=obs
assert ntri==29580,ntri
g,_,_=make('Stage only, neutral ground; not a floor asset',(.17,.18,.175),.82);bpy.ops.mesh.primitive_plane_add(size=45,location=(0,0,-.00005));bpy.context.object.data.materials.append(g)
world=bpy.data.worlds.new('Calibrated neutral diffuse inspection room');world.use_nodes=True;bg=world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.66,.70,.74,1);bg.inputs[1].default_value=.25
s=bpy.context.scene;s.world=world
area('Soft rectangular-window side key',(-1.75,-.74,2.17),(0,0,.50),225,1.56,(1,.94,.85));area('Cool soft room return',(1.47,1.27,1.9),(0,0,.51),104,1.5,(.84,.93,1));area('Narrow back edge wash',(-.60,2.15,1.35),(0,0,.47),43,1.18,(1,.96,.89))
cam=bpy.data.cameras.new('Source camera');cam.clip_start=.003;eye=bpy.data.objects.new('Native source asset camera',cam);bpy.context.collection.objects.link(eye);s.camera=eye;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=104;s.cycles.adaptive_threshold=.016;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=2;s.render.image_settings.file_format='PNG';s.render.resolution_x=895;s.render.resolution_y=665;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
shots={'beauty':((-1.04,-1.43,1.15),(-.005,-.015,.38),43),'alternate':((1.12,.94,.88),(.025,.018,.40),40),'cable-eye':((.18,-.085,1.035),(.341,.203,.724),58),'underside':((.91,-.67,.34),(.371,-.02,.633),40),'edge-band':((-.57,-.65,.825),(-.28,-.30,.714),52),'clay':((-1.04,-1.43,1.15),(0,-.015,.38),43),'neutral':((-.19,-1.78,1.21),(0,0,.39),42),'scale-eye':((-.98,-1.40,1.55),(0,0,.40),45)}
for k in views:
 p,t,l=shots[k];eye.location=p;aim(eye,t);cam.lens=l
 for role,lob in os.items():
  for o in lob:
   for i,m in enumerate(roles[role]):o.data.materials[i]=clay if k=='clay' else m
 s.render.filepath=str(r/'previews'/(k+'.png'));bpy.ops.render.render(write_still=True);print('ELSEN_REAL_ASSET_FRAME',k,ntri,flush=True)
