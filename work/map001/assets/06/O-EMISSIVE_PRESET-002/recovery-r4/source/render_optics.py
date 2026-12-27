"""New Varris shader inputs + physical clear-layer reference on original A-INT-005 native receiver.
Blender --background --factory-startup -t 3 --python SOURCE -- STUDY ARC_NATIVE TEX_DIR POWDER_DIR RUNTIME OUT
Source records actual optic/assembly geometry, not Godot pixels, and not the earlier missing R3 material.
"""
from pathlib import Path
import bpy,sys,os,json,numpy as np,hashlib,math
from mathutils import Vector
study,wall,tx,powd,runtime,out=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True);a=json.loads((study/'actual-forms.json').read_text());sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();cv=lambda p:Vector((p[0],-p[2],p[1]));used={}
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=80;s.cycles.adaptive_min_samples=30;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.cycles.transparent_max_bounces=5;s.cycles.seed=2084;s.render.resolution_x=660;s.render.resolution_y=396;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8';s.render.image_settings.compression=65
s.world=bpy.data.worlds.new('Controlled neutral workroom');s.world.use_nodes=True;wb=s.world.node_tree.nodes['Background'];wb.inputs[0].default_value=(.57,.62,.70,1);wb.inputs[1].default_value=.18
def m(name):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;return mat,mat.node_tree.nodes,mat.node_tree.links,mat.node_tree.nodes['Principled BSDF']
def img(n,p,cs):
 used[p.name]=sh(p);q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(p),check_existing=True);q.image.colorspace_settings.name=cs;return q
def tr(t):return t/12.92 if t<=.04045 else ((t+.055)/1.055)**2.4
rgb=lambda a:(tr(a[0]),tr(a[1]),tr(a[2]),1)
def realpbr(name,p,prefix,ns,tint=None):
 ma,n,l,b=m(name);base=img(n,p/(prefix+'_BaseColor.png'),'sRGB');rough=img(n,p/(prefix+'_Roughness.png'),'Non-Color');normal=img(n,p/(prefix+'_NormalGL.png'),'Non-Color');q=n.new('ShaderNodeNormalMap');q.inputs['Strength'].default_value=ns;l.new(normal.outputs['Color'],q.inputs['Color']);l.new(q.outputs['Normal'],b.inputs['Normal']);l.new(rough.outputs['Color'],b.inputs['Roughness']);co=base.outputs['Color']
 if tint:
  u=n.new('ShaderNodeMixRGB');u.blend_type='MULTIPLY';u.inputs[0].default_value=1;u.inputs[2].default_value=(*tint,1);l.new(co,u.inputs[1]);co=u.outputs[0]
 l.new(co,b.inputs['Base Color']);return ma
pl=realpbr('Original painted plaster',tx,'TEX_URB_Plaster_Painted_001',1)
en=realpbr('Original powder coating',powd,'TEX_Frame_Powder',.125)
jr=realpbr('Original alternate charcoal baked contact',powd,'TEX_Frame_Powder',.085,(.51,.54,.52))
ca,n,l,b=m('Varris, dark carrier');b.inputs['Base Color'].default_value=(.058,.054,.050,1);b.inputs['Roughness'].default_value=.54;b.inputs['Specular IOR Level'].default_value=.38
ink,n,l,b=m('Varris physical backprinting witness');ctrl=img(n,runtime/'TX_URB_VarrisStairIndex04_Control.png','Non-Color');spl=n.new('ShaderNodeSeparateColor');spl.mode='RGB';l.new(ctrl.outputs['Color'],spl.inputs[0]);m0=n.new('ShaderNodeMixRGB');m0.inputs[1].default_value=rgb((.102,.096,.087));m0.inputs[2].default_value=rgb((.575,.388,.19));l.new(spl.outputs['Red'],m0.inputs[0])
f=n.new('ShaderNodeMath');f.operation='MULTIPLY';f.inputs[1].default_value=.58;l.new(spl.outputs['Green'],f.inputs[0]);m1=n.new('ShaderNodeMixRGB');m1.inputs[2].default_value=(.12,.082,.046,1);l.new(m0.outputs[0],m1.inputs[1]);l.new(f.outputs[0],m1.inputs[0]);l.new(m1.outputs[0],b.inputs['Base Color'])
rough=n.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=.59;rough.inputs['To Max'].default_value=.42;l.new(spl.outputs['Blue'],rough.inputs[0]);l.new(rough.outputs['Result'],b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.34
b.inputs['Emission Color'].default_value=rgb((1.,.674,.287));intens=n.new('ShaderNodeMath');intens.operation='MULTIPLY';intens.inputs[1].default_value=.8;l.new(spl.outputs['Red'],intens.inputs[0]);l.new(intens.outputs[0],b.inputs['Emission Strength'])
cover,n,l,b=m('Low alpha coated optical shell, native-face diagnostic');b.inputs['Base Color'].default_value=(.96,.97,.98,1);b.inputs['Transmission Weight'].default_value=0;b.inputs['Specular IOR Level'].default_value=.53;b.inputs['IOR'].default_value=1.49;b.inputs['Roughness'].default_value=.104;b.inputs['Coat Weight'].default_value=.78;b.inputs['Coat Roughness'].default_value=.099
back=n.new('ShaderNodeNewGeometry');weight=n.new('ShaderNodeMath');weight.operation='SUBTRACT';weight.inputs[0].default_value=1.;l.new(back.outputs['Backfacing'],weight.inputs[1]);alpha=n.new('ShaderNodeMath');alpha.operation='MULTIPLY';alpha.inputs[1].default_value=.036;l.new(weight.outputs[0],alpha.inputs[0]);l.new(alpha.outputs[0],b.inputs['Alpha'])
def make(name,v,faces,mat,ufaces,norm=None):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],faces);me.update();obj=bpy.data.objects.new(name,me);s.collection.objects.link(obj);me.materials.append(mat);u=me.uv_layers.new(name='Source UV')
 for poly,uu in zip(me.polygons,ufaces):
  poly.use_smooth=norm is not None
  for i,coord in zip(poly.loop_indices,uu):u.data[i].uv=coord
 if norm is not None:me.normals_split_custom_set_from_vertices(norm)
 return obj
for f in sorted(wall.glob('SM_*.obj')):
 if 'LOD1'in f.name:continue
 used[f.name]=sh(f);name=f.stem;vv=[];uv=[];faces=[];uf=[]
 off=np.array((1.2445,1.008,.262))if any(k in name for k in ('FoldedServiceLeaf','PressedPickupCup','HungThreeKnuckleLeaves','TwoRearHatStiffeners'))else np.zeros(3)
 for line in f.read_text().splitlines():
  tok=line.split()
  if tok[:1]==['v']:vv.append(cv(np.array(list(map(float,tok[1:4])))+off))
  if tok[:1]==['vt']:uv.append(tuple(map(float,tok[1:3])))
  if tok[:1]==['f']:
   fi=[q.split('/')for q in tok[1:]];faces.append([int(q[0])-1 for q in fi]);uf.append([uv[int(q[1])-1] for q in fi])
 make(name,vv,faces,pl if 'BlindServicePartition'in name else jr if ('PickupCup'in name or 'JournalPins'in name)else en,uf)
station=np.array(a['wall']);parts={}
for name,part in a['parts'].items():
 vv=[cv(p)for p in np.array(part['v'])+station];nn=[cv(p)for p in part['n']];ix=np.array(part['ix']).reshape(-1,3)[:,::-1];us=part['uv'];uf=[[ (us[i][0],1-us[i][1])for i in f]for f in ix]
 parts[name]=make(name,vv,ix,{'BrushedCarrier':ca,'ProtectiveCover':cover,'OpalBackprint':ink}[name],uf,nn);parts[name].visible_shadow=False
def lamp(name,position,look,energy,sx,sy,c):
 q=bpy.data.lights.new(name,'AREA');q.shape='RECTANGLE';q.size=sx;q.size_y=sy;q.energy=energy;q.color=c
 o=bpy.data.objects.new(name,q);s.collection.objects.link(o);o.location=cv(position);o.rotation_euler=(cv(look)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=lamp('Soft return from interior glazing',(.10,2.38,1.65),(.75,1.55,.25),53,1.5,1.35,(.94,.98,1))
strip=lamp('Movable reflected interior sliver',(.77,1.65,.77),(.76,1.56,.25),9,.115,.68,(1,.95,.84))
data=bpy.data.cameras.new('1.62 metre registered eye');cam=bpy.data.objects.new('Witness',data);s.collection.objects.link(cam);s.camera=cam;data.sensor_fit='HORIZONTAL';data.sensor_width=36;data.clip_start=.02;data.clip_end=25
def place(eye,target,lens):
 cam.location=cv(eye);cam.rotation_euler=(cv(target)-cam.location).to_track_quat('-Z','Y').to_euler();data.lens=lens
def light_at(x):
 strip.location=cv((x,1.69,.78));strip.rotation_euler=(cv((.76,1.56,.25))-strip.location).to_track_quat('-Z','Y').to_euler()
notes=[]
def render_named(label,p):
 if os.environ.get('VARRIS_STABLE_LAYER')!='1':
  s.render.filepath=str(p);bpy.ops.render.render(write_still=True);return
 # A spatial low-alpha material is a fractional blend, not actual perforations. Rendering a surface
 # as a low-probability path hit in Cycles can pepper a smooth plate. Use the real visible lower
 # pass and separately rendered real opaque top surface at the same camera, then blend before AgX.
 # No color/blur/denoiser or brightened mask is substituted for a pixel.
 modes={};W,H=660,396;glass_obj=parts['ProtectiveCover']
 for mode in ('lower','optical-layer'):
  upper=mode=='optical-layer';glass_obj.hide_render=not upper
  for obj in bpy.context.scene.objects:
   if obj.type=='MESH':obj.visible_camera=(obj==glass_obj or not upper)
  s.render.film_transparent=upper;alpha.inputs[1].default_value=1.;s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='32'
  er=out/(label+'-'+mode+'.exr');s.render.filepath=str(er);bpy.ops.render.render(write_still=True)
  bi=bpy.data.images.load(str(er),check_existing=False);bi.alpha_mode='PREMUL';arr=np.empty(W*H*4,np.float32);bi.pixels.foreach_get(arr);modes[mode]=arr.reshape(-1,4).copy();bpy.data.images.remove(bi)
 lo=modes['lower'];over=modes['optical-layer'];ale=over[:,3:4];assert (ale.max()>.99 and ale.min()<.001)
 merged=np.ones_like(lo);merged[:,:3]=lo[:,:3]*(1.-.036*ale)+.036*over[:,:3]
 s.render.film_transparent=False;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.color_depth='8'
 for obj in bpy.context.scene.objects:
  if obj.type=='MESH':obj.visible_camera=True
 alpha.inputs[1].default_value=.036;im=bpy.data.images.new('Actual low-alpha composition in scene-linear space',width=W,height=H,alpha=True,float_buffer=True);im.pixels.foreach_set(merged.ravel());im.save_render(str(p),scene=s);bpy.data.images.remove(im)
 (out/(label+'-layer-check.json')).write_text(json.dumps({'method':'Two registered real source geometry radiance passes before AgX; lower times (1 - 0.036 × coverage) plus 0.036 × premultiplied real upper layer. No blur, denoising, fake sparkle or new GPU pixels. Opaque upper uses same roughness, specular, coat, normals and actual 1.5 mm shell. Backfaces suppressed as before.','covered_ge95_pixels':int(np.count_nonzero(ale>.95)),'outside_alpha0_pixels':int(np.count_nonzero(ale==0)),'partial_coverage_pixels':int(np.count_nonzero((ale>0)&(ale<1))),'mask_image_sha256':sh(runtime/'TX_URB_VarrisStairIndex04_Control.png'),'linear_layer_sha256':{k:hashlib.sha256(np.flipud(v.reshape(H,W,4)).copy().tobytes()).hexdigest()for k,v in modes.items()},'source_png_sha256':sh(p)},indent=2)+'\n')

def shot(label,lp,on,cover_on,wide=False,dim=False):
 if os.environ.get('VARRIS_CAPTURES') and label not in os.environ['VARRIS_CAPTURES'].split(','):return
 eye=(.20,1.62,1.77) if wide else (.52,1.62,.855);target=(.99,1.54,.24) if wide else (.76,1.56,.255);lens=34 if wide else 44;place(eye,target,lens);light_at(lp);strip.data.energy=.15 if wide else (.9 if dim else 10.5);key.data.energy=2.6 if dim else 16;wb.inputs[1].default_value=.04 if dim else .12;parts['ProtectiveCover'].hide_render=not cover_on;intens.inputs[1].default_value=.8 if on else 0.;p=out/(label+'.png');render_named(label,p);notes.append({'view':label,'eye':eye,'target':target,'lens_mm':lens,'optical_sheet':cover_on,'emission':.8 if on else 0,'strip_light_x':lp,'dark_room':dim,'sha256':sh(p)})
 (out/'source-render-verify.json').write_text(json.dumps({'id':'O-EMISSIVE_PRESET-002 R4 replacement candidate','images':notes,'actual_materials_or_meshes':used,'native_optical_geometry_sha256':sh(study/'actual-forms.json'),'camera_height_m':1.62,'proof':'Original asset dimensions, UV/control image and positions; actual A-INT-005. Blender Cycles uses actual 0.036 front-facing coverage and coat parameters over the real 1.5mm shell, AgX tonemap, not native Godot alpha-sort, clearcoat or display parity. Not a restored R3 image, native rendered pixels, map installation, target hardware, grading or approval.'},indent=2)+'\n')
shot('01-service-wall-eye',.91,True,True,wide=True)
shot('02-dim-active',.86,True,True,dim=True);shot('03-dim-dormant',.86,False,True,dim=True)
shot('04-left-cover',.89,True,True);shot('05-left-no-cover',.89,True,False)
shot('06-right-cover',1.22,True,True);shot('07-right-no-cover',1.22,True,False)
