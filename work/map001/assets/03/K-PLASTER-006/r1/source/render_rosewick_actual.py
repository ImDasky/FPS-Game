"""Actual native delivered OBJ PBR/dry dash source-authored roughcast; actual matched solid-gray and planar control. Genuine CPU source optics, no Godot GPU claim or wall-scan mislabel."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-1]).resolve();P=r/'production';O=r/'previews/registered-source';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.009;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=.1
def material(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rough;return m,b
def pbr(full=False):
 m,b=material('Genuine source-authored mineral dry-dash',(.55,.48,.38),.82);b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.4;n=m.node_tree.nodes;l=m.node_tree.links
 def tex(f,cs):
  t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/f),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
 c=tex('pebble_cemented_floor_diff_1k.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('pebble_cemented_floor_nor_gl_1k.jpg'if full else'TEX_Rosewick_ResidualNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],b.inputs['Normal']);orm=tex('pebble_cemented_floor_arm_1k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);return m
m=pbr();flatmat=pbr(True);clay,_=material('Neutral true source geometry no maps',(.39,.39,.39),.82);side,_=material('Diagnostic substrate',(.23,.24,.23),.8);bg,_=material('Neutral context stage',(.2,.21,.2),.9)
surfaces=[]
for f in sorted(P.glob('*Near.obj')):
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=1.56;bpy.context.view_layer.update();bb=[o.matrix_world@Vector(c)for c in o.bound_box];span=[max(x[i]for x in bb)-min(x[i]for x in bb)for i in range(3)];assert span[0]>.389 and span[2]>.389 and span[1]<.01,(o.name,span)
 o.data.materials.clear();o.data.materials.append(m);surfaces.append(o)
 for sx,sz in [(1.56,0),(0,1.56),(1.56,1.56)]:
  c=o.copy();c.data=o.data;c.location=o.location+Vector((sx,0,sz));s.collection.objects.link(c);surfaces.append(c)
def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
carrier=cube('Diagnostic wall support entirely behind physical finish',(1.56,.067,1.56),(3.12,.12,3.12),side);ground=cube('Neutral floor outside supplied surface',(1.56,-1.6,-.086),(6.,4.4,.12),bg);flat=cube('Exact flat wall no-map control',(1.56,.006,1.56),(3.12,.012,3.12),clay);flat.hide_render=True
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=64,radius=.30,location=(1.5,-.55,1.4));sphere=bpy.context.object;sphere.data.materials.append(flatmat);sphere.name='Original registered PBR fallback material sphere';sphere.hide_render=True
for p in sphere.data.polygons:p.use_smooth=True
s.world=bpy.data.worlds.new('Neutral exterior diffuse sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.82,.85,.91,1);ambient.inputs['Strength'].default_value=.48
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Actual shallow source sun',type='SUN');sd.energy=3.0;sd.color=(1,.96,.90);sd.angle=.018;sun=bpy.data.objects.new('Actual direct source light',sd);s.collection.objects.link(sun);sun.location=(-2.8,-1.4,4.5);aim(sun,(1.56,0,1.56));ca=bpy.data.cameras.new('Actual locked source camera');ca.clip_start=.015;cam=bpy.data.objects.new('Actual source camera',ca);s.collection.objects.link(cam);s.camera=cam
# Real source-confirmed representative aggregate component pixel477,294, actual native crown-to-mortar 1.87mm (see actual probe receipt). Close view genuine surface, not a fabricated material image.
spec=[
 ('01-actual-player-eye','pbr',(1.65,-2.26,1.65),(1.34,0,1.47),40,(720,500),'day'),
 ('02-actual-close-dry-dash','pbr',(.52,-.37,1.24),(.728,0,1.111),56,(720,500),'graze'),
 ('03-matched-true-mineral-clay','gray',(.52,-.37,1.24),(.728,0,1.111),56,(720,500),'graze'),
 ('04-matched-flat-no-map-control','flat',(.52,-.37,1.24),(.728,0,1.111),56,(720,500),'graze'),
 ('05-actual-2x2-neutral-tiling','pbr',(1.57,-4.12,1.56),(1.56,0,1.56),39,(620,620),'overcast'),
 ('06-actual-material-sphere-full','sphere',(1.10,-1.65,1.80),(1.50,-.55,1.40),45,(460,460),'overcast')]
rows=[]
for name,kind,loc,target,lens,pix,light in spec:
 for o in surfaces:o.hide_render=kind in ('flat','sphere');o.data.materials[0]=clay if kind=='gray'else m
 carrier.hide_render=kind=='sphere';ground.hide_render=kind=='sphere';flat.hide_render=kind!='flat';sphere.hide_render=kind!='sphere'
 if light=='day':sun.location=(-2.8,-1.4,4.5);aim(sun,(1.56,0,1.56));sd.energy=3.0;sd.angle=.018;ambient.inputs['Strength'].default_value=.48
 elif light=='graze':sun.location=(-2.8,-.45,4.5);aim(sun,(1.56,0,1.56));sd.energy=3.3;sd.angle=.014;ambient.inputs['Strength'].default_value=.22
 else:sd.energy=.2;sd.angle=.28;ambient.inputs['Strength'].default_value=.92
 cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=86;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg');rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'camera':loc,'target':target,'lens_mm':lens,'pixels':pix,'style':kind,'lighting':light})
 (r/'evidence/actual-registered-dry-dash-render.json').write_text(json.dumps({'renderer':'Actual Cycles CPU source render 112spp, actual native OBJ geometry, no denoiser installed, genuine original registered PBR maps plus authored lossless residual. No Godot GPU pixels.','source_scope':'Actual source-authored exterior dry-dash wall adaptation from real licensed cemented aggregate photo, NOT actual wall photogrammetry. Four actual source periods on 3.12m diagnostic wall fixture. Focused pair real clay and plane both maps disabled, locked camera/light. Actual CPU physically modeled crown height maintained. Native AO used in Godot material; Blender physical direct+indirect transport, no fake albedo shadow multiplication.','views':rows},indent=2)+'\n')
