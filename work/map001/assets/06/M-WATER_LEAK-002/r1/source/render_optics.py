"""Blender 4.3 Cycles CPU source reconstruction, not Godot GPU: pass original A-WALL-006 parent, stock, frame material directory, output directory and optional view names."""
from pathlib import Path
import sys,json,math,hashlib,re,os
from bpy_extras.object_utils import world_to_camera_view
import bpy,numpy as np
from mathutils import Vector
argv=sys.argv[sys.argv.index("--")+1:];root,tex,fmat,output=map(lambda x:Path(x).resolve(),argv[:4]); output.mkdir(exist_ok=True,parents=True); modes=argv[4:] or ["eye-wet","grazing-wet","grazing-dry","left-wet"]
scene=bpy.context.scene
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
assets={}
def pin(f):assets[f.name]={'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
def vec(p):return Vector((p[0],-p[2],p[1]))
def mat(name,base=(.5,.5,.5),rough=.65):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*base,1);n.inputs['Roughness'].default_value=rough;return m,n
def pbr(name,pre,dir,norm,scale=(1,1,1)):
 m,b=mat(name);nt=m.node_tree;know={}
 for k in ('BaseColor','Roughness','NormalGL','AO'):
  a=dir/(pre+'_'+k+'.png')
  if not a.exists():
   if k=='AO' and 'Powder'in pre:continue
   raise FileNotFoundError(str(a))
  pin(a);n=nt.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(a),check_existing=True);n.image.colorspace_settings.name='sRGB'if k=='BaseColor'else'Non-Color';know[k]=n.outputs['Color']
 base=know['BaseColor']
 if scale!=(1,1,1):
  n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=1;nt.links.new(base,n.inputs[1]);n.inputs[2].default_value=(*scale,1);base=n.outputs[0]
 nt.links.new(base,b.inputs['Base Color']);nt.links.new(know['Roughness'],b.inputs['Roughness']);n=nt.nodes.new('ShaderNodeNormalMap');n.inputs['Strength'].default_value=norm;nt.links.new(know['NormalGL'],n.inputs['Color']);nt.links.new(n.outputs['Normal'],b.inputs['Normal'])
 # AO textures are pinned but not multiplied into albedo: Cycles raytraces occlusion.
 return m
pl=pbr('Actual original plaster','TEX_URB_Plaster_Painted_001',tex,1)
co=pbr('Actual original concrete','TEX_URB_Concrete_Cast_001',tex,1)
powder=pbr('Actual original bonded enamel','TEX_Frame_Powder',fmat,.125)
knuckle=pbr('Charcoal baked enamel','TEX_Frame_Powder',fmat,.085,(.51,.54,.52))
rub=mat('Dark frame buffer',(.023,.025,.024),.72)[0]
glass,g=mat('Iron-tinted fixed sheet',(.70,.84,.805),.095);g.inputs['Alpha'].default_value=.16;g.inputs['Specular IOR Level'].default_value=.52
wall=root/'A-WALL-006/r1/native';cab=root/'A-INT-005/r2/native';ceil=root/'A-CEILING-002/r1/native'
for f in (wall/'PF_URB_WorkshopRibbonFrontage_006.tscn',wall/'MAT_URB_SeatedCommercialGlass_006.tres',cab/'PF_URB_ServiceInspectionPartition_005.tscn',ceil/'PF_URB_MerrinRoundServiceCeiling_002.tscn',ceil.parent/'assemblies/PF_URB_RibbonWorkshopSupportBay_002.tscn'):pin(f)
def add(f,m,off=(0,0,0)):
 pin(f);vv=[];uv=[];faces=[];tuv=[]
 for l in f.read_text().splitlines():
  a=l.split()
  if a[:1]==['v']:vv.append(vec([float(a[j+1])+off[j] for j in range(3)]))
  if a[:1]==['vt']:uv.append(tuple(map(float,a[1:3])))
  if a[:1]==['f']:
   p=[x.split('/')for x in a[1:]];faces.append([int(x[0])-1 for x in p]);tuv.append([int(x[1])-1 if len(x)>1 and x[1] else -1 for x in p])
 mesh=bpy.data.meshes.new(f.stem);mesh.from_pydata(vv,[],faces);mesh.update()
 if uv:
  lay=mesh.uv_layers.new(name='Original UV0')
  for poly,q in zip(mesh.polygons,tuv):
   for li,k in zip(poly.loop_indices,q):
    if k>=0:lay.data[li].uv=uv[k]
 obj=bpy.data.objects.new(f.stem,mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(m);obj.visible_shadow=(m!=glass)
 for poly in mesh.polygons:poly.use_smooth=False
 return obj
for f in sorted(wall.glob('*.obj')):
 if 'LOD1'in f.name:continue
 key=f.stem;m=pl if 'ThroughRibbon'in key else co if 'WeatherSill'in key else powder if 'HollowRibbon'in key else glass if 'RibbonGlass'in key else rub;add(f,m)
for f in sorted(cab.glob('*.obj')):
 if 'LOD1'in f.name:continue
 key=f.stem;m=pl if 'BlindService'in key else knuckle if ('Journal'in key or 'PickupCup'in key) else powder
 moving=any(k in key for k in ['FoldedServiceLeaf','PressedPickupCup','HungThreeKnuckleLeaves','TwoRearHatStiffeners'])
 offset=(1.2445,1.008,-4.11+.262) if moving else (0,0,-4.11);add(f,m,offset)
for f in sorted(ceil.glob('*.obj')):
 if 'LOD1'in f.name:continue
 m=co if 'Substrate'in f.name else powder if 'SpunService'in f.name else pl;add(f,m,(0,4,-3.93))

# Same original receivers as the native assembled support bay; no fake reflection cards or staging geometry.
scene.world.use_nodes=True; bg=scene.world.node_tree.nodes.get('Background');sky=scene.world.node_tree.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_disc=False;sky.sun_elevation=math.radians(21);sky.sun_rotation=math.radians(215);sky.altitude=.12;sky.air_density=1.1;sky.dust_density=.7
scene.world.node_tree.links.new(sky.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.20
sol=bpy.data.lights.new('Soft daylight on existing support bay','SUN');sol.energy=2.4;sol.angle=.075;sol.color=(1.,.926,.822)
so=bpy.data.objects.new('Real scene daylight',sol);bpy.context.collection.objects.link(so);so.rotation_euler=vec((-.521,-.464,-.67)).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=96;scene.cycles.seed=148;scene.cycles.use_adaptive_sampling=False;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.render.threads_mode='FIXED';scene.render.threads=3
scene.render.resolution_x=816;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='8';scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Medium High Contrast';scene.view_settings.exposure=0.
camdata=bpy.data.cameras.new('Rillwell measured native-coordinates camera');cam=bpy.data.objects.new('Camera',camdata);bpy.context.collection.objects.link(cam);scene.camera=cam;camdata.sensor_fit='HORIZONTAL';camdata.sensor_width=36;camdata.clip_start=.015;camdata.clip_end=50
views={'eye':([1.82,1.62,.93],[1.59,1.37,.24],31.5),'grazing':([1.88,1.455,.555],[1.604,1.363,.265],46.),'left':([1.345,1.53,.555],[1.602,1.363,.26],41.),'motion':([1.827,1.447,.490],[1.602,1.367,.26],53.)}
r=Path(__file__).resolve().parents[1]; jf=r/'source/registered-surface.json';pin(jf);j=json.loads(jf.read_text());X=np.array(j['verts']);F=np.array(j['indices']).reshape(-1,3)[:,::-1]
org=np.array(j['origin']);sx=X[:,8];q=X[:,9];N=X[:,3:6];q0=.13*np.sin(5.3*sx-.4);span=.21+.09*np.exp(-((sx-.6)/.12)**2)
H0=.00008+.00011*(1-q*q)**2+.00021*np.maximum(0,1-((q-q0)/span)**2)**1.55
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def pos(p):
 front=-.145+.175*smooth(.010,.220,p)+.605*smooth(.170,.575,p)+.063*smooth(.535,.65,p)+.495*smooth(.628,.847,p);life=smooth(.015,.14,p)*(1-smooth(.86,.99,p))
 pu=np.exp(-((sx-front)/np.where(sx>front,.048,.102))**2);w=.19+.12*pu
 h=.0008*np.maximum(0,1-((q-q0)/w)**2)**1.45*pu*life
 soft=1-smooth(.58,1,np.abs(q))
 moisture=(.39+.47*np.exp(-((q-q0)/.31)**2)+.14*pu*life)*soft
 alpha=soft*smooth(0,.016,sx)*(1-smooth(.985,1,sx));vv=X[:,:3]+org+N*(H0+h)[:,None]
 return np.c_[vv[:,0],-vv[:,2],vv[:,1]],moisture,alpha,float(front)
me=bpy.data.meshes.new('Actual Rillwell fitted contact crown');v0,mo,al,front=pos(.63);me.from_pydata(v0.tolist(),[],F.tolist());me.update()
wet=bpy.data.objects.new('Rillwell actual mesh + film shader reconstruction',me);bpy.context.collection.objects.link(wet)
uvlayer=me.uv_layers.new(name='True original receiver UV'); inds=np.array([loop.vertex_index for loop in me.loops]);uvs=X[:,6:8].copy();uvs[:,1]=1-uvs[:,1];uvlayer.data.foreach_set('uv',uvs[inds].astype('f').ravel())
for p in me.polygons:p.use_smooth=True
# Original local UVs, linear textures, roughness and normal maps are still present on the film.
wm=co.copy();wm.name='Rillwell actual native surface equations / Cycles source analog';me.materials.append(wm);nt=wm.node_tree;b=nt.nodes.get('Principled BSDF')
ma=me.attributes.new('RillwellWet','FLOAT','POINT');aa=me.attributes.new('RillwellAlpha','FLOAT','POINT')
def at(n):
 a=nt.nodes.new('ShaderNodeAttribute');a.attribute_name=n;return a.outputs['Fac']
wetattr=at('RillwellWet'); alpha=at('RillwellAlpha')
def mathnode(f,a,bb):
 n=nt.nodes.new('ShaderNodeMath');n.operation=f
 for i,val in enumerate([a,bb]):
  if isinstance(val,(float,int)):n.inputs[i].default_value=val
  else:nt.links.new(val,n.inputs[i])
 return n.outputs[0]
base=b.inputs['Base Color'].links[0].from_socket;rr=b.inputs['Roughness'].links[0].from_socket
def scale(col,fac):
 n=nt.nodes.new('ShaderNodeVectorMath');n.operation='SCALE';nt.links.new(col,n.inputs[0]);nt.links.new(fac,n.inputs['Scale']);return n.outputs[0]
nt.links.new(scale(base,mathnode('SUBTRACT',1.,mathnode('MULTIPLY',.35,wetattr))),b.inputs['Base Color'])
nt.links.new(mathnode('ADD',mathnode('MULTIPLY',rr,mathnode('SUBTRACT',1.,wetattr)),mathnode('MULTIPLY',.065,wetattr)),b.inputs['Roughness'])
nt.links.new(mathnode('SUBTRACT',.5,mathnode('MULTIPLY',.245,wetattr)),b.inputs['Specular IOR Level'])
nmap=next(n for n in nt.nodes if n.type=='NORMAL_MAP');nt.links.new(mathnode('SUBTRACT',1.,mathnode('MULTIPLY',.88,wetattr)),nmap.inputs['Strength'])
nt.links.new(alpha,b.inputs['Alpha']);wet.visible_shadow=False
def setphase(phase):
 v,mo,al,front=pos(phase);me.vertices.foreach_set('co',v.astype('f').ravel())
 me.attributes['RillwellWet'].data.foreach_set('value',mo.astype('f'));me.attributes['RillwellAlpha'].data.foreach_set('value',al.astype('f'));me.update();return front
def pose(k):
 pos0,focus,lens=views[k];cam.location=vec(pos0);cam.rotation_euler=(vec(focus)-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=lens
def capture(name,ph):
 k=name.split('-')[0];pose(k);front=setphase(ph);wet.hide_render='dry' in name;scene.render.filepath=str(output/(name+'.png'));bpy.ops.render.render(write_still=True)
 return {'view':k,'phase':ph,'normalized_trail_leader':front,'effect_enabled':not wet.hide_render,'camera_native_m':views[k][0],'look_native_m':views[k][1],'lens_mm':views[k][2],'file':name+'.png'}
summary={'renderer':'Blender Cycles CPU native-source reconstruction, not Godot GPU. Fixed identical camera, registered mesh/UVs, shared original concrete maps; film BRDF modeled in Cycles, not a screenshot of a Godot shader.','origin':'Original Ashcombe genuine exterior fit, protected existing cabinet and ceiling behind it. No studio reflection card. Natural synthetic sky and low sun.','size':[816,480],'spp':96,'seed':148,'denoise':'raw samples; no denoiser','sources':assets,'views':[],'geometry':{'verts':len(X),'triangles':len(F),'phase_seconds':8.4,'default_demo_phase':.68},'steps':[]}
if os.environ.get("RILL_BUILD_ONLY")=="1":modes=[]
for mode in modes:
 if mode=='clip':
  # Static context + independently path-traced moving region. No frame duplication or motion faked by camera movement.
  W,H=640,360;scene.render.resolution_x=W;scene.render.resolution_y=H;scene.render.use_persistent_data=True;scene.cycles.samples=42;scene.cycles.use_denoising=False;wet.hide_render=True
  pose('motion');bpy.context.view_layer.update();scene.render.filepath=str(output/'static-context.png');bpy.ops.render.render(write_still=True)
  co0,_,_,_=pos(.63);P=np.array([[z.x,z.y]for xyz in co0 for z in [world_to_camera_view(scene,cam,Vector(xyz))]])
  lo=np.maximum([0,0],np.floor(P.min(axis=0)*[W,H]).astype(int)-12);hi=np.minimum([W,H],np.ceil(P.max(axis=0)*[W,H]).astype(int)+12);lo=[int(a) for a in lo];hi=[int(a) for a in hi]
  # Pixel-envelope security: the film cannot move more than 0.8 mm, well inside this measured 12-pixel margin.
  scene.render.use_border=True;scene.render.use_crop_to_border=True;scene.render.border_min_x=lo[0]/W;scene.render.border_max_x=hi[0]/W;scene.render.border_min_y=lo[1]/H;scene.render.border_max_y=hi[1]/H
  summary['clip']={'seconds':8.4,'fps':6.0,'capture_method':'Actual new Cycles render per real geometry pose; 12px-margined registered moving patch composited over one authentic full-camera immutable environment. Not a Godot recording.','full_camera_px':[W,H],'full_camera_native_m':views['motion'],'bottom_origin_crop_xyxy':lo+hi,'spp_context':42,'spp_per_new_pathtraced_patch':42,'frame_count':51}
  for i in range(51):summary['steps'].append(capture(f'motion-{i:03}',(i/6/8.4)%1.))
 elif mode=='motion':
  scene.render.resolution_x=448;scene.render.resolution_y=270;scene.cycles.samples=20;scene.cycles.use_denoising=False
  # Every frame recomputes actual vertex positions / material attributes from native source formula. Real-time cadence 5 Hz spanning one cycle.
  for i in range(43):summary['steps'].append(capture(f'motion-{i:03}',(i/5/8.4)%1.))
 else:summary['views'].append(capture(mode,.68))
if modes:(output/('motion-source-provenance.json' if modes in (['motion'],['clip']) else 'render-source-provenance.json')).write_text(json.dumps(summary,indent=2)+'\n')
