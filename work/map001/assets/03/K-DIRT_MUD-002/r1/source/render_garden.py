"""Source optics of the *actual* fitted Godot-ready Ashdown solids in the original plant-bay arrays, scripts and surfaces. This is not a native GPU image. The old organic surface is explicitly omitted for the archive's optional cosmetic grade only."""
from pathlib import Path
import bpy,sys,os,json,hashlib,numpy as np
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];r,fix,native,out=map(lambda q:Path(q).resolve(),args[:4]);out.mkdir(exist_ok=True,parents=True);P=r/'production'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def simple(name,c,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=rough;return m,b
def source_mat(name,base,norm,rough,channel,normal_strength=.7,mul=(1,1,1)):
 m,b=simple(name,(.4,.4,.4),.74);N=m.node_tree.nodes;L=m.node_tree.links
 def tex(p,space):
  n=N.new('ShaderNodeTexImage');n.image=bpy.data.images.load(str(p),check_existing=True);n.image.colorspace_settings.name=space;return n.outputs[0]
 color=tex(base,'sRGB')
 if min(mul)<1:
  f=N.new('ShaderNodeMixRGB');f.blend_type='MULTIPLY';f.inputs[0].default_value=1;f.inputs[2].default_value=(*mul,1);L.new(color,f.inputs[1]);color=f.outputs[0]
 L.new(color,b.inputs['Base Color']);nm=N.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=normal_strength;L.new(tex(norm,'Non-Color'),nm.inputs['Color']);L.new(nm.outputs['Normal'],b.inputs['Normal'])
 sep=N.new('ShaderNodeSeparateColor');L.new(tex(rough,'Non-Color'),sep.inputs[0]);L.new(sep.outputs[channel],b.inputs['Roughness']);return m
F=fix/'textures';concrete=source_mat('Actual original walkway cast concrete',F/'TEX_URB_Concrete_Cast_001_BaseColor.png',F/'TEX_URB_Concrete_Cast_001_NormalGL.png',F/'TEX_URB_Concrete_Cast_001_Roughness.png','Red',.55);lime=source_mat('Original receiver four-cut limestone',F/'TEX_URB_Curb_Limestone_001_Base.png',F/'TEX_URB_Curb_Limestone_001_NormalGL.png',F/'TEX_URB_Curb_Limestone_001_Roughness.png','Red',.65);seam=source_mat('Original frame bedding concrete',F/'TEX_URB_Concrete_Cast_001_BaseColor.png',F/'TEX_URB_Concrete_Cast_001_NormalGL.png',F/'TEX_URB_Concrete_Cast_001_Roughness.png','Red',.68,(.76,.70,.64));skin=source_mat('Ashdown bounded dry clay crust after floodwater recedes',P/'Ashdown_ClayPhotograph.png',P/'Ashdown_MineralGL.png',P/'Ashdown_ORM.png','Green',1.0)
clay,b=simple('Strict neutral geometry-only clay, NO maps',(.4,.4,.4),.82);b.inputs['Specular IOR Level'].default_value=.27
data=json.loads(native.read_text());assert len(data)==4;receivers=[]
for j,(sub,mat) in enumerate(zip(data[:3],[concrete,lime,seam])):
 orig=np.asarray(sub['p']);og=np.asarray(sub['n']);v=orig[:,[0,2,1]].copy();v[:,1]*=-1;g=og[:,[0,2,1]].copy();g[:,1]*=-1;f=np.asarray(sub['i'],int).reshape(-1,3)[:,[0,2,1]]
 m=bpy.data.meshes.new('Original native receiver source '+str(j));m.from_pydata(v.tolist(),[],f.tolist());m.update();ids=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',ids);uv=np.asarray(sub['uv']);uv[:,1]=1-uv[:,1];m.uv_layers.new(name='Native Godot chart').data.foreach_set('uv',uv[ids].astype('float32').ravel());m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));m.normals_split_custom_set_from_vertices(g.tolist());o=bpy.data.objects.new('Original city planting rim '+str(j),m);sc.collection.objects.link(o);m.materials.append(mat);receivers.append((o,mat))
S={}
for l in ['Near','Far','Distant']:
 f=P/('SM_URB_Ashdown_Sediment_'+l+'.obj');bpy.ops.wm.obj_import(filepath=str(f),forward_axis='NEGATIVE_Z',up_axis='Y',use_split_objects=False,use_split_groups=False);o=bpy.context.selected_objects[0];o.location=(.425,.515,0);o.data.materials.clear();o.data.materials.append(skin);o.hide_render=True;S[l]=o
bpy.context.view_layer.update();raw=S['Near'];points=np.array([raw.matrix_world@v.co for v in raw.data.vertices]);old=np.array([p.vertices[:] for p in raw.data.polygons]);points[points[:,2]>.048,2]=.0675;t=points[old];area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1);m=bpy.data.meshes.new('Perfect planar negative no stored custom normals');m.from_pydata(points.tolist(),[],old[area>1.e-13].tolist());m.update();flat=bpy.data.objects.new('True flat on original local socket',m);sc.collection.objects.link(flat);flat.data.materials.append(clay);flat.hide_render=True;assert not m.has_custom_normals
# Small receiver see-through beyond its own boundary is only study setup. Leave surrounding test ground unlabelled neutral, not a claimed production road.
plinth,bb=simple('Neutral test floor outside two-metre receiving module',(.19,.208,.20),.88);bpy.ops.mesh.primitive_plane_add(size=60,location=(.9,1,-.085));bpy.context.object.data.materials.append(plinth)
sc.world=bpy.data.worlds.new('Neutral cool courtyard diffuse light');sc.world.use_nodes=True;w=sc.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.7,.76,.83,1);w.inputs[1].default_value=.39
def aim(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
li=bpy.data.lights.new('15 degree sun crossing clefts',type='SUN');li.energy=2.2;li.angle=.035;li.color=(1.,.94,.82);sun=bpy.data.objects.new('Source courtyard afternoon',li);sc.collection.objects.link(sun);sun.location=(-2.52,-.83,1.069);aim(sun,(.70,.98,.065))
cd=bpy.data.cameras.new('Actual finite bed camera');cd.clip_start=.012;cam=bpy.data.objects.new('Real source inspection',cd);sc.collection.objects.link(cam);sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=int(os.getenv('ASHDOWN_SAMPLES','54'));sc.cycles.use_denoising=False;sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2;sc.cycles.adaptive_threshold=.018;sc.render.threads_mode='FIXED';sc.render.threads=int(os.getenv('ASHDOWN_THREADS','4'));sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.08
frames=[]
def render(tag,tier,mod,loc,tgt,lens,res):
 for k,o in S.items():o.hide_render=mod=='flat' or k!=tier;o.data.materials[0]=clay if mod=='clay'else skin
 for o,m in receivers:o.data.materials[0]=clay if mod in ['clay','flat']else m
 flat.hide_render=mod!='flat';cam.location=loc;aim(cam,tgt);cd.lens=lens;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=str(out/(tag+'.png'));bpy.ops.render.render(write_still=True);f=Path(sc.render.filepath);frames.append(dict(file=f.name,bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),eye=loc,target=tgt,lens=lens,output_px=res,lod=tier,surface=mod));(out/'registered-native-to-source-frames.json').write_text(json.dumps({'renderer':bpy.app.version_string+' Cycles CPU source study; real original near planting-bay arrays and materials (draw only 3 receiver surfaces), actual new Godot-ready meshes. Not native GPU pixels. Full shape vs truly flat negative uses fresh normals without texture.','receiving_snapshot_bytes':native.stat().st_size,'receiving_snapshot_sha':hashlib.sha256(native.read_bytes()).hexdigest(),'frames':frames},indent=2)+'\n')
for shot in [('01-real-planted-pocket-eye','Near','pbr',(1.43,-.10,1.38),(.70,.985,.069),49,(750,480)),('02-grazing-true-silt','Near','pbr',(.99,.64,.265),(.714,1.13,.063),52,(665,450)),('03-clay-crust','Near','clay',(.91,.91,.218),(.72,1.16,.06),53,(610,390)),('04-true-flat-negative','Near','flat',(.91,.91,.218),(.72,1.16,.06),53,(610,390)),('05-opposite-grade','Far','pbr',(.15,1.64,.47),(.76,1.06,.069),54,(690,450)),('06-distant-player','Distant','pbr',(1.43,-.10,1.38),(.70,.985,.069),49,(750,480))]:render(*shot)
