"""True localized Cycles rendering of R2 additive lens; same original context/camera/source as R1. Final composite uses immutable R1 full-camera still, with this genuine small path-traced region. No generated glint, no claimed Godot frame. R3 reconstructs a true closed ray-traced dielectric interface rather than Lambert-shading a duplicate of the rock."""
from pathlib import Path
import sys,os,json,importlib.util,math
import numpy as np,bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args=sys.argv[sys.argv.index('--')+1:];r1,root,tex,enamel,output=map(lambda v:Path(v).resolve(),args[:5]);modes=args[5:] or ['eye','grazing']
os.environ['RILL_BUILD_ONLY']='1';sys.argv=['blender','--',str(root),str(tex),str(enamel),str(output),'noop']
spec=importlib.util.spec_from_file_location('rill_source',r1);B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
scene=B.scene;D=json.loads((Path(os.environ['RILL_LENS_ARCHIVE'])).read_text());X=np.array(D['base_rows']);N=np.array(D['peak_normals']);F=np.array(D['faces'])[:,::-1];O=np.array(B.j['origin'])
def pos(ph):
 fill=.045+.955*B.smooth(.395,.646,ph)*(1-B.smooth(.705,.843,ph));front=-.145+.175*B.smooth(.010,.220,ph)+.605*B.smooth(.170,.575,ph)+.063*B.smooth(.535,.65,ph)+.495*B.smooth(.628,.847,ph)
 f,q=X[:,8:10].T;pu=np.exp(-((f-front)/np.where(f>front,.048,.102))**2);par=.0008*np.maximum(0,1-((q-.13*np.sin(5.3*f-.4))/(.19+.12*pu))**2)**1.45*pu*B.smooth(.015,.14,ph)*(1-B.smooth(.86,.99,ph))
 z=X[:,:3]+O+X[:,3:6]*(X[:,10]*fill+par)[:,None];normal=(1-fill)*X[:,3:6]+fill*N;normal/=np.linalg.norm(normal,axis=1)[:,None];drift=(normal-X[:,3:6])*(X[:,10]*fill*.25)[:,None]
 uvs=X[:,6:8]+np.c_[drift[:,0],np.where(abs(X[:,4])>=abs(X[:,5]),drift[:,2],-drift[:,1])]/1.4;uvs[:,1]=1-uvs[:,1]
 return np.c_[z[:,0],-z[:,2],z[:,1]],np.c_[normal[:,0],-normal[:,2],normal[:,1]],uvs,B.smooth(.08,.60,fill),fill
p,n,u,alpha,fill=pos(.68);me=bpy.data.meshes.new('True retained lip cap');me.from_pydata(p.tolist(),[],F.tolist());me.update()
ob=bpy.data.objects.new('Rillwell physically registered lip lens',me);bpy.context.collection.objects.link(ob);ob.visible_shadow=False;L=me.uv_layers.new(name='Registered transmitted stone');idx=np.array([z.vertex_index for z in me.loops])
lm,bs=B.mat('Water cap, physically built surface and local mineral transmission');nt=lm.node_tree;tx=nt.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(tex/'TEX_URB_Concrete_Cast_001_BaseColor.png'),check_existing=True);tx.image.colorspace_settings.name='sRGB'
vt=nt.nodes.new('ShaderNodeVectorMath');vt.operation='SCALE';nt.links.new(tx.outputs['Color'],vt.inputs[0]);vt.inputs['Scale'].default_value=.72;bs.inputs['Base Color'].default_value=(1.,1.,1.,1.);bs.inputs['Transmission Weight'].default_value=1.;bs.inputs['Roughness'].default_value=.032;bs.inputs['IOR'].default_value=1.333;bs.inputs['Specular IOR Level'].default_value=.5;me.materials.append(lm)
for t in me.polygons:t.use_smooth=True
W,H=816,480;scene.render.resolution_x=W;scene.render.resolution_y=H;scene.render.use_persistent_data=False;scene.render.use_border=True;scene.render.use_crop_to_border=True
scene.cycles.samples=96;scene.cycles.use_denoising=False;scene.cycles.seed=148
rr=[]
for mode in modes:
 view=mode.split('_')[0];ph=float(mode.split('_')[1])if '_'in mode else .68;B.pose(view);B.wet.hide_render=False;B.setphase(ph)
 p,n,u,alpha,fill=pos(ph);me.vertices.foreach_set('co',p.astype('f').ravel());me.normals_split_custom_set_from_vertices(n.tolist());me.uv_layers.get('Registered transmitted stone').data.foreach_set('uv',u[idx].astype('f').ravel());bs.inputs['Alpha'].default_value=alpha;me.update();bpy.context.view_layer.update()
 pr=np.array([[a.x,a.y]for pt in p for a in [world_to_camera_view(scene,B.cam,Vector(pt))]])
 lo=np.maximum([0,0],np.floor(pr.min(axis=0)*[W,H]).astype(int)-14);hi=np.minimum([W,H],np.ceil(pr.max(axis=0)*[W,H]).astype(int)+14)
 lo=[int(i) for i in lo];hi=[int(i)for i in hi];assert 12<hi[0]-lo[0]<200 and 12<hi[1]-lo[1]<210,(lo,hi)
 scene.render.border_min_x=lo[0]/W;scene.render.border_min_y=lo[1]/H;scene.render.border_max_x=hi[0]/W;scene.render.border_max_y=hi[1]/H
 file=output/(mode+'-registered-lens.png');scene.render.filepath=str(file);bpy.ops.render.render(write_still=True)
 rr.append({'name':mode,'phase':ph,'fill_fraction':fill,'source_camera':B.views[view],'full_camera_px':[W,H],'crop_xyxy_bottom_origin':lo+hi,'physical_new_patch':file.name,'spp':96})
 (output/'lip-render-provenance.json').write_text(json.dumps({'renderer':'Blender Cycles CPU; neutral original sky and sun, actual R2 closed cap preserved, pure IOR=1.333 dielectric path tracing on original mineral surface; no painted or auto-inserted glint. Native shader instead uses a bounded single already-lit background sample, so GPU parity is unverified. Renderer source approximation, not Godot viewport. Region path-traced at same native project coordinates as authentic earlier R1 frame.','shots':rr},indent=2)+'\n')
