"""Actual licensed 1.5m source PBR and registered geometry diagnostic; no real tile construction claim."""
from pathlib import Path
import bpy,numpy as np,json
from mathutils import Vector
root=Path(__file__).resolve().parents[1];out=root/'previews';bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.014;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.cycles.seed=17;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.35
world=bpy.data.worlds.new('Neutral studio');world.use_nodes=True;sc.world=world
def plain(name,c,r):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=c;b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=0;return m
mat=plain('MAT_URB_Ceramic_Warm_001',(.2,.13,.085,1),.588);nodes=mat.node_tree.nodes;links=mat.node_tree.links;b=nodes['Principled BSDF'];b.inputs['IOR'].default_value=1.48
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=nodes.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(root/'production/textures'/f'TEX_URB_Ceramic_Warm_001_{role}.png'));t.image.colorspace_settings.name=space;t.extension='REPEAT'
 if role=='NormalGL':nm=nodes.new('ShaderNodeNormalMap');links.new(t.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],b.inputs['Normal'])
 else:links.new(t.outputs['Color'],b.inputs[target])
uniform=mat.copy();uniform.name='Uniform roughness negative';ub=uniform.node_tree.nodes['Principled BSDF'];uniform.node_tree.links.remove(ub.inputs['Roughness'].links[0]);ub.inputs['Roughness'].default_value=.588
clay=plain('Gray solid no maps',(.44,.44,.44,1),.72)
PER=1.5;PITCH=PER/2048
def mesh(name,verts,faces,m):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();uv=me.uv_layers.new(name='World metre UV')
 for lp in me.loops:
  v=me.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(v.x/PER,v.y/PER)
 o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(m);return o
tile=mesh('Metric 1.5m floor tile PBR',[(0,0,0),(PER,0,0),(PER,PER,0),(0,PER,0)],[(0,1,2,3)],mat);tiles=[tile]
for x,y in [(1,0),(0,1),(1,1)]:
 o=bpy.data.objects.new('Exact linked tile',tile.data);sc.collection.objects.link(o);o.location=(x*PER,y*PER,0);tiles.append(o)
h=np.load(root/'source/coupon-height.npy');rows,cols=h.shape;ox=966*PITCH;oy=(2047-1507)*PITCH;cx=ox+(cols-1)*PITCH/2;cy=oy+(rows-1)*PITCH/2;span=(cols-1)*PITCH
verts=[(ox+i*PITCH,oy+j*PITCH,.009*(float(h[j,i])-.6341039)) for j in range(rows) for i in range(cols)]
faces=[(j*cols+i,j*cols+i+1,(j+1)*cols+i+1,(j+1)*cols+i) for j in range(rows-1) for i in range(cols-1)]
coupon=mesh('Actual source registered four way gray relief',verts,faces,clay)
for f in coupon.data.polygons:f.use_smooth=True
flat=mesh('Exact flat negative',[(ox,oy,0),(ox+span,oy,0),(ox+span,oy+span,0),(ox,oy+span,0)],[(0,1,2,3)],clay)
bpy.ops.mesh.primitive_uv_sphere_add(segments=96,ring_count=48,radius=.47,location=(.7,.7,0));sphere=bpy.context.object;sphere.data.materials.append(mat)
for f in sphere.data.polygons:f.use_smooth=True
def area(name,pos,target,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Key',(1,1,2),(1,1,0),250,1.0);fill=area('Fill',(2,-1,1),(1,1,0),90,2);cd=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('Review',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.015
def shot(name,show,loc,target,lens,keypos,energy,size,fillp,amb,mt=None):
 for o in tiles+[coupon,flat,sphere]:o.hide_render=o not in show
 tile.data.materials[0]=mt or mat;key.location=keypos;key.rotation_euler=(Vector(target)-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=energy;key.data.size=size;fill.data.energy=fillp;world.node_tree.nodes['Background'].inputs['Strength'].default_value=amb;cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens;sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-four-tile-neutral',tiles,(1.8,-3.2,3.2),(1.5,1.5,0),37,(1,1.8,3),400,2,140,.30)
shot('02-sphere-neutral',[sphere],(.7,-1.1,1.1),(.7,.7,0),50,(1,-.2,1.6),160,1.4,50,.22)
shot('03-floor-neutral',[tile],(.75,-1.8,2.1),(.75,.75,0),45,(.2,1.0,2),200,1.4,80,.27)
loc=(cx-.25,cy-.52,.42);aim=(cx,cy,0)
shot('04-close-actual-rough',[tile],loc,aim,58,(cx+.35,cy+.25,.8),100,.5,28,.17)
shot('05-close-uniform-rough-negative',[tile],loc,aim,58,(cx+.35,cy+.25,.8),100,.5,28,.17,uniform)
loc=(cx-.19,cy-.34,.25)
shot('06-physical-clay-left',[coupon],loc,aim,58,(cx-.55,cy,.10),30,.16,0,.06)
shot('07-flat-clay-left',[flat],loc,aim,58,(cx-.55,cy,.10),30,.16,0,.06)
shot('08-physical-clay-right',[coupon],loc,aim,58,(cx+.55,cy,.10),30,.16,0,.06)
shot('09-flat-clay-right',[flat],loc,aim,58,(cx+.55,cy,.10),30,.16,0,.06)
for o in tiles:o.hide_render=False
for o in [coupon,flat,sphere]:o.hide_render=True
tile.data.materials[0]=mat;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(root/'source/K-CERAMIC_TILE-001-Editable.blend'))
(root/'evidence/blender-proof.json').write_text(json.dumps({'renderer':'actual Cycles CPU96','metric_m':PER,'grid_pitch_mm':PITCH*1000,'point_count':len(verts),'scope':'real registered shared finish/grout microgeometry diagnostic, no vendor height calibration or production tile thickness','images':sorted(x.name for x in out.glob('*.png'))},indent=2))
