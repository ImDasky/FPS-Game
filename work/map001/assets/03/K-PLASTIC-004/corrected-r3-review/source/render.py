"""Staged Cycles source inspection from genuine native indices, normals, seams and imported PNGs. No Godot GPU pixels."""
import sys,json,hashlib,bpy,numpy as np,math
from pathlib import Path
from mathutils import Vector
argv=sys.argv[sys.argv.index('--')+1:];N,P,O=map(lambda v:Path(v).resolve(),argv[:3]);only=set(argv[3].split(',')) if len(argv)>3 else None
sys.path.insert(0,str(Path(__file__).resolve().parent));from verified_corner_normals import assign
normals_receipts=[];O.mkdir(exist_ok=True,parents=True);truth=json.loads((N/'native.json').read_text());assert truth['pass']
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=True;S.cycles.samples=112;S.cycles.adaptive_threshold=.009;S.cycles.seed=867;S.cycles.max_bounces=5;S.cycles.diffuse_bounces=3;S.view_settings.view_transform='AgX';S.view_settings.look='None';S.render.resolution_percentage=100;S.render.image_settings.color_mode='RGB';S.render.image_settings.file_format='PNG'
ww=bpy.data.worlds.new('soft gray, no photographic background');ww.use_nodes=True;S.world=ww;bg=ww.node_tree.nodes['Background'];bg.inputs[0].default_value=(.52,.54,.55,1);bg.inputs[1].default_value=.36
def lin(s):
 s=np.array(s)/255.;return np.where(s<=.04045,s/12.92,((s+.055)/1.055)**2.4).tolist()
def mat(n,c,r,spec=.4):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes['Principled BSDF'];p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=r;p.inputs['IOR'].default_value=1.49;p.inputs['Specular IOR Level'].default_value=spec;p.inputs['Metallic'].default_value=0.;return m,p
def finish(role,rough=True):
 m,p=mat(('rated shoulder and wipe' if rough else 'uniform finish control')+' '+role,lin([48,50,50]),.724)
 for f in truth['fields']:
  v=f['role']
  if v not in ['BaseColor','Surface','NormalGL_'+role]:continue
  path=P/Path(f['path']).name;assert H(path)==f['sha']
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(path),check_existing=True);t.image.colorspace_settings.name='sRGB' if v=='BaseColor' else 'Non-Color';t.extension='REPEAT';t.interpolation='Linear';lk=m.node_tree.links.new
  if v=='BaseColor':lk(t.outputs['Color'],p.inputs['Base Color'])
  elif v=='Surface':
   if rough:sep=m.node_tree.nodes.new('ShaderNodeSeparateColor');lk(t.outputs['Color'],sep.inputs[0]);lk(sep.outputs['Green'],p.inputs['Roughness'])
  else:
   nm=m.node_tree.nodes.new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map='actual metric receiver';nm.inputs['Strength'].default_value=.4 if role=='Micro' else 1.;lk(t.outputs['Color'],nm.inputs['Color']);lk(nm.outputs[0],p.inputs['Normal'])
 return m
physical=finish('Micro');far=finish('Far');fixed=finish('Micro',False);foil=physical.copy();foil.name="deliberately wrong warm metal control";foil.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1.0;gray=mat('rubber form neutral clay (all maps disabled)',(.36,.37,.375),.69,.24)[0];bulk=mat('body compound',lin([48,50,50]),.72)[0];back=mat('warm gray studio ground',(.19,.193,.173),.76,.22)[0]
def coord(x):x=np.array(x);return np.c_[x[:,0],-x[:,2],x[:,1]]
objects={};natives={}
for source in truth['native']:
 k=source['name'];f=N/(k+'-native.json');assert H(f)==source['sha'];natives[k]=source['sha'];arrays=json.loads(f.read_text());obs=[]
 for j,s in enumerate(arrays):
  pos=coord(s['p']);norm=coord(s['n']);ids=np.array(s['indices'])[:,[0,2,1]];uv=np.array(s['uv']);uv[:,1]=1-uv[:,1]
  me=bpy.data.meshes.new(k+' native '+str(j));me.from_pydata(pos,[],ids);me.update();report=assign(me,norm,'swatch/'+k+'/'+str(j),.05);normals_receipts.append(report);layer=me.uv_layers.new(name='actual metric receiver')
  for face in me.polygons:
   face.use_smooth=True
   for li in face.loop_indices:layer.data[li].uv=uv[me.loops[li].vertex_index]
  me.materials.append(bulk if j else physical if k=='near' else far);o=bpy.data.objects.new(k+' / '+str(j),me);S.collection.objects.link(o);obs.append(o)
 objects[k]=obs
(O/'corner-readback.json').write_text(json.dumps(normals_receipts,indent=2)+'\n')
bpy.ops.mesh.primitive_plane_add(size=5,location=(0,0,-.002105));floor=bpy.context.object;floor.data.materials.append(back)
cam=bpy.data.cameras.new('constrained inspection optics');co=bpy.data.objects.new('camera',cam);S.collection.objects.link(co);S.camera=co;cam.type='ORTHO';cam.clip_start=.00003;cam.clip_end=10
def camset(loc,at,width,size):
 co.location=loc;co.rotation_euler=(Vector(at)-co.location).to_track_quat('-Z','Y').to_euler();cam.ortho_scale=width;S.render.resolution_x,S.render.resolution_y=size
def lamp(n,loc,at,w,size,sy,col,kind='AREA'):
 lt=bpy.data.lights.new(n,kind);ob=bpy.data.objects.new(n,lt);S.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler();lt.energy=w;lt.color=col
 if kind=='AREA':lt.shape='RECTANGLE';lt.size=size;lt.size_y=sy
 else:lt.angle=size
 return ob,w
lights=[lamp('large neutral opening',(-.16,.15,.17),(0,0,0),.85,.16,.14,(1.,.97,.91)),lamp('narrow cool return',(.12,-.065,.10),(0,0,0),.33,.024,.16,(.91,.95,1.)),lamp('soft background strip',(.09,.075,.16),(0,0,0),.17,.085,.14,(1.,.97,.93))]
def setup(keys,exp=1):
 for k,obs in objects.items():
  for j,o in enumerate(obs):
   o.hide_render=k not in keys;o.location=(0,0,0);o.rotation_euler=(0,0,0);o.data.materials[0]=bulk if j else physical if k=='near' else far
 floor.hide_render=False;bg.inputs[1].default_value=.36*exp
 for o,w in lights:o.data.energy=w*exp
def change(k,m,both=False):
 for b in objects[k] if both else objects[k][:1]:b.data.materials[0]=m
def place(k,where):
 for o in objects[k]:o.location=where
ledger=json.loads((O/'render-ledger.json').read_text()) if (O/'render-ledger.json').exists() else {}
def shot(k,note):
 if only and k not in only:return
 S.render.filepath=str(O/(k+'.png'));bpy.ops.render.render(write_still=True)
 ledger[k]={'sha':H(O/(k+'.png')),'note':note,'source':'Blender 4.3.2 Cycles CPU source simulation using exact native exported mesh, UVs, normals and validated source textures. NOT native Godot gameplay screenshot. AO is not multiplied into direct color.','native_source_sha':{k:natives[k] for k,obs in objects.items() if not obs[0].hide_render},'fields':{f['role']:f['sha'] for f in truth['fields']},'camera_position':list(co.location),'camera_rotation_quat':list(co.rotation_euler.to_quaternion()),'physical_width_mm':cam.ortho_scale*1000,'max_spp':S.cycles.samples,'seed':S.cycles.seed};(O/'render-ledger.json').write_text(json.dumps(ledger,indent=2)+'\n')
setup(['near','sphere']);place('near',(-.019,0,0));place('sphere',(.051,.027,.025-.0021));camset((.129,-.20,.111),(-.003,.002,.004),.179,(850,545));shot('01-actual-profile-and-sphere','Actual 72×144mm section, 12 molded tall/short rib pairs, and 50mm sphere with scale-correct distant resolved optical response. Cut shell at end is unpainted bulk material.')
setup(['near']);camset((.09,-.12,.046),(.001,-.065,-.0003),.044,(790,500));shot('02-actual-grazing-end','44mm cut-edge angle in restrained indoor daylight. Broad shoulders/low bead, valley and true side silhouettes are geometry; only fine draw lay is a normal on the near native mesh.')
setup(['near']);change('near',gray,True);camset((.09,-.12,.046),(.001,-.065,-.0003),.044,(790,500));shot('03-true-gray-geometry','Exact matched near cut crop in solid neutral clay, all normalized texture/roughness/PBR maps removed.')
setup(['far']);change('far',gray,True);shot('04-true-gray-flat-negative','Same pose, light, crop and 2.1mm body, but native flat 12-triangle carrier. Entire crown/bead silhouette disappears.')
setup(['near']);camset((.050,-.065,.042),(.005,.004,.0005),.027,(710,470));shot('05-crown-and-valley-close','27mm source close of the true near compound at real scale. Broader crown takes local polish; recessed low stripe is not the same gray as an elevated ridge merely by paint.')
change('near',fixed);shot('06-matched-constant-roughness','Same 27mm source, actual skin normal/pigment/physical mesh, force constant roughness .724. No fake black groove comparison.')
setup(['flat']);camset((.013,-.027,.15),(0,0,0),.164,(700,510));shot('07-flat-two-repeat','Actual optical distant resolved normal on flat panel, two physical repeats across both directions. This intentionally does not make physical silhouettes.')
setup(['near'],.28);camset((-.083,.085,.072),(0,.024,.0006),.083,(700,475));shot('08-low-light-alternate','Opposite direction on the exact true twin-ridge profile in lower light, geometry unchanged.')

# Class falsification: a bright strip next to a dark card in the same view. Do not alter geometry, pigment or roughness between the two.
setup(['near'],.67);camset((.072,-.087,.020),(.003,-.056,.0004),.044,(724,466));bg.inputs[1].default_value=.12
lights[0][0].data.size=.030;lights[0][0].data.size_y=.13;lights[0][0].data.energy=1.17
shot('09-raking-card-actual-dielectric','True native source optics under a bright strip and low fill. Compound remains dielectric. Inspect both terraces and the black cut side.')
change('near',foil);shot('10-raking-card-wrong-metal','Exact same angle, rig, topology, PBR and bulk. Force only main face metallic=1 as a negative; not a production option.')
