"""Actual licensed linen PBR and physical source-corresponding micro-relief proof. No actual textile mechanics."""
from pathlib import Path
import bpy,numpy as np,math,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.seed=22;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.35
world=bpy.data.worlds.new('Neutral controlled studio');world.use_nodes=True;sc.world=world
X=.2707081392677;Y=.2712999880314;dx=X/2048;dy=Y/2052
def m(name,c,r):
 mat=bpy.data.materials.new(name);mat.use_nodes=True;bs=mat.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=r;bs.inputs['Metallic'].default_value=0.;return mat
cloth=m('Exact source backed opaque linen material',(.24,.31,.42,1),.709);clay=m('Neutral clay proof no maps',(.43,.43,.43,1),.8)
nodes=cloth.node_tree.nodes;links=cloth.node_tree.links;b=nodes['Principled BSDF']
for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('NormalGL','Normal','Non-Color')]:
 t=nodes.new('ShaderNodeTexImage');t.name=role;t.image=bpy.data.images.load(str(p/'production/textures'/f'TEX_URB_RoughLinen_001_{role}.png'));t.image.colorspace_settings.name=space;t.extension='REPEAT'
 if role=='NormalGL':nm=nodes.new('ShaderNodeNormalMap');links.new(t.outputs['Color'],nm.inputs['Color']);links.new(nm.outputs['Normal'],b.inputs['Normal'])
 else:links.new(t.outputs['Color'],b.inputs[target])
def mesh(name,vs,fs,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();uv=me.uv_layers.new(name='Exact rectangular source metre UV')
 for lp in me.loops:
  v=me.vertices[lp.vertex_index].co;uv.data[lp.index].uv=(v.x/X,v.y/Y)
 o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(mat);return o
tile=mesh('One exact metric tile sample',[(0,0,0),(X,0,0),(X,Y,0),(0,Y,0)],[(0,1,2,3)],cloth);tiles=[tile]
for x,y in [(1,0),(0,1),(1,1)]:
 o=bpy.data.objects.new('Exact shared plane',tile.data);sc.collection.objects.link(o);o.location=(x*X,y*Y,0);tiles.append(o)
# Broad authored curved swatch supports actual fabric appearance, not a simulated cloth garment.
grid=48;vs=[];fs=[]
for j in range(grid):
 for i in range(grid):
  x=X*i/(grid-1);y=Y*j/(grid-1);z=.021*math.sin(2*math.pi*x/X)*math.sin(math.pi*y/Y)+.006*math.cos(math.pi*y/Y);vs.append((x,y,z))
for j in range(grid-1):
 for i in range(grid-1):
  k=j*grid+i;fs.append((k,k+1,k+grid+1,k+grid))
fold=mesh('Original curved swatch visual diagnostic',vs,fs,cloth)
for f in fold.data.polygons:f.use_smooth=True
h=np.load(p/'source/coupon-height.npy');n,mn=h.shape;ox=899*dx;oy=(2051-1176)*dy;cx=ox+(mn-1)*dx/2;cy=oy+(n-1)*dy/2; sx=(mn-1)*dx;sy=(n-1)*dy
verts=[(ox+i*dx,oy+j*dy,.00035*(float(h[j,i])-.43131152)) for j in range(n) for i in range(mn)];faces=[(j*mn+i,j*mn+i+1,(j+1)*mn+i+1,(j+1)*mn+i) for j in range(n-1) for i in range(mn-1)]
coupon=mesh('Exact 40mm source-registered micro weave gray',verts,faces,clay)
for f in coupon.data.polygons:f.use_smooth=True
flat=mesh('Matched flat gray control',[(ox,oy,0),(ox+sx,oy,0),(ox+sx,oy+sy,0),(ox,oy+sy,0)],[(0,1,2,3)],clay)
def area(name,pos,target,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Directional area',(.1,.1,.6),(.14,.14,0),32,.20);fill=area('Opposite fill',(.5,-.2,.35),(.14,.14,0),10,.30);cd=bpy.data.cameras.new('Review camera');cam=bpy.data.objects.new('Review camera',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.003
def shot(name,show,loc,aim,lens,keypos,power,size,fillp,amb):
 for o in tiles+[fold,coupon,flat]:o.hide_render=o not in show
 cam.location=loc;cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens;key.location=keypos;key.rotation_euler=(Vector(aim)-key.location).to_track_quat('-Z','Y').to_euler();key.data.energy=power;key.data.size=size;fill.data.energy=fillp;world.node_tree.nodes['Background'].inputs['Strength'].default_value=amb;sc.render.filepath=str(p/'previews'/f'{name}.png');bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-four-tile-metric',tiles,(.29,-.55,.66),(.2707,.2713,0),42,(.10,.20,.6),42,.30,18,.22)
shot('02-curved-swatch-neutral',[fold],(.28,-.23,.30),(.135,.135,0),53,(.03,.18,.37),18,.17,8,.20)
shot('03-curved-swatch-reverse',[fold],(-.12,.43,.24),(.135,.135,0),53,(.4,.08,.35),18,.17,8,.20)
aim=(cx,cy,0);loc=(cx-.035,cy-.065,.05)
shot('04-close-fabric-physical-scale',[tile],loc,aim,58,(cx+.05,cy+.04,.065),.7,.03,.08,.16)
loc=(cx-.026,cy-.036,.032)
shot('05-physical-clay-left',[coupon],loc,aim,60,(cx-.060,cy,.018),.22,.015,0,.06)
shot('06-flat-clay-left',[flat],loc,aim,60,(cx-.060,cy,.018),.22,.015,0,.06)
shot('07-physical-clay-right',[coupon],loc,aim,60,(cx+.060,cy,.018),.22,.015,0,.06)
shot('08-flat-clay-right',[flat],loc,aim,60,(cx+.060,cy,.018),.22,.015,0,.06)
for o in tiles:o.hide_render=False
for o in [fold,coupon,flat]:o.hide_render=True
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/K-FABRIC-001-Editable.blend'))
(p/'evidence/render-proof.json').write_text(json.dumps({'scope':'actual licensed backed opaque material and finite source-based sub-mm geometry diagnostic; not vendor physical calibration or cloth mechanics','metric_m':[X,Y],'crop_vertices':len(verts),'renderer':'actual Blender Cycles CPU96 adaptive','images':sorted(f.name for f in (p/'previews').glob('*.png'))},indent=2))
