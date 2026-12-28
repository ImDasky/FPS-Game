"""Render actual Godot-serialized source arrays and authored optical controls; no simulated game or unrelated reference imagery."""
import bpy,numpy as np,json,sys,math,hashlib
from pathlib import Path
from mathutils import Vector
host,eff,out=[Path(s).resolve() for s in sys.argv[sys.argv.index('--')+1:][:3]];out.mkdir(exist_ok=True,parents=True);proof=json.loads((host/'native-retained-rain.json').read_text());assert not proof['errors'];bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=3;sc.cycles.samples=52;sc.cycles.use_denoising=False;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.024;sc.cycles.seed=2953;sc.cycles.max_bounces=4;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB';sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX'
sc.world=bpy.data.worlds.new('Fixed ambient and camera background');sc.world.use_nodes=True;ns=sc.world.node_tree.nodes;ls=sc.world.node_tree.links;world=ns.get('Background');world.inputs[0].default_value=(.52,.58,.65,1);world.inputs[1].default_value=.27;bkg=ns.new('ShaderNodeBackground');bkg.inputs[0].default_value=(.035,.044,.050,1);mix=ns.new('ShaderNodeMixShader');lp=ns.new('ShaderNodeLightPath');ls.new(lp.outputs['Is Camera Ray'],mix.inputs[0]);ls.new(world.outputs[0],mix.inputs[1]);ls.new(bkg.outputs[0],mix.inputs[2]);ls.new(mix.outputs[0],ns.get('World Output').inputs[0])
def simple(name,col,rough):
 m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;return m
cut=simple('True measured verification cut',(.095,.093,.089),.88);clay=simple('Same solid clay, no normal or textures',(.35,.35,.35),.78)
def make(name,wet):
 m=simple(name,(.3,.3,.3),.75);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Metallic'].default_value=0;b.inputs['Specular IOR Level'].default_value=.50
 def tex(f,cs):
  q=n.new('ShaderNodeTexImage');q.image=bpy.data.images.load(str(f),check_existing=True);q.image.colorspace_settings.name=cs;q.interpolation='Linear';return q.outputs[0]
 T=host/'textures';D=host/'Map001/Materials/K-ASPHALT-002';l.new(tex(eff/'WetColor.png' if wet else T/'TEX_URB_Asphalt_Dry_001_BaseColor.png','sRGB'),b.inputs['Base Color'])
 if wet:
  opt=n.new('ShaderNodeSeparateColor');l.new(tex(eff/'WetOptics.png','Non-Color'),opt.inputs[0]);l.new(opt.outputs['Red'],b.inputs['Roughness']);scale=n.new('ShaderNodeMath');scale.operation='MULTIPLY_ADD';scale.inputs[1].default_value=.25;scale.inputs[2].default_value=1.30;l.new(opt.outputs['Green'],scale.inputs[0]);l.new(scale.outputs[0],b.inputs['IOR'])
 else:l.new(tex(T/'TEX_URB_Asphalt_Dry_001_Roughness.png','Non-Color'),b.inputs['Roughness']);b.inputs['IOR'].default_value=1.5
 # Actual project uses the global orientation of the scanned chart on this horizontal witness, no double-accounting for displaced slope.
 nm=n.new('ShaderNodeNormalMap');nm.space='OBJECT';l.new(tex(D/'Serein_WetOpticalGL.png' if wet else T/'TEX_URB_Asphalt_Dry_001_NormalGL.png','Non-Color'),nm.inputs['Color']);l.new(nm.outputs['Normal'],b.inputs['Normal']);return m
mats={'WetNear':make('Actual after-rain condition',True),'ExposedBed':make('Actual retained exposed bed, no rainfall',False)}
def convert(d):return np.column_stack([d[:,0],-d[:,2],d[:,1]])
mesh={};nerr=[]
for tag in mats:
 for sid in range(2):
  st=host/'captures'/(tag+'-'+str(sid));read=lambda s,dt,k:np.fromfile(str(st)+'-'+s,dtype=dt).reshape(-1,k)
  v=convert(read('xyz.f32','<f4',3));u=read('uv.f32','<f4',2).copy();u[:,1]=1-u[:,1];n=convert(read('norm.f32','<f4',3));n/=np.maximum(1e-5,np.linalg.norm(n,axis=1)[:,None]);ix=read('tri.i32','<i4',3).copy();fn=np.cross(v[ix[:,1]]-v[ix[:,0]],v[ix[:,2]]-v[ix[:,0]]);rev=np.einsum('ij,ij->i',fn,n[ix].mean(1))<0;ix[rev]=ix[rev][:,::-1];ff=ix.ravel();m=bpy.data.meshes.new(tag+'-'+str(sid));m.from_pydata(v.tolist(),[],ix.tolist());m.update();m.polygons.foreach_set('use_smooth',np.ones(len(ix),'?'));ly=m.uv_layers.new(name='RegisteredUV');ly.data.foreach_set('uv',u[ff].ravel());m.normals_split_custom_set(n[ff].tolist());m.update()
  nm=np.empty(len(ff)*3,'f');m.corner_normals.foreach_get('vector',nm);err=np.linalg.norm(nm.reshape(-1,3)-n[ff],axis=1);assert np.percentile(err,99)<.004 and err.max()<.023
  m.materials.append(cut if sid else mats[tag]);ob=bpy.data.objects.new(m.name,m);sc.collection.objects.link(ob);mesh[tag,sid]=ob;nerr.append({'tag':tag,'surface':sid,'tris':len(ix),'max_normal_transfer_delta':float(err.max())})
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(n,pos,target,power,a,b,color):
 d=bpy.data.lights.new(n,'AREA');d.shape='RECTANGLE';d.size=a;d.size_y=b;d.energy=power;d.color=color;o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);o.location=pos;point(o,target);return o
key=area('Actual broad north studio window',(.29,-.96,.49),(.19,-.24,0),27,.69,.50,(.84,.91,1.));fill=area('low broad fill',(-.53,.45,.81),(.22,-.20,0),17,.86,.73,(1.,.88,.73));rim=area('narrow left worklight',(-.57,-.38,.22),(.23,-.21,0),12,.31,.095,(1.,.88,.72))
cd=bpy.data.cameras.new('Registered camera');cam=bpy.data.objects.new('Registered camera',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.clip_start=.002;cd.clip_end=8;cd.sensor_width=36
def shots(i,k,close,gray):
 for (tag,side),ob in mesh.items():ob.hide_render=(tag!=k);ob.data.materials[0]=clay if gray else cut if side else mats[tag]
 if close:
  aim=(.165,-.277,0.);pos=(.114,-.032,.084);cd.lens=51;sc.render.resolution_x=790;sc.render.resolution_y=514
 else:
  aim=(.218,-.205,0.);pos=(.19,.386,.342);cd.lens=47;sc.render.resolution_x=848;sc.render.resolution_y=530
 if gray:
  key.data.energy=6;fill.data.energy=2;rim.data.energy=16;world.inputs[1].default_value=.14
 else:key.data.energy=27;fill.data.energy=17;rim.data.energy=12;world.inputs[1].default_value=.27
 cam.location=pos;point(cam,aim);dest=out/(i+'.png');sc.render.filepath=str(dest);bpy.ops.render.render(write_still=True);return {'name':dest.name,'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'actual_native_mesh':k,'solid_clay_no_textures_or_normal_map':gray,'view':{'camera':list(pos),'target':list(aim),'lens_mm':cd.lens}}
frames=[]
for params in [('01-after-rain','WetNear',False,False),('02-exposed-road-identical-view','ExposedBed',False,False),('03-wet-bottom-of-course','WetNear',True,False),('04-dry-bottom-of-course','ExposedBed',True,False),('05-wet-geometry-only','WetNear',True,True),('06-bed-geometry-only','ExposedBed',True,True)]:
 frames.append(shots(*params));(out/'actual-matched-frames.json').write_text(json.dumps({'renderer':bpy.app.version_string+' Cycles CPU, headless geometry reopened first. No native Godot GPU evidence.','optical_scope':'Actual shared scan maps, authored normal/roughness/pigment/approximate dielectric, real wet and unfilled meshes, physically registered. AO response in this studio is from real geometry transport, not a simulation of game SSAO.','native_transferred_meshes':nerr,'frames':frames},indent=2)+'\n');print(frames[-1]['name'],flush=True)
