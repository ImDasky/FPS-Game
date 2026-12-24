"""CPU asset inspection: immediately reopen the actual shipped OBJ and exported texture maps. Paired incorrect controls are kept out of game content."""
import bpy,sys,math,os,json
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];A=R/'project/Map001/Props/C-BOX_CONTAINER-001';view=sys.argv[-1];quick=os.getenv('TRAY_QUICK')=='1';out=R/'proof'/('quick' if quick else 'plates');out.mkdir(exist_ok=True);bpy.ops.wm.read_factory_settings(use_empty=True)
def mat(k,c,r):
 m=bpy.data.materials.new(k);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=r;return m
def read_obj(folder,fn,prefix,hasmetal,name):
 seen=set(bpy.context.scene.objects);bpy.ops.wm.obj_import(filepath=str(folder/'meshes'/fn),forward_axis='NEGATIVE_Z',up_axis='Y');obj=next(o for o in bpy.context.scene.objects if o not in seen and o.type=='MESH')
 m=mat(name,(1,1,1),1.);tree=m.node_tree;b=tree.nodes.get('Principled BSDF');roles=[('BaseColor','Base Color'),('NormalGL','Normal'),('Roughness','Roughness')]
 if hasmetal:roles.append(('Metallic','Metallic'))
 for nm,tar in roles:
  im=bpy.data.images.load(str(folder/'textures'/(prefix+nm+'.png')),check_existing=True);im.colorspace_settings.name='sRGB' if nm=='BaseColor'else'Non-Color';t=tree.nodes.new('ShaderNodeTexImage');t.image=im
  if nm=='NormalGL':
   no=tree.nodes.new('ShaderNodeNormalMap');tree.links.new(t.outputs['Color'],no.inputs['Color']);tree.links.new(no.outputs['Normal'],b.inputs[tar])
  else:tree.links.new(t.outputs['Color'],b.inputs[tar])
 obj.data.materials.clear();obj.data.materials.append(m);return obj,m
tier='Far'if view=='lod'else'Near';tray,finish=read_obj(A,'SM_Registry_InTray_'+tier+'.obj','RegistryTray_',True,'Office olive enamel, rolled wire, satin cups, original card')
assert len(tray.data.polygons)==json.loads((R/'proof/geometry.json').read_text())[tier]['tris']
bpy.ops.mesh.primitive_plane_add(size=4.8,location=(0,0,-.00005));desk=bpy.context.object;desk.data.materials.append(mat('Neutral solid studio desk',(.19,.17,.135),.62))
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=144 if view in ['beauty','with-ledger']else 72;sc.cycles.adaptive_threshold=.017 if view in ['beauty','with-ledger']else .028;sc.cycles.use_denoising=False;sc.cycles.max_bounces=5;sc.render.threads_mode='FIXED';sc.render.threads=2
sc.render.resolution_x=820 if view in ['beauty','with-ledger']else 640;sc.render.resolution_y=680 if view in ['beauty','with-ledger']else 530;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
sc.world=bpy.data.worlds.new('Neutral soft court-window sky');sc.world.use_nodes=True;bg=sc.world.node_tree.nodes.get('Background');bg.inputs['Color'].default_value=(.70,.79,.84,1);bg.inputs['Strength'].default_value=.18
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,l,t,w,wh,c):
 d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.size,d.size_y=wh;d.energy=w;d.color=c;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=l;aim(o,t)
area('long north window',(-.46,-.17,.71),(0,0,.03),21.,(.28,.63),(1,.94,.82));area('cool edge card',(.49,.17,.47),(0,0,.034),13.8,(.15,.37),(.79,.90,1));area('filing room bounce',(.20,-.66,.25),(0,-.02,.038),7.,(.48,.31),(.96,.965,.94))
c=bpy.data.cameras.new('Real prop inspection');cam=bpy.data.objects.new('Inspection',c);sc.collection.objects.link(cam);sc.camera=cam;c.sensor_width=36;c.clip_start=.002
def place(pos,tar,lens):cam.location=pos;aim(cam,tar);c.lens=lens
place((.355,-.503,.351),(0,-.002,.034),52.)
if view in ['with-ledger','stack','seat','hover']:
 if view=='with-ledger':
  L=Path(os.environ.get('FEN_TRAY_LEDGER_ASSET',str(R.parent/'ledger/project/Map001/Props/C-BOOK_MAGAZINE-001')));book,mm=read_obj(L,'SM_Basin_Register_Near.obj','BasinRegister_',False,'Actual original civic register');book.location.z=.01258;place((.278,-.492,.43),(-.006,-.002,.033),54)
 else:
  other=tray.copy();sc.collection.objects.link(other);other.location.z=.0764 if view=='hover'else.0704
  if view=='stack':place((.37,-.56,.31),(0,-.002,.073),52)
  else:place((.13,-.310,.141),(.111,-.151,.073),86)
elif view=='alternate':place((-.384,.436,.313),(0,.001,.03),48)
elif view=='neutral':place((.05,-.32,.52),(0,0,.026),54)
elif view in ['contact','matte-control']:
 place((.197,-.286,.154),(.108,-.145,.060),68)
 if view=='matte-control':
  pp=finish.node_tree.nodes.get('Principled BSDF')
  for key in ['Metallic','Roughness','Normal']:
   socket=pp.inputs[key]
   for link in list(socket.links):finish.node_tree.links.remove(link)
  pp.inputs['Metallic'].default_value=0.;pp.inputs['Roughness'].default_value=.86
elif view=='label':place((.127,-.265,.078),(.0618,-.163,.031),69)
elif view in ['clay','blocked-wall','wire','scale','slot','filled-slot']:
 cl=mat('Untextured physically lit ivory-gray clay',(.39,.405,.375),.62);tray.data.materials.clear();tray.data.materials.append(cl);place((.32,-.45,.195),(0,-.005,.038),46)
 if view=='blocked-wall':
  bpy.ops.mesh.primitive_cube_add(size=1,location=(.117,.043,.049));t=bpy.context.object;t.dimensions=(.002,.210,.039);t.data.materials.append(cl)
 if view in ['slot','filled-slot']:
  place((.040,-.110,.256),(.085,.00,.011),76)
  if view=='filled-slot':
   bpy.ops.mesh.primitive_cube_add(size=1,location=(.085,0,.0112));t=bpy.context.object;t.dimensions=(.0074,.136,.0008);t.data.materials.append(cl)
 if view=='wire':
  ink=mat('Wire view topology',(.028,.035,.034),.65);w=tray.copy();w.data=tray.data.copy();sc.collection.objects.link(w);w.data.materials.clear();w.data.materials.append(ink);w.modifiers.new('Actual topology','WIREFRAME').thickness=.00018
 if view=='scale':
  place((.37,-.575,.38),(.008,-.009,.032),51);mark=mat('Metric scale marks',(.032,.034,.027),.79)
  def box(l,dim,m):bpy.ops.mesh.primitive_cube_add(size=1,location=l);o=bpy.context.object;o.dimensions=dim;o.data.materials.append(m)
  box((.148,-.055,.0012),(.012,.100,.0024),cl)
  for j in range(11):box((.149,-.105+.010*j,.00255),(.009 if j%5==0 else .004,.00075,.0003),mark)
elif view=='lod':place((.36,-.74,.43),(0,0,.03),42)
if quick:sc.cycles.samples=7;sc.render.resolution_percentage=48
sc.render.filepath=str(out/(view+'.png'));bpy.ops.render.render(write_still=True)
