"""Source-only Blender/Cycles color/metal/roughness and true geometry inspection; actual native resource values and triangles, no claim of identical Godot light or GPU."""
from pathlib import Path
import sys,json,hashlib,math,bpy,numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r,n,out,helper=map(lambda v:Path(v).resolve(),args[:4]);sel=set(args[4].split(',')) if len(args)>4 else None
out.mkdir(exist_ok=True,parents=True);sys.path.insert(0,str(helper.parent));from verified_corner_normals import assign
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();native=json.loads((n/'native.json').read_text());assert native['pass']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=64;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012;s.cycles.use_denoising=False;s.cycles.seed=507050;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.view_settings.view_transform='AgX';s.view_settings.look='None';s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.resolution_percentage=100
w=bpy.data.worlds.new('soft neutral room');s.world=w;w.use_nodes=True;env=w.node_tree.nodes.get('Background');env.inputs[0].default_value=(.86,.91,1.,1);env.inputs[1].default_value=.2
def plain(name,color,rough,spec=.4):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;return m,b
def working(role,ctrl='actual'):
 z=native['roles'][role];m,b=plain(role+'/'+ctrl,(.45,.45,.45),.65,.42);tree=m.node_tree;links=tree.links;new=tree.nodes.new
 def seti(node,k,v):
  if isinstance(v,bpy.types.NodeSocket):links.new(v,node.inputs[k])
  else:node.inputs[k].default_value=v
 def val(op,a,b_=None):
  t=new('ShaderNodeMath');t.operation=op;seti(t,0,a)
  if b_ is not None:seti(t,1,b_)
  return t.outputs[0]
 def vec(op,a,b_):
  t=new('ShaderNodeVectorMath');t.operation=op;seti(t,0,a);seti(t,1,b_);return t.outputs[0]
 def separate(v):
  t=new('ShaderNodeSeparateColor');seti(t,0,v);return t.outputs
 def mixcol(a,b_,fac):
  t=new('ShaderNodeMixRGB');t.blend_type='MIX';seti(t,0,fac);seti(t,1,a);seti(t,2,b_);return t.outputs[0]
 def lerp(a,b_,t):return val('ADD',a,val('MULTIPLY',t,val('SUBTRACT',b_,a)))
 def mul(a,b_):return val('MULTIPLY',a,b_)
 def inv(a):return val('SUBTRACT',1.,a)
 def tex(sour,uv,srgb,rep):
  f=r/'production'/sour;assert any(item['name']==sour and item['source_sha']==h(f) for item in native['native_textures']);nd=new('ShaderNodeTexImage');nd.image=bpy.data.images.load(str(f),check_existing=True);nd.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color';nd.extension='REPEAT' if rep else 'EXTEND';nd.interpolation='Linear';seti(nd,'Vector',uv);return nd.outputs['Color']
 uvN=new('ShaderNodeUVMap');uvN.uv_map='actual native UV';uv=uvN.outputs[0];sx,sy=z['tiles_per_uv'];tuv=vec('ADD',vec('MULTIPLY',uv,(sx,sy,1)),(0,1-sy,0))
 base=tex(z['textures'][0],tuv,True,True);fields=separate(tex(z['textures'][1],tuv,False,True));rawnormal=tex(z['textures'][2],tuv,False,True)
 if z['use_local_crest']:loc=separate(tex(z['local_crest'],uv,False,False));ct,protect,pore=loc['Red'],loc['Green'],loc['Blue']
 else:ct,protect,pore=0.,0.,0.
 gain=z['exposure_gain'];pressure=mul(mul(mul(mul(ct,gain),val('ADD',.84,mul(.22,inv(fields['Green'])))),inv(mul(.50,protect))),inv(mul(.36,pore)))
 if ctrl=='unrubbed':pressure=0.
 oxide=vec('MULTIPLY',base,inv(mul(.075,protect)));bcolor=mixcol(oxide,(*z['exposed_iron_linear'],1),pressure);seti(b,'Base Color',bcolor)
 rough=lerp(fields['Green'],val('ADD',.37,mul(.125,fields['Green'])),pressure);metal=lerp(fields['Blue'],.96,pressure);seti(b,'Metallic',1. if ctrl=='fullmetal' else metal);seti(b,'Roughness',rough)
 nm=new('ShaderNodeNormalMap');nm.space='TANGENT';nm.uv_map='actual native UV';seti(nm,'Color',rawnormal);seti(nm,'Strength',lerp(1.,.39,pressure));seti(b,'Normal',nm.outputs[0]);return m
clay=plain('pure neutral no normal roughness or texture',(.37,.38,.39),.74)[0];floor_m=plain('neutral backing',(.155,.16,.17),.86)[0]
mats={role:working(role) for role in native['roles']};unrub={role:working(role,'unrubbed') for role in native['roles']};metal={role:working(role,'fullmetal') for role in native['roles']};obs={};corn=[];conv=lambda v:np.column_stack((v[:,0],-v[:,2],v[:,1]))
for tier in ['near','far','filled_control']:
 if sel is not None and ((tier=='far' and '10-reduced-low-alternate' not in sel) or (tier=='filled_control' and '06-filled-pore-clay-control' not in sel)):
  obs[tier]=[];continue
 src=n/(tier+'.json');item=next(z for z in native['meshes'] if z['tier']==tier);assert h(src)==item['actual_native_SHA'];obs[tier]=[]
 for surf in json.loads(src.read_text()):
  role=surf['role'];verts=conv(np.array(surf['p']));norms=conv(np.array(surf['n']));uv=np.array(surf['uv']);uv[:,1]=1-uv[:,1];ind=np.array(surf['indices'])[:,[0,2,1]];failures=[]
  vi0,ni0,ui0,ii0=verts.copy(),norms.copy(),uv.copy(),ind.copy();successful=False
  for rep in ['actual-indexed','isolated-identical-source-corners']:
   if rep=='isolated-identical-source-corners':
    # Render-only re-index: unchanged triangle coordinates/order, exact vertex UV/normals and smooth
    # interpolation. Changes Blender's local corner encoding basis, never the game meshes/materials.
    flat_indices=ii0.ravel();verts=vi0[flat_indices];norms=ni0[flat_indices];uv=ui0[flat_indices];ind=np.arange(len(flat_indices)).reshape(-1,3);assert np.array_equal(vi0[ii0],verts[ind])
   for local_scale in [1.,1000.,100.,10.,10000.]:
    mesh=bpy.data.meshes.new(tier+role);mesh.from_pydata(verts*local_scale,[],ind);mesh.update()
    try:
     record=assign(mesh,norms,tier+'/'+role,.10)
    except ValueError as e:
     # Blender's native local split-normal encoding can snap a nearly-flat normal to automatic.
     # Bias only the ENCODED vector locally, continue comparing each decoded corner to original.
     indices=np.asarray([l.vertex_index for l in mesh.loops]);want=norms[indices].copy();want/=np.linalg.norm(want,axis=1)[:,None];codes=want.copy();track=[];ok=False
     for gain in (1.,.75,.6,1.12,.4,.8,.5,.5,.75,.4,.33,.7):
      got=np.asarray([l.vector[:] for l in mesh.corner_normals]);got/=np.maximum(1e-15,np.linalg.norm(got,axis=1))[:,None];ang=np.degrees(np.arccos(np.clip((want*got).sum(1),-1,1)));bad=ang>.10;track.append((int(bad.sum()),float(ang.max())))
      if not np.any(bad):
       ok=True;record={'source':tier+'/'+role,'corners':len(indices),'p95_deg':float(np.percentile(ang,95)),'max_deg':float(ang.max()),'limit_deg':.10,'corners_exceeding_limit':0,'encoding_adjustments_decoded_against_original':track};break
      codes[bad]+=gain*(want[bad]-got[bad]);codes[bad]/=np.linalg.norm(codes[bad],axis=1)[:,None];mesh.normals_split_custom_set(codes.tolist())
     if not ok:
      failures.append({'original_message':str(e),'encoded_tests':track});bpy.data.meshes.remove(mesh);continue
    pp=np.array([v.co[:] for v in mesh.vertices])/local_scale;err=float(np.max(np.linalg.norm(pp-verts,axis=1))*1000);assert err<.000025
    record['maximum_world_position_error_mm']=err;record['scale_units_per_m']=local_scale;record['render_fan_representation']=rep;corn.append(record);successful=True;break
   if successful:break
  if not successful:raise ValueError(('rejected original corner transport',tier,role,failures))
  uvlay=mesh.uv_layers.new(name='actual native UV');uvlay.data.foreach_set('uv',uv[np.array([j.vertex_index for j in mesh.loops])].ravel());ob=bpy.data.objects.new(tier+role,mesh);ob.scale=(1/local_scale,)*3;s.collection.objects.link(ob);mesh.materials.append(mats[role]);obs[tier].append((ob,role))
(out/'checked-source-corners.json').write_text(json.dumps(corn,indent=2)+'\n')
bpy.ops.mesh.primitive_plane_add(size=3,location=(.077,.02,-.00004));floor=bpy.context.object;floor.data.materials.append(floor_m)
bpy.ops.mesh.primitive_uv_sphere_add(segments=80,ring_count=40,radius=.045,location=(.077,-.008,.051));sphere=bpy.context.object;sphere.data.uv_layers.active.name='actual native UV'
for uvp in sphere.data.uv_layers.active.data:uvp.uv=(uvp.uv.x*.045*math.tau/.128,uvp.uv.y*.045*math.pi/.128)
for q in sphere.data.polygons:q.use_smooth=True
sphere.data.materials.append(mats['SharedIron'])
me=bpy.data.meshes.new('true stock fourfold tile');me.from_pydata([(0,0,0),(.256,0,0),(.256,0,.256),(0,0,.256)],[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new(name='actual native UV')
for loop in me.loops:uv.data[loop.index].uv=((0,0),(2,0),(2,2),(0,2))[loop.vertex_index]
til=bpy.data.objects.new('actual 4-copy registered optical field',me);s.collection.objects.link(til);me.materials.append(mats['SharedIron'])
cam=bpy.data.cameras.new('Merrow camera');co=bpy.data.objects.new('Merrow camera',cam);s.collection.objects.link(co);s.camera=co;cam.type='ORTHO';cam.clip_start=.00004;cam.clip_end=5.
def aim(ob,at):ob.rotation_euler=(Vector(at)-ob.location).to_track_quat('-Z','Y').to_euler()
def camera(pos,at,width):co.location=pos;aim(co,at);cam.ortho_scale=width;s.render.resolution_x=630;s.render.resolution_y=455
def light(name,xyz,color):
 ed=bpy.data.lights.new(name,'AREA');o=bpy.data.objects.new(name,ed);s.collection.objects.link(o);ed.shape='RECTANGLE';ed.color=color;o.location=xyz;return o
key=light('window and white plaster',(-.10,-.15,.22),(1.,.965,.925));fill=light('reflected sky',(.23,-.15,.21),(.82,.90,1.))
def rig(kind,at):
 if kind=='neutral':key.location=(-.135,-.14,.233);key.data.energy=5.7;key.data.size=.17;key.data.size_y=.23;fill.data.energy=1.45;env.inputs[1].default_value=.21
 elif kind=='rake':key.location=(-.098,-.033,.108);key.data.energy=3.8;key.data.size=.065;key.data.size_y=.135;fill.data.energy=.27;env.inputs[1].default_value=.12
 elif kind=='reverse':key.location=(.219,-.083,.152);key.data.energy=5.2;key.data.size=.105;key.data.size_y=.20;fill.data.energy=.40;env.inputs[1].default_value=.14
 else:key.location=(.202,-.099,.151);key.data.energy=1.8;key.data.size=.12;key.data.size_y=.21;fill.data.energy=.26;env.inputs[1].default_value=.115
 fill.data.size=.33;fill.data.size_y=.30;aim(key,at);aim(fill,at)
def mode(tag,typ='actual',ground=False):
 for key0,arr0 in obs.items():
  for ob,role in arr0:ob.hide_render=key0!=tag;ob.data.materials[0]=clay if typ=='clay' else unrub[role] if typ=='unrubbed' else metal[role] if typ=='fullmetal' else mats[role]
 sphere.hide_render=tag!='sphere';til.hide_render=tag!='tiling';floor.hide_render=not ground
ledger=json.loads((out/'actual-shots.json').read_text()) if (out/'actual-shots.json').is_file() else {}
def shot(k,note):
 if sel is not None and k not in sel:return
 p=out/(k+'.png');s.render.filepath=str(p);bpy.ops.render.render(write_still=True);ledger[k]={'sha256':h(p),'bytes':p.stat().st_size,'scope':'Genuine Blender Cycles CPU source photo from exact native exported mesh and PBR maps/parameters. Native AO indirection and actual Godot framebuffer not reproduced. No target GPU or map claim.','what':note,'seed':s.cycles.seed,'samples_cap':s.cycles.samples,'camera':list(co.location),'quat':list(co.rotation_euler.to_quaternion()),'width_m':float(cam.ortho_scale),'native_shader_sha256':native['shader_sha256']};(out/'actual-shots.json').write_text(json.dumps(ledger,indent=2)+'\n')
mode('near',ground=True);aimP=(.077,0,.054);rig('neutral',aimP);camera((.192,-.298,.178),aimP,.211);shot('01-full-cast-neutral','154×106 mm original cast edging sample; complete rolled profile and blue-black oxide under broad light.')
mode('near');aimP=(.049,-.004,.097);rig('reverse',aimP);camera((.152,-.143,.138),aimP,.065);shot('02-raised-land-and-oxide','65mm inspection of the raised hand-contact crown, less disturbed protected toe and oxide in the neighboring exposed plane.')
mode('near','unrubbed');shot('03-matched-unrubbed-crown','Same view and actual casting, disable only measured-on-article contact mask. The same geometry remains.')
mode('near');aimP=(.033,-.003,.028);rig('rake',aimP);camera((.069,-.061,.046),aimP,.038);shot('04-pore-and-mold-rake','38mm selected material close on one of the authored open pinhole groups in the true casting, not the broad polished edge.')
mode('near','clay');shot('05-true-clay-pore','Same exact source view, constant gray without normal/color/metallicity. Physical holes retain their little shadowed returns.')
mode('filled_control','clay');shot('06-filled-pore-clay-control','Same camera, true wall geometry and cast profile; only the nineteen registered pits are filled.')
mode('sphere');aimP=(.077,-.008,.051);rig('neutral',aimP);camera((.128,-.27,.11),aimP,.13);shot('07-shared-sphere','Standalone dark shared cast skin with no hand-contact mask; optical sphere at true 128mm tile scale.')
mode('tiling');aimP=(.128,0,.128);rig('neutral',aimP);camera((.141,-.48,.16),aimP,.305);shot('08-four-shared-tiles','2 by 2 actual neutral shared cast skin on a 256mm flat receiver; no local witness pits or contact marks repeated.')
mode('near','fullmetal');aimP=(.049,-.004,.097);rig('reverse',aimP);camera((.152,-.143,.138),aimP,.065);shot('09-matched-wrong-conductor','Same crown test and true relief, wrong universal metal=1 including the supposedly oxidized toe.')
mode('far');aimP=(.077,0,.054);rig('low',aimP);camera((-.026,-.24,.119),aimP,.210);shot('10-reduced-low-alternate','Actual reduced triangle surface in lower alternate light, not game LOD transition evidence.')
