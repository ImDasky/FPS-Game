"""Blender 4.3 CPU. Render two no-dust registered backplates from original project receiving assets.
Run with blender --background --factory-startup -t 4 --python <this> -- ARCH_MATRIX_DIR TEX_DIR POWDER_DIR STUDYDIR.
The matrix dir contains A-WALL-006/r1, A-INT-005/r2, A-CEILING-002/r1. Receivers are read only."""
from pathlib import Path
import sys,json,math,hashlib,re
import bpy,numpy as np
from mathutils import Vector
root,tex,fmat,output=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index("--")+1:]); output.mkdir(exist_ok=True,parents=True)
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
# Original three-module open-sided fit fixture, not a production map. We add only a neutral sky and sun.
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.54,.65,.83,1);bg.inputs[1].default_value=.16
sol=bpy.data.lights.new('Shallow daylight along Venn entry field','SUN');sol.energy=2.4;sol.angle=.04;sol.color=(1,.91,.78)
so=bpy.data.objects.new('Study daylight',sol);bpy.context.collection.objects.link(so);so.rotation_euler=vec((.19,-.39,-1)).to_track_quat('-Z','Y').to_euler()
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=80;scene.cycles.seed=184;scene.cycles.use_adaptive_sampling=False;scene.cycles.use_denoising=False
scene.cycles.max_bounces=5;scene.render.threads_mode='FIXED';scene.render.threads=4
scene.render.resolution_x=896;scene.render.resolution_y=518;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='OPEN_EXR';scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='32';scene.view_settings.view_transform='Standard'
camdata=bpy.data.cameras.new('Actual fixed inspection, 1.62m eye');cam=bpy.data.objects.new('Camera',camdata);bpy.context.collection.objects.link(cam);scene.camera=cam;camdata.sensor_fit='HORIZONTAL';camdata.sensor_width=36;camdata.clip_start=.02;camdata.clip_end=50
poses={'outward':([2.92,1.62,-3.02],[1.99,1.67,0.05],32.),'inward':([2.78,1.62,-.30],[1.89,1.56,-3.94],35.)}
j={'backplates':'Blender 4.3 Cycles CPU, 80 spp, original native OBJ + material texture sources; no VFX enabled in bases. UV0 physically present. No Godot frames.','w':896,'h':518,'sources':assets,'views':{},'scene':'Actual Merrin three-module A-WALL-006, A-INT-005, A-CEILING-002 fit assembly. Coordinate origin rebased to north window; cabinet leaf in original closed native pose. No invented city backdrop or room dressing.'}
for name,(pos,look,lens) in poses.items():
 cam.location=vec(pos);cam.rotation_euler=(vec(look)-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=lens;bpy.context.view_layer.update();deps=bpy.context.evaluated_depsgraph_get();P=cam.calc_matrix_camera(deps,x=896,y=518);clip=P@cam.matrix_world.inverted();j['views'][name]={'camera':pos,'focus':look,'lens_mm':lens,'blender_clip':[list(v)for v in clip]}
 f=output/(name+'.exr');scene.render.filepath=str(f);bpy.ops.render.render(write_still=True);im=bpy.data.images.load(str(f),check_existing=False);a=np.empty(896*518*4,np.float32);im.pixels.foreach_get(a);np.save(output/(name+'-linear.npy'),np.flipud(a.reshape(518,896,4))[:,:,:3].copy());bpy.data.images.remove(im)
(output/'plates-and-provenance.json').write_text(json.dumps(j,indent=2)+'\n')
