"""Actual original marker on actual generated prior registered D-SIDEWALK-003 source triangles, with original registered texture bodies read-only. Not native GPU shader parity."""
from pathlib import Path
import sys,json,hashlib,bpy
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];R=Path(args[0]).resolve();H=Path(args[1]).resolve();views=args[2:];s=bpy.context.scene
g=json.loads((R/'proof/actual-grade-render-reference.json').read_text());p=R.parent/'canalwalk/temporary-original-grade-source.obj';assert hashlib.sha256(p.read_bytes()).hexdigest()==g['export_sha256']
for q in g['actual_existing_material_refs']:
 b=(H/q['fixture']).read_bytes();assert hashlib.sha256(b).hexdigest()==q['sha256']
obs=[o for o in bpy.data.objects if o.type=='MESH'];assert len(obs)==33 and sum(len(o.data.polygons)for o in obs)==19348
for o in obs:o.location+=Vector((1.10,2.64,.10))
def material(role):
 m=bpy.data.materials.new('Prior exact '+role+' source');m.use_nodes=True;nt=m.node_tree;b=nt.nodes['Principled BSDF']
 pref='TEX_URB_Curb_Limestone_001_'if role=='Limestone'else 'TEX_URB_Concrete_Cast_001_'
 def tx(name,cs):
  t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(H/'donors/textures'/(pref+name)),check_existing=True);t.image.colorspace_settings.name=cs;return t
 col=tx('Base.png'if role=='Limestone'else'BaseColor.png','sRGB')
 if role=='Bed':
  mul=nt.nodes.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.;mul.inputs[2].default_value=(.76,.70,.64,1);nt.links.new(col.outputs[0],mul.inputs[1]);nt.links.new(mul.outputs[0],b.inputs['Base Color'])
 else:nt.links.new(col.outputs[0],b.inputs['Base Color'])
 nt.links.new(tx('Roughness.png','Non-Color').outputs[0],b.inputs['Roughness']);nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;nt.links.new(tx('NormalGL.png','Non-Color').outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],b.inputs['Normal']);return m
mats={r:material(r)for r in ('Concrete','Limestone','Bed')}
before=set(bpy.data.objects);bpy.ops.wm.obj_import(filepath=str(p),forward_axis='NEGATIVE_Z',up_axis='Y')
o=[q for q in set(bpy.data.objects)-before if q.type=='MESH'];assert sum(len(q.data.polygons)for q in o)==4700
for q in o:
 role=q.name.split('_')[-1];assert role in mats,q.name;q.data.materials.clear();q.data.materials.append(mats[role])
# Separate neutral surroundings only, beyond the actual original floor patch.
m=bpy.data.materials.new('Diagnostic surrounding ground only');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.24,.25,.23,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.86
bpy.ops.mesh.primitive_plane_add(size=150,location=(0,0,-.040));bpy.context.object.data.materials.append(m)
def aim(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,p,e,w,h,c,t):
 d=bpy.data.lights.new(n,'AREA');d.energy=e;d.shape='RECTANGLE';d.size=w;d.size_y=h;d.color=c;o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=p;aim(o,t)
world=bpy.data.worlds.new('Neutral soft outdoor sky');world.use_nodes=True;world.node_tree.nodes['Background'].inputs[0].default_value=(.73,.78,.82,1);world.node_tree.nodes['Background'].inputs[1].default_value=.44;s.world=world
area('Broad daylight',(-.7,.3,4.),405,2.2,2.2,(1,.96,.91),(1.44,2.55,1.05))
area('Soft exterior bounce',(3.3,.5,2.4),115,1.8,2.0,(.89,.95,1),(1.44,2.55,1.10));area('Back side sky',(2.4,4.0,3.2),110,1.4,1.6,(.96,.98,1),(1.44,2.55,1.0))
cam=bpy.data.cameras.new('Actual source grade camera');o=bpy.data.objects.new('Actual source grade camera',cam);s.collection.objects.link(o);s.camera=o;cam.clip_start=.02
s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=96;s.cycles.adaptive_threshold=.015;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
# Low elevation directional source for the actual masonry relief; identical at the paired clay camera.
sun=bpy.data.lights.new('Low-angle directional relief','SUN');sun.energy=2.2;sun.angle=.10
lo=bpy.data.objects.new('Low-angle directional relief',sun);s.collection.objects.link(lo);lo.rotation_euler=Vector((.9,.32,-.29)).to_track_quat('-Z','Y').to_euler()
poses={'grade-player-eye':((2.15,1.10,1.65),(1.10,2.64,.30),42,700,660),'grade-beauty':((2.35,1.12,1.13),(1.10,2.64,.30),43,700,600),'grade-interior':((1.65,2.08,1.65),(1.10,2.64,.22),49,700,600),'grade-grazing':((2.12,1.60,.73),(1.10,2.64,.32),48,720,600),'grade-grazing-clay':((2.12,1.60,.73),(1.10,2.64,.32),48,720,600)}
orig={o.name:list(o.data.materials)for o in s.objects if o.type=='MESH'}
clay=bpy.data.materials.new('Actual textureless neutral clay');clay.use_nodes=True;bb=clay.node_tree.nodes['Principled BSDF'];bb.inputs['Base Color'].default_value=(.235,.235,.235,1.);bb.inputs['Roughness'].default_value=.76
assert not any(n.type=='TEX_IMAGE'for n in clay.node_tree.nodes)
for name in views:
 for m in s.objects:
  if m.type=='MESH':
   for i,q in enumerate(orig[m.name]):m.data.materials[i]=clay if name.endswith('clay')else q
 p,t,l,w,h=poses[name];o.location=p;aim(o,t);cam.lens=l;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(R/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('ROOKERY_R2_ACTUAL_GRADE',name,flush=True)
