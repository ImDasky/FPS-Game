"""Actual source-corresponding detached corrugated metal material sample. Not manufacturing instructions or game integration."""
from pathlib import Path
import bpy,math,numpy as np,bmesh,json
from mathutils import Vector
p=Path(__file__).resolve().parents[1];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=96;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.012;sc.cycles.use_denoising=False;sc.cycles.seed=42;sc.render.threads_mode='FIXED';sc.render.threads=2;sc.render.resolution_x=960;sc.render.resolution_y=720;sc.view_settings.view_transform='AgX'
PER=1.12;pitch=PER/2048
clay=bpy.data.materials.new('Neutral no maps');clay.use_nodes=True;bs=clay.node_tree.nodes['Principled BSDF'];bs.inputs['Base Color'].default_value=(.44,.44,.44,1);bs.inputs['Roughness'].default_value=.75
def material(name,normal):
 m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;bs=n['Principled BSDF']
 for role,target,space in [('BaseColor','Base Color','sRGB'),('Roughness','Roughness','Non-Color'),('Metallic','Metallic','Non-Color'),(normal,'Normal','Non-Color')]:
  im=n.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(p/'production/textures'/f'TEX_URB_Corrugated_Iron_001_{role}.png'));im.image.colorspace_settings.name=space
  if target=='Normal':nm=n.new('ShaderNodeNormalMap');l.new(im.outputs['Color'],nm.inputs['Color']);l.new(nm.outputs['Normal'],bs.inputs['Normal'])
  else:l.new(im.outputs['Color'],bs.inputs[target])
 return m
raw=material('Original raw macro rib normal flat-control role','NormalGL');res=material('Physically corrugated sample residual normal role','NormalResidualGL')
# Real source-corresponding thin shaped sample: actual H values sampled .00164m lateral/ .00547m along; diagnostic not runtime mesh.
h=np.load(p/'source/coupon-height.npy');rows,cols=h.shape;xs=list(range(0,cols,3));ys=list(range(0,rows,10));
if xs[-1]!=cols-1:xs.append(cols-1)
if ys[-1]!=rows-1:ys.append(rows-1)
nx,ny=len(xs),len(ys);med=float(np.median(h));x0=460*pitch;z0=(2047-1550)*pitch
verts=[(x0+i*pitch,-.023579*(float(h[j,i])-med),z0+j*pitch) for j in ys for i in xs];N=len(verts);verts+=[(x,y+.0006,z) for x,y,z in verts];faces=[]
for j in range(ny-1):
 for i in range(nx-1):
  k=j*nx+i;q=(k,k+1,k+nx+1,k+nx);faces.extend([q,tuple(N+t for t in reversed(q))])
edge=list(range(nx))+[j*nx+nx-1 for j in range(1,ny)]+[(ny-1)*nx+i for i in range(nx-2,-1,-1)]+[j*nx for j in range(ny-2,0,-1)]
for i,j in enumerate(edge):q=edge[(i+1)%len(edge)];faces.append((j,N+j,N+q,q))
def mesh(name,v,f,m):
 me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);me.update();uv=me.uv_layers.new(name='physical metre UV');o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.materials.append(m)
 for po in me.polygons:
  for li in po.loop_indices:
   co=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(co.x/PER,co.z/PER)
   po.use_smooth=True
 return o
shaped=mesh('Actual thin formed five-rib diagnostic sample',verts,faces,res);bm=bmesh.new();bm.from_mesh(shaped.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(shaped.data);bm.free()
flat=mesh('Flat geometry negative',[(x0,0,z0),(x0+(cols-1)*pitch,0,z0),(x0+(cols-1)*pitch,0,z0+(rows-1)*pitch),(x0,0,z0+(rows-1)*pitch)],[(0,1,2,3)],clay)
plane=mesh('Raw full metric panel',[(0,0,0),(PER,0,0),(PER,0,PER),(0,0,PER)],[(0,1,2,3)],raw);tiles=[plane]
for i,j in [(1,0),(0,1),(1,1)]:o=bpy.data.objects.new('Tile exact shared mesh',plane.data);sc.collection.objects.link(o);o.location=(i*PER,0,j*PER);tiles.append(o)
world=bpy.data.worlds.new('neutral dark studio');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Strength'].default_value=.22;sc.world=world
def area(name,pos,target,power,size):d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);sc.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
key=area('Shallow directional area',(.05,-.35,.65),(.45,0,.45),65,.4);fill=area('Ambient reflection counterpart',(1.1,-.9,1.3),(.45,0,.45),55,1.1);cd=bpy.data.cameras.new('review');cam=bpy.data.objects.new('review',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.01
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(p/'source/K-METAL-002-Editable-Material-And-Sample.blend'))
art=[shaped,flat]+tiles
def shot(name,show,loc,target,lens,mat=None,energy=65,fill_energy=55):
 for o in art:o.hide_render=o not in show
 if mat:shaped.data.materials[0]=mat
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cd.lens=lens;key.data.energy=energy;fill.data.energy=fill_energy;sc.render.filepath=str(p/'previews'/(name+'.png'));bpy.ops.render.render(write_still=True);print('READY',name,flush=True)
shot('01-actual-four-tile-raw-normal',tiles,(1.2,-3.0,1.2),(1.12,0,1.12),42,energy=300,fill_energy=180)
loc=(.23,-.48,.57);aim=(.44,0,.44)
shot('02-shaped-residual-actual', [shaped],loc,aim,55,res)
shot('03-shaped-double-rib-negative',[shaped],loc,aim,55,raw)
shot('04-shaped-neutral-clay',[shaped],loc,aim,55,clay)
shot('05-flat-neutral-negative',[flat],loc,aim,55)
shot('06-shaped-grazing-thickness',[shaped],(.09,-.19,.55),aim,54,res,energy=42,fill_energy=30)
(p/'evidence/render-proof.json').write_text(json.dumps({'geometry_scope':'actual source metric thin closed diagnostic five-rib sheet; no product/measurement/game claim','source_vertex_steps':[3,10],'closed_vertices':len(verts),'frames':sorted(f.name for f in (p/'previews').glob('*.png')),'renderer':'Blender CPU96 actual'},indent=2))
