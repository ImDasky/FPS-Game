"""Genuine Blender CPU source frames. Loads the exact Godot checked material/mesh readbacks; no concept frames."""
import sys,json,hashlib,math
from pathlib import Path
import bpy,numpy as np
from math import radians
from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:];r,n,out,helper=map(lambda k:Path(k).resolve(),a[:4]);sel=set(a[4].split(',')) if len(a)>4 else None;out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(helper.parent));from verified_corner_normals import assign
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();native=json.loads((n/'native.json').read_text());assert native['pass']
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=72;s.cycles.use_denoising=False;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.012;s.cycles.seed=417013;s.cycles.max_bounces=5;s.cycles.diffuse_bounces=3;s.view_settings.view_transform='AgX';s.view_settings.look='None';s.render.image_settings.color_mode='RGB';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
w=bpy.data.worlds.new('cool soft sky');s.world=w;w.use_nodes=True;env=w.node_tree.nodes.get('Background');env.inputs[0].default_value=(.85,.91,1.,1);env.inputs[1].default_value=.18
def plain(name,color,rough,spec):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Metallic'].default_value=0.;return m,b
clay=plain('Leda clay, no pigment normal roughness or AO textures',(.37,.38,.39),.74,.3)[0];floor_m=plain('neutral room',(.15,.16,.18),.82,.3)[0];imgs={v['name']:v for v in native['images']}
def working(z,const=False):
 role=z['role'];m,b=plain(role+(' fixed.72' if const else ''),(.5,.5,.4),.72,z['spec']);nt=m.node_tree;ln=nt.links.new
 for k,fn in enumerate(z['textures']):
  p=r/'production'/fn;assert h(p)==imgs[fn]['sha256'];t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(p),check_existing=True);t.image.colorspace_settings.name='sRGB' if k==0 else 'Non-Color';t.interpolation='Linear';t.extension='REPEAT'
  if k==0:
   mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(*z['albedo_tint'],1);ln(t.outputs['Color'],mul.inputs[1]);ln(mul.outputs[0],b.inputs['Base Color'])
  elif k==1 and not const:
   e=nt.nodes.new('ShaderNodeSeparateColor');ln(t.outputs['Color'],e.inputs[0]);mul=nt.nodes.new('ShaderNodeMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=z['roughness_gain'];ln(e.outputs['Green'],mul.inputs[0]);ln(mul.outputs[0],b.inputs['Roughness'])
  elif k==2:
   nm=nt.nodes.new('ShaderNodeNormalMap');nm.uv_map='actual native UV';nm.space='TANGENT';nm.inputs['Strength'].default_value=z['normal_strength'];ln(t.outputs['Color'],nm.inputs['Color']);ln(nm.outputs[0],b.inputs['Normal'])
 return m
mats={q['role']:working(q) for q in native['native_role_parameters']};fixed={q['role']:working(q,True) for q in native['native_role_parameters']};obs={};corn=[];conv=lambda v:np.column_stack((v[:,0],-v[:,2],v[:,1]))
for tier in ['near','far','bonded_control']:
 p=n/(tier+'.json');item=next(z for z in native['meshes'] if z['tier']==tier);assert h(p)==item['native_array_sha256'];obs[tier]=[]
 for surf in json.loads(p.read_text()):
  role=surf['role'];verts=conv(np.array(surf['p']));norms=conv(np.array(surf['n']));uv=np.array(surf['uv']);uv[:,1]=1-uv[:,1];ind=np.array(surf['indices'])[:,[0,2,1]]
  # The microscopic cut surfaces should not rely on unmeasured Blender custom-normal encoding.
  # Try object-local metres, centimetres, millimetres; every option has the same triangles and
  # world-space size and the SAME predeclared 0.10-degree comparison against all native corners.
  failures=[]
  for local_scale in [1.,10.,100.,1000.,10000.]:
   mesh=bpy.data.meshes.new(tier+role);mesh.from_pydata(verts*local_scale,[],ind);mesh.update()
   try:
    record=assign(mesh,norms,tier+'/'+role,.10)
   except ValueError as exc:
    # Blender occasionally collapses a tiny angular custom vector to its automatic corner.
    # Compensate the proposed encoding only; read back and compare against the ORIGINAL target
    # after every trial. No tolerance relaxation and no change to native vertices/normals.
    ids=np.array([v.vertex_index for v in mesh.loops]);want=norms[ids].copy();want/=np.linalg.norm(want,axis=1)[:,None];codes=want.copy();passed=False;track=[]
    for iteration in range(8):
     actual=np.array([q.vector[:] for q in mesh.corner_normals]);actual/=np.maximum(1.e-15,np.linalg.norm(actual,axis=1))[:,None];degree=np.degrees(np.arccos(np.clip(np.sum(actual*want,axis=1),-1,1)));bad=degree>.10;track.append([int(np.count_nonzero(bad)),float(degree.max())])
     if not np.any(bad):
      record={'source':tier+'/'+role,'corners':len(ids),'p95_deg':float(np.percentile(degree,95)),'max_deg':float(degree.max()),'corners_exceeding_limit':0,'limit_deg':.10,'input_encoding_tries_with_original_output_tests':track};passed=True;break
     weights=[1.,.75,.50,1.25,.33,.6,1.];gain=weights[min(iteration,len(weights)-1)];codes[bad]+=gain*(want[bad]-actual[bad]);codes[bad]/=np.linalg.norm(codes[bad],axis=1)[:,None];mesh.normals_split_custom_set(codes.tolist())
    if not passed:
     failures.append({'local_units_per_m':local_scale,'result':str(exc),'attempts':track});bpy.data.meshes.remove(mesh);continue
   actual_vertices=np.array([w.co[:] for w in mesh.vertices],dtype=float)/local_scale
   err=float(np.max(np.linalg.norm(actual_vertices-verts,axis=1))*1000);assert err<.00002,(role,err)
   record.update({'object_local_units_per_meter':local_scale,'world_vertex_max_difference_mm':err,'rejected_local_basis':failures});corn.append(record);break
  else: raise ValueError(('No faithful world-equivalent Blender corner basis',tier,role,failures))
  layer=mesh.uv_layers.new(name='actual native UV');layer.data.foreach_set('uv',uv[np.array([x.vertex_index for x in mesh.loops])].ravel());obj=bpy.data.objects.new(tier+role,mesh);obj.scale=(1/local_scale,)*3;s.collection.objects.link(obj);mesh.materials.append(mats[role]);obs[tier].append((obj,role))
(out/'checked-source-corners.json').write_text(json.dumps(corn,indent=2)+'\n')
bpy.ops.mesh.primitive_plane_add(size=3,location=(.096,.010,-.0002));floor=bpy.context.object;floor.data.materials.append(floor_m)
spheres=[]
for xx,role in [(.051,'PaintFace'),(.131,'LimeBody')]:
 bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.034,location=(xx,-.034,.063));ob=bpy.context.object;ob.data.uv_layers.active.name='actual native UV'
 for uv0 in ob.data.uv_layers.active.data:uv0.uv=(uv0.uv.x*.034*math.tau/.192,uv0.uv.y*.034*math.pi/.144)
 for pl in ob.data.polygons:pl.use_smooth=True
 ob.data.materials.append(mats[role]);spheres.append(ob)
# Two flat tiled application swatches using real, same source optical resources. No repeated damaged hole.
plains=[]
for xx,role in [(0.,'PaintFace'),(.204,'LimeBody')]:
 me=bpy.data.meshes.new('two repeat optical '+role);me.from_pydata([(xx,0,0),(xx+.192,0,0),(xx+.192,0,.144),(xx,0,.144)],[],[(0,1,2,3)]);me.update();uv=me.uv_layers.new(name='actual native UV');vec=[(0,0),(2,0),(2,2),(0,2)]
 for l in me.loops:uv.data[l.index].uv=vec[l.vertex_index]
 ob=bpy.data.objects.new(role+' 2x2 optical test',me);s.collection.objects.link(ob);me.materials.append(mats[role]);plains.append(ob)
cam=bpy.data.cameras.new('Leda camera');co=bpy.data.objects.new('Leda camera',cam);s.collection.objects.link(co);s.camera=co;cam.type='ORTHO';cam.clip_start=.00004;cam.clip_end=3
def aim(o,at):o.rotation_euler=(Vector(at)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(pos,at,width):co.location=pos;aim(co,at);cam.ortho_scale=width;s.render.resolution_x=672;s.render.resolution_y=486
def light(name,xyz,color):
 e=bpy.data.lights.new(name,'AREA');ob=bpy.data.objects.new(name,e);s.collection.objects.link(ob);e.shape='RECTANGLE';e.color=color;ob.location=xyz;return ob
key=light('neutral pale window',(-.11,-.12,.22),(1.,.96,.91));fill=light('side sky',(.25,-.2,.21),(.82,.9,1))
def rig(k,at=(.096,0,.077)):
 if k=='neutral':key.location=(-.145,-.19,.235);key.data.energy=6.8;key.data.size=.2;key.data.size_y=.26;fill.data.energy=1.15;env.inputs[1].default_value=.18
 elif k=='rake':key.location=(-.055,-.035,.119);key.data.energy=3.6;key.data.size=.080;key.data.size_y=.11;fill.data.energy=.23;env.inputs[1].default_value=.11
 elif k=='reverse':key.location=(.238,-.047,.061);key.data.energy=4.1;key.data.size=.10;key.data.size_y=.14;fill.data.energy=.40;env.inputs[1].default_value=.13
 else:key.location=(.216,-.052,.110);key.data.energy=1.35;key.data.size=.16;key.data.size_y=.13;fill.data.energy=.16;env.inputs[1].default_value=.085
 fill.data.size=.27;fill.data.size_y=.31;aim(key,at);aim(fill,at)
def mode(tag,gray=False,fix=False,sup=False):
 for key0,arr in obs.items():
  for ob,role in arr:ob.hide_render=key0!=tag;ob.data.materials[0]=clay if gray else fixed[role] if fix else mats[role]
 for ob in spheres:ob.hide_render=(tag!='spheres')
 for ob in plains:ob.hide_render=(tag!='tiles')
 floor.hide_render=not sup
ledger=json.loads((out/'actual-shots.json').read_text()) if (out/'actual-shots.json').exists() else {}
def shot(k,note):
 if sel is not None and k not in sel:return
 p=out/(k+'.png');s.render.filepath=str(p);bpy.ops.render.render(write_still=True);ledger[k]={'bytes':p.stat().st_size,'sha256':h(p),'scope':'Blender 4.3.2 Cycles CPU genuine source visualization, no Godot/game framebuffer.','what':note,'camera':list(co.location),'rotation':list(co.rotation_euler.to_quaternion()),'width_m':cam.ortho_scale,'key':list(key.location),'samples_cap':s.cycles.samples,'seed':s.cycles.seed,'native_report_sha256':h(n/'native.json')};(out/'actual-shots.json').write_text(json.dumps(ledger,indent=2)+'\n')
mode('near',sup=True);rig('neutral');camera((.242,-.305,.182),(.096,0,.073),.28);shot('01-aged-finish-neutral','Complete 192×144 mm physical sample, aged celadon room finish, worn region and exposed lime; real separate paint and primer layers.')
mode('near');rig('rake');camera((.142,-.022,.096),(.077,-.001,.065),.070);shot('02-physical-lift-under-rake','70 mm inspection looking from inside the damaged region beneath the lifted film; the same film is bonded elsewhere.')
mode('near',gray=True);shot('03-actual-geometry-clay','Same exact camera/key, plain clay for every region, no original normal, roughness, pigment or AO maps.')
mode('bonded_control',gray=True);shot('04-lift-closed-negative','Same lens/light and torn silhouette plus film thickness, only intentional rejection closes all detached air pockets.')
mode('near');rig('reverse');camera((-.014,-.180,.119),(.092,-.001,.074),.104);shot('05-reverse-finish-close','Opposed illumination, separate matte lime, chalk primer line, and dry film roles.')
mode('near',fix=True);shot('06-invariant-roughness','Same opposed camera and source geometry, force constant .72 roughness across roles to test optical response.')
mode('tiles');rig('neutral',(.195,0,.071));camera((.205,-.42,.110),(.195,0,.071),.48);shot('07-tile-two-materials','Two-by-two repeat test of actual intact film and unpainted lime materials on flat receivers; do not repeat the local damage patch itself.')
mode('spheres');rig('neutral');camera((.12,-.31,.115),(.092,-.03,.063),.20);shot('08-film-and-lime-spheres','Original film and unpainted mineral optical sets on 68mm diameter spheres. Not a claim the paint delamination shape belongs on a sphere.')
mode('far');rig('low');camera((-.03,-.30,.146),(.096,0,.072),.275);shot('09-reduced-tier-low-opposite','Alternate lower indoor illumination of actual reduced physical geometry with all three layers.')
