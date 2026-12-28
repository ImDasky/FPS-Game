"""CPU Cycles studio photograph of actual Atley native OBJ plus exact source PBR maps, no illustrated input. Use ATLEY_PROOF to select quick or final (final default)."""
import bpy,sys,json,math,os
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve();P=R/'production';A=P/'Map001/Props/C-CHAIR-004';q=json.loads((R/'proof/finish-roles.json').read_text());g=json.loads((R/'proof/geometry.json').read_text());bpy.ops.wm.read_factory_settings(use_empty=True)
def base(n,c,rough,metal=0):
 m=bpy.data.materials.new(n);m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=tuple(c)+(1,);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return m,b,nt
def tx(nt,p,cs):
 u=nt.nodes.new('ShaderNodeTexImage');u.image=bpy.data.images.load(str(P/p),check_existing=True);u.image.colorspace_settings.name=cs;u.extension='REPEAT'
 if abs(curr_scale-1)>1e-7:
  uv=nt.nodes.get('Actual upholstery UV period')
  if not uv:
   uv=nt.nodes.new('ShaderNodeVectorMath');uv.operation='SCALE';uv.name='Actual upholstery UV period';uv.inputs['Scale'].default_value=curr_scale
   coords=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(coords.outputs['UV'],uv.inputs[0])
  nt.links.new(uv.outputs[0],u.inputs['Vector'])
 return u.outputs['Color']
mats={};objs={};tris=0
for k,v in q.items():
 curr_scale=v.get('uv_scale',1.0);m,b,nt=base(v['description'],(.4,.4,.4),.6,v['metallic']);mats[k]=m;im=v['images'];b.inputs['Specular IOR Level'].default_value=v.get('specular_level',.50)
 for c,ch in [('BaseColor','Base Color'),('Roughness','Roughness'),('Metallic','Metallic')]:
  if c in im:nt.links.new(tx(nt,im[c],'sRGB' if c=='BaseColor' else 'Non-Color'),b.inputs[ch])
 n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=v['normal_strength'];nt.links.new(tx(nt,im['NormalGL'],'Non-Color'),n.inputs['Color']);nt.links.new(n.outputs[0],b.inputs['Normal'])
 obs=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(A/'meshes'/f'SM_Atley_{k}_Near.obj'),forward_axis='NEGATIVE_Z',up_axis='Y');used=[o for o in set(bpy.data.objects)-obs if o.type=='MESH'];objs[k]=used
 for o in used:o.data.materials.clear();o.data.materials.append(m);tris+=len(o.data.polygons)
assert tris==g['Near']['triangles']
clay,_,_=base('Genuine untextured geometry',(.43,.43,.43),.65);floor,_,_=base('Slate neutral studio floor not inventory',(.20,.21,.204),.77)
bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,-.00006));bpy.context.object.data.materials.append(floor)
def aim(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def light(n,pos,watts,size,col,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=watts;d.shape='RECTANGLE';d.size=size;d.size_y=size*.83;d.color=col;o=bpy.data.objects.new(n,d);bpy.context.collection.objects.link(o);o.location=pos;aim(o,t)
s=bpy.context.scene;w=bpy.data.worlds.new('Legible neutral diffuse room');s.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(.71,.75,.79,1);bg.inputs[1].default_value=.30
light('North broad window',(-1.38,-1.24,2.04),180,1.4,(1,.94,.86),(0,0,.49));light('Rear bevel light',(1.38,.81,1.68),85,1.2,(.81,.91,1),(0,0,.48));light('Subtle reflected door aperture',(-.57,1.75,1.19),48,.64,(1,.96,.89),(0,0,.62))
c=bpy.data.cameras.new('First-person asset camera');c.clip_start=.008;o=bpy.data.objects.new('Atley photograph',c);bpy.context.collection.objects.link(o);s.camera=o;s.render.engine='CYCLES';s.cycles.device='CPU';quick=os.environ.get('ATLEY_PROOF','final')=='quick';s.cycles.samples=14 if quick else 100;s.cycles.adaptive_threshold=.025 if quick else .012;s.cycles.use_denoising=False;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=1 if quick else 2;s.render.image_settings.file_format='PNG';s.render.resolution_x=450 if quick else 780;s.render.resolution_y=465 if quick else 805;s.render.resolution_percentage=100;s.view_settings.view_transform='AgX'
poses={'beauty':((.91,-1.28,1.06),(0,0,.422),49),'rear':((-.84,1.11,.94),(0,-.005,.417),48),'neutral':((.28,-1.50,.86),(0,.015,.408),48),'clay':((.91,-1.28,1.06),(0,0,.422),49),'first-person':((-.75,-1.2,1.60),(0,0,.44),44),'stitch':((.26,-.52,.71),(.156,-.066,.458),68),'yoke':((-.42,.46,.54),(-.111,.202,.52),62)}
compare=os.environ.get('ATLEY_MATCH','')=='1';dest=Path(os.environ.get('ATLEY_OUTPUT',str(R/'previews')))
if compare:
 s.render.resolution_x=600;s.render.resolution_y=620;s.cycles.samples=124;s.cycles.adaptive_threshold=.0105;s.cycles.use_denoising=False;s.cycles.seed=1703;s.render.threads=2
poses['seat-contract']=((.28,-.56,.76),(.015,.018,.442),43)
for k in args[1:]:
 if k=='pack':
  bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'Atley_Source_R1-2_Stern_and_Contract.blend'),compress=True);continue
 a,t,l=poses[k];o.location=a;aim(o,t);c.lens=l
 for role,obs in objs.items():
  for ob in obs:ob.data.materials[0]=clay if k=='clay' else mats[role]
 folder=(dest if compare else R/('quick-inspection' if quick else 'previews'));folder.mkdir(parents=True,exist_ok=True);s.render.filepath=str(folder/(k+'.png'));bpy.ops.render.render(write_still=True);print('ATLEY_SOURCE_FRAME',k,tris,flush=True)
