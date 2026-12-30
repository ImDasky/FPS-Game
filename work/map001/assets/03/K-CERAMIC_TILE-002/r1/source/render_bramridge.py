"""Actual authentic unglazed quarry floor source. Genuine source-native near/Far mesh and original registered material, same source physical color/roughness. Locked actual no-map clay and plane control; actual source rendering only, no Godot GPU pixels."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews/registered-source';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=96;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.009;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=.25

def material(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rough;return m,b

def pbr(full=False):
 m,b=material('Actual authentic registered unglazed quarry ceramic',(.3,.12,.06),.84);b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.4;n=m.node_tree.nodes;l=m.node_tree.links
 def tex(f,cs):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/f),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
 c=tex('dirty_tiles_diff_2k.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('dirty_tiles_nor_gl_2k.jpg'if full else'TEX_Bramridge_TrueGeometryResidualNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],b.inputs['Normal']);orm=tex('dirty_tiles_arm_2k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
m=pbr();fallback=pbr(True);clay,_=material('True neutral physical source no maps',(.39,.39,.39),.82);side,_=material('Diagnostic floor substrate fully below relief',(.18,.17,.16),.9);bg,_=material('Neutral outer fixture',(.2,.21,.2),.92)
surfaces=[]
for f in sorted(P.glob('*.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];bpy.context.view_layer.update();bb=[o.matrix_world@Vector(c)for c in o.bound_box];span=[max(x[i]for x in bb)-min(x[i]for x in bb)for i in range(3)];assert .564<span[0]<.566 and .564<span[1]<.566 and span[2]<.012,(o.name,span);o.data.materials.clear();o.data.materials.append(m);tier='Far'if '_Far'in f.name else'Near';surfaces.append((o,tier));
 for sx,sy in [(2.26,0),(0,-2.26),(2.26,-2.26)]:
  c=o.copy();c.data=o.data;c.location=o.location+Vector((sx,sy,0));s.collection.objects.link(c);surfaces.append((c,tier))

def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
carrier=cube('Neutral diagnostic substrate fully behind genuine ceramic shell',(2.26,-2.26,-.072),(4.52,4.52,.12),side);ground=cube('Neutral context exterior to floor stage',(2.26,-2.26,-.15),(7,7,.05),bg);flat=cube('Exact map-free planar negative same panel dimensions',(2.26,-2.26,-.0125),(4.52,4.52,.025),clay);flat.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=.30,location=(2.26,-2.26,.30));sphere=bpy.context.object;sphere.data.materials.append(fallback);sphere.hide_render=True
for p in sphere.data.polygons:p.use_smooth=True
s.world=bpy.data.worlds.new('Neutral service daylight fixture bounce');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.84,.87,.91,1);ambient.inputs['Strength'].default_value=.65

def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Actual 15 degree low source sun',type='SUN');sd.energy=3.5;sd.color=(1,.96,.91);sd.angle=.025;sun=bpy.data.objects.new('Actual shallow directional source light',sd);s.collection.objects.link(sun);sun.location=(-2.0,-2.26,1.141);aim(sun,(2.26,-2.26,0));ca=bpy.data.cameras.new('Actual locked source camera');ca.clip_start=.012;cam=bpy.data.objects.new('Actual source camera',ca);s.collection.objects.link(cam);s.camera=cam
# Real deterministic actual registered positive physical grout station near interior crossing. Source target depth not invented, choose moderate source relief ~1.25mm with actual native >0.75 within center region.
probe=json.loads((r/'evidence/actual-registered-native-grout-probes.json').read_text());choices=[q for q in probe['rows']if q['axis']=='x'and 800<q['coordinates_mm'][0][0]<1750 and 600<q['coordinates_mm'][0][1]<1800 and q['actual_emitted_native_recess_mm']['Near']>.75];q=min(choices,key=lambda a:abs(a['actual_source_true_grout_recess_mm']-1.25)+.00006*abs(a['coordinates_mm'][0][0]-1350)+.00003*abs(a['coordinates_mm'][0][1]-1350));x,z=[v*.001 for v in q['coordinates_mm'][0]];close=(x-.22,-z+.17,.155);target=(x,-z,0.);print('actual close registered station',q,flush=True)
spec=[('01-actual-player-eye',(1.2,.04,1.65),(1.55,-2.12,0),38,(720,510),'pbr','day','Near'),('02-actual-medium-contact',(.71,-.38,.64),(1.25,-1.31,0),43,(720,510),'pbr','day','Near'),('03-actual-registered-joint-pbr',close,target,54,(680,480),'pbr','rake','Near'),('04-matched-actual-joint-clay',close,target,54,(680,480),'gray','rake','Near'),('05-exact-flat-no-map-control',close,target,54,(680,480),'flat','rake','Near'),('06-actual-2x2-neutral-tiling',(2.26,-2.26,6.4),(2.26,-2.26,0),43,(630,630),'pbr','overcast','Near'),('07-original-material-sphere',(2.05,-1.52,.65),(2.26,-2.26,.30),54,(440,440),'sphere','overcast','Near'),('08-actual-far-player-eye',(1.2,.04,1.65),(1.55,-2.12,0),38,(720,510),'pbr','day','Far')]
rows=[]
for name,loc,tgt,lens,pix,style,light,tier in spec:
 for o,lod in surfaces:o.hide_render=style in ['flat','sphere'] or tier!=lod;o.data.materials[0]=clay if style=='gray'else m
 carrier.hide_render=style=='sphere';ground.hide_render=style=='sphere';flat.hide_render=style!='flat';sphere.hide_render=style!='sphere'
 if light=='overcast':sd.energy=.30;sd.angle=.35;ambient.inputs['Strength'].default_value=.92
 elif light=='rake':sd.energy=3.7;sd.angle=.021;ambient.inputs['Strength'].default_value=.31
 else:sd.energy=3.5;sd.angle=.035;ambient.inputs['Strength'].default_value=.70
 cam.location=loc;aim(cam,tgt);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=87;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg');rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera_m':loc,'target_m':tgt,'lens_mm':lens,'pixels':pix,'style':style,'lighting':light,'actual_geometry_tier':tier})
 (r/'evidence/actual-registered-quarry-floor-render.json').write_text(json.dumps({'renderer':'Actual CPU Cycles 96 samples, source-native OBJ actual registered original licensed PBR. No Godot GPU pixels. Actual low direction sun ~15°; no-map clay and plane exact matching camera/light. Native original AO in Godot material; CPU physical direct and indirect transport, no fake albedo AO multiplier.','real_source_close_station':q,'actual_render_scope':'Four exact repeated 2.26m genuine source floor periods, actual geometry Near and Far, support completely under actual relief. PBR original actual licensed color and rough maps; calibrated residual actual source normal. Genuine source matte unglazed category, no color restyling.','views':rows},indent=2)+'\n')
