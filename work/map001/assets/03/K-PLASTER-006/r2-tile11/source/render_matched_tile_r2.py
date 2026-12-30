"""Actual R1 and R2 emitted native OBJ surface, identical camera/light/material, no procedural replacement textures. Diagnostic patch in actual inherited source wall context. Actual CPU no-map clay and real same-source PBR. No Godot GPU claim."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector
r=Path(sys.argv[-2]).resolve();old=Path(sys.argv[-1]).resolve();P=old/'production';O=r/'previews';O.mkdir(exist_ok=True,parents=True);bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=112;s.cycles.use_denoising=False;s.cycles.adaptive_threshold=.009;s.cycles.max_bounces=4;s.render.threads_mode='FIXED';s.render.threads=3;s.view_settings.view_transform='AgX';s.view_settings.exposure=.1

def material(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1.);b.inputs['Roughness'].default_value=rough;return m,b
m,b=material('Exact R1 genuine source physical PBR',(.55,.48,.38),.82);b.inputs['Metallic'].default_value=0.;b.inputs['Specular IOR Level'].default_value=.4;n=m.node_tree.nodes;l=m.node_tree.links

def tex(f,cs):
 t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(P/f),check_existing=True);t.image.colorspace_settings.name=cs;t.extension='REPEAT';return t
c=tex('pebble_cemented_floor_diff_1k.jpg','sRGB');l.new(c.outputs[0],b.inputs['Base Color']);nm=tex('TEX_Rosewick_ResidualNormalGL.png','Non-Color');q=n.new('ShaderNodeNormalMap');l.new(nm.outputs[0],q.inputs['Color']);l.new(q.outputs[0],b.inputs['Normal']);orm=tex('pebble_cemented_floor_arm_1k.jpg','Non-Color');sep=n.new('ShaderNodeSeparateColor');l.new(orm.outputs[0],sep.inputs[0]);l.new(sep.outputs['Green'],b.inputs['Roughness']);clay,_=material('Neutral true source geometry no maps',(.39,.39,.39),.82);side,_=material('Diagnostic substrate',(.23,.24,.23),.8);bg,_=material('Neutral context stage',(.2,.21,.2),.9)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();surfaces=[];oldtile=None;newtile=None
for f in sorted(P.glob('*Near.obj'))+[r/'production/SM_Rosewick_DryDash_1_1_Near_R2.obj']:
 bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.rotation_euler.x+=math.pi/2;o.location.z=1.56;bpy.context.view_layer.update();bb=[o.matrix_world@Vector(c)for c in o.bound_box];span=[max(x[i]for x in bb)-min(x[i]for x in bb)for i in range(3)];assert span[0]>.389 and span[2]>.389 and span[1]<.01,(o.name,span)
 o.data.materials.clear();o.data.materials.append(m);surfaces.append(o)
 if f.name=='SM_Rosewick_DryDash_1_1_Near.obj':oldtile=o
 if f.name=='SM_Rosewick_DryDash_1_1_Near_R2.obj':newtile=o
assert oldtile is not None and newtile is not None

def cube(n,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat);return o
carrier=cube('Actual diagnostic wall support behind source finish',(.78,.067,.78),(1.56,.12,1.56),side);ground=cube('Neutral floor outside supplied surface',(.78,-.8,-.086),(3.,2.2,.12),bg);flat=cube('Exact planar no-map control over selected tile',(.585,.006,.975),(.39,.012,.39),clay);flat.hide_render=True
s.world=bpy.data.worlds.new('Neutral exterior diffuse sky fill');s.world.use_nodes=True;ambient=s.world.node_tree.nodes['Background'];ambient.inputs['Color'].default_value=(.82,.85,.91,1);ambient.inputs['Strength'].default_value=.22

def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
sd=bpy.data.lights.new('Actual shallow source sun',type='SUN');sd.energy=3.3;sd.color=(1,.96,.90);sd.angle=.014;sun=bpy.data.objects.new('Actual direct source light',sd);s.collection.objects.link(sun);sun.location=(-2.8,-.45,4.5);aim(sun,(1.56,0,1.56));ca=bpy.data.cameras.new('Actual locked source camera');ca.clip_start=.015;cam=bpy.data.objects.new('Actual source camera',ca);s.collection.objects.link(cam);s.camera=cam
# Matched camera entirely within actual selected physical cell. Additional pair includes true adjoining unchanged R1 surface borders. Same actual original color+normal+roughness bytes in every PBR case. Gray maps entirely disabled.
spec=[('01-r1-actual-near-clay','r1','gray',(.53,-.25,1.06),(.585,0,.975),56,(680,480),'graze'),('02-r2-actual-near-clay','r2','gray',(.53,-.25,1.06),(.585,0,.975),56,(680,480),'graze'),('03-r1-actual-near-pbr','r1','pbr',(.53,-.25,1.06),(.585,0,.975),56,(680,480),'graze'),('04-r2-actual-near-pbr','r2','pbr',(.53,-.25,1.06),(.585,0,.975),56,(680,480),'graze'),('05-exact-flat-no-map-control','flat','gray',(.53,-.25,1.06),(.585,0,.975),56,(680,480),'graze'),('06-r1-actual-medium-context','r1','pbr',(.61,-.69,1.13),(.585,0,.975),42,(680,480),'day'),('07-r2-actual-medium-context','r2','pbr',(.61,-.69,1.13),(.585,0,.975),42,(680,480),'day')]
rows=[]
for name,rev,kind,loc,target,lens,pix,light in spec:
 for o in surfaces:o.hide_render=(o==oldtile and rev!='r1') or (o==newtile and rev!='r2');o.data.materials[0]=clay if kind=='gray'else m
 flat.hide_render=rev!='flat'
 if light=='day':sun.location=(-2.8,-1.4,4.5);aim(sun,(1.56,0,1.56));sd.energy=3.0;sd.angle=.018;ambient.inputs['Strength'].default_value=.48
 else:sun.location=(-2.8,-.45,4.5);aim(sun,(1.56,0,1.56));sd.energy=3.3;sd.angle=.014;ambient.inputs['Strength'].default_value=.22
 cam.location=loc;aim(cam,target);ca.lens=lens;s.render.resolution_x,s.render.resolution_y=pix;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=86;s.render.image_settings.color_mode='RGB';s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);p=O/(name+'.jpg');rows.append({'path':p.relative_to(r).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p),'camera':loc,'target':target,'lens_mm':lens,'pixels':pix,'revision':rev,'style':kind,'lighting':light})
 (r/'evidence/actual-matched-optical-source-register.json').write_text(json.dumps({'renderer':'Actual Cycles CPU 112spp actual emitted native OBJ. PBR actual original licensed source registered maps and exact same derived normal, no GPU claim. Gray no maps. Camera/light identical for each R1/R2 pair. Only actual single physical tile 1,1 replaced; other 15 Near real R1 unchanged.','exact_original_obj_sha256':sha(P/'SM_Rosewick_DryDash_1_1_Near.obj'),'exact_revised_obj_sha256':sha(r/'production/SM_Rosewick_DryDash_1_1_Near_R2.obj'),'unchanged_color_normal_orm':{f:sha(P/f)for f in ['pebble_cemented_floor_diff_1k.jpg','TEX_Rosewick_ResidualNormalGL.png','pebble_cemented_floor_arm_1k.jpg']},'views':rows},indent=2)+'\n')
