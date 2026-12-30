"""Brackendale R2: local macro crown/flute shoulder geometry correction, exact original donor and registered stock placement. Original source remains preserved. Decorative scenery only."""
from pathlib import Path
import math,sys,hashlib,json,os,bpy,bmesh,numpy as np
from mathutils import Vector
r,native,hfile,g=map(lambda p:Path(p).resolve(),sys.argv[sys.argv.index('--')+1:]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
d=json.loads((g/'source/shared-dependency-register.json').read_text());assert sha(hfile)=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508';b=hfile.read_bytes();assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='b259c3800659a003cabb87d66d884b43ded66223'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.unit_settings.system='METRIC';sc.unit_settings.scale_length=1.
# Four genuine existing photogrammetry PBR sources plus an actual separate 16-bit height used for mesh relief.
source=r/'source/textures';source.mkdir(parents=True,exist_ok=True);m=bpy.data.materials.new('Exact Concrete040 original shared image bodies, local metric phase');m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];images={}
for k in ['BaseColor','Roughness','NormalGL','AO']:
 p=native/'textures'/('TEX_URB_Concrete_Cast_001_'+k+'.png');pin=d['actual_existing_stock_PBR_photographic_texture_pins'][p.name];assert sha(p)==pin['sha256'];dest=source/p.name
 if not dest.exists():os.link(p,dest)
 assert sha(dest)==pin['sha256'];im=bpy.data.images.load(str(dest.resolve()),check_existing=True);im.filepath_raw='//textures/'+dest.name;im.colorspace_settings.name='sRGB'if k=='BaseColor'else'Non-Color';t=nt.nodes.new('ShaderNodeTexImage');t.image=im;t.label='Exact Concrete040 '+k;images[p.name]=pin
 if k=='BaseColor':nt.links.new(t.outputs[0],bs.inputs['Base Color'])
 if k=='Roughness':nt.links.new(t.outputs[0],bs.inputs['Roughness'])
 if k=='NormalGL':nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.65;nt.links.new(t.outputs[0],nm.inputs['Color']);nt.links.new(nm.outputs[0],bs.inputs['Normal'])
hf=bpy.data.images.load(str(hfile),check_existing=True);hf.colorspace_settings.name='Non-Color';pix=np.empty(hf.size[0]*hf.size[1]*4,np.float32);hf.pixels.foreach_get(pix);height=pix.reshape((hf.size[1],hf.size[0],4))[:,:,0].copy();bpy.data.images.remove(hf)
# Cross section top cap and flat pleno plinth. Distinct stepped profile + broad vertically sculpted flutes, no suspended span or feet. Length is exactly 1 m with terminal cap kept planar so modular siblings close.
original_profile=[(-.174,0.),(.174,0.),(.174,.019),(.169,.029),(.157,.037),(.147,.049),(.144,.079),(.132,.098),(.132,.117),(.132,.159),(.132,.203),(.132,.249),(.132,.292),(.132,.334),(.135,.351),(.145,.366),(.145,.388),(.138,.407),(.122,.421),(.093,.432),(.05,.438),(0.,.440),(-.05,.438),(-.093,.432),(-.122,.421),(-.138,.407),(-.145,.388),(-.145,.366),(-.135,.351),(-.132,.334),(-.132,.292),(-.132,.249),(-.132,.203),(-.132,.159),(-.132,.117),(-.132,.098),(-.144,.079),(-.147,.049),(-.157,.037),(-.169,.029),(-.174,.019)]
# New profile samples follow the old polygon exactly at the terminal plane. Only the target shoulder interval receives adaptive subdivisions.
profile=[]
for i,(x,z) in enumerate(original_profile):
 profile.append((x,z));xx,zz=original_profile[(i+1)%len(original_profile)]
 if x*xx>0 and min(z,zz)>=.249 and max(z,zz)<=.432:
  for v in [.50]:profile.append((x+(xx-x)*v,z+(zz-z)*v))
# Monotonic nonovershooting Hermite interpolation of the real original cross-section shoulder bounds, retaining anchors and local form. The top limit and bottom/side datum are not enlarged.
knots=[(.249,.132),(.292,.132),(.334,.132),(.351,.135),(.366,.145),(.388,.145),(.407,.138),(.421,.122),(.432,.093)]
def smooth_shoulder(z):
 X=np.array([k[0]for k in knots]);Y=np.array([k[1]for k in knots]);sl=np.diff(Y)/np.diff(X);d=np.zeros_like(X);d[0]=sl[0];d[-1]=sl[-1]
 for j in range(1,len(X)-1):
  a,b=sl[j-1],sl[j]
  if a*b>0:d[j]=2*a*b/(a+b)
 i=max(0,min(int(np.searchsorted(X,z)-1),len(X)-2));L=X[i+1]-X[i];t=(z-X[i])/L
 return float((2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*L*d[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*L*d[i+1])
def smoother(a):
 a=min(max(a,0.),1.);return a*a*a*(a*(a*6-15)+10)
def sample(u,v):
 H,W=height.shape;xx=(u%1.)*(W-1);yy=(v%1.)*(H-1);ix,iy=int(xx),int(yy);dx,dy=xx-ix,yy-iy;return float((1-dy)*((1-dx)*height[iy,ix]+dx*height[iy,(ix+1)%W])+dy*((1-dx)*height[(iy+1)%H,ix]+dx*height[(iy+1)%H,(ix+1)%W]))
def ease(x):x=min(max(x,0.),1.);return x*x*(3-2*x)
def windows(t,cent,half):
 return ease(1-abs(t-cent)/half)
def vertex(y,ix,gain,with_relief=True):
 x,z=profile[ix];old_z=z;endpoint=ease(min(y,1-y)/.045)
 # Blend the corrected actual macro shoulder to unchanged exact original terminal curves. Lower base, bottom and overall cap height are preserved.
 original_x=x
 if abs(x)>.08 and .249 <= z <=.432:
  changed=math.copysign(smooth_shoulder(z),x)
  x=x+(changed-x)*endpoint
 side=abs(x)>.118
 if side:
  f=max(windows(y,c,.118)for c in [.205,.5,.795]);lower=ease((z-.083)/.045)
  old=ease((.355-z)/.040)
  new=smoother((.377-z)/.078)
  # Same peak 22mm flute depth; change its top transition only, maintain exact terminal and lower side.
  env=lower*(old+(new-old)*endpoint)
  if .083<=z<=.377:x-=math.copysign(.022*f*env,x)
 c=math.exp(-((y-.296)/.068)**2-((z-.398)/.024)**2);c2=math.exp(-((y-.724)/.051)**2-((z-.359)/.018)**2)
 if x>.08:z-=.009*c*endpoint;x-=.0018*c*endpoint
 if x<-.08:x+=.0068*c2*endpoint;z-=.0025*c2*endpoint
 zmask=ease((z-.018)/.052);delta=0.
 if with_relief:
  if abs(original_x)>.08 and .292<=old_z<=.432:
   # Gradual side-to-crown map and normal-vector transition through actual curved physical shoulder.
   # This does not replace the genuine material or turn it into a normal-only treatment.
   sign=math.copysign(1.,original_x);top=smoother((old_z-.382)/.042)
   a=(sample(y/1.4,z/1.4)-.6226)*gain*endpoint*zmask
   b=(sample(x/1.4,y/1.4)-.6226)*gain*endpoint*zmask
   v=max(-.0042,min(.0032,a*(1-top)+b*top))
   z0=max(.249,old_z-.0001);z1=min(.432,old_z+.0001);slope=(smooth_shoulder(z1)-smooth_shoulder(z0))/max(z1-z0,.000001)
   nx=1./math.sqrt(1+slope*slope);nz=-slope*nx
   # Correct source-height direction in the macro transition. At the plateau and unaffected crown this reduces to the original side or top direction.
   w=smoother((old_z-.327)/.045)
   dx=(1-w)+w*nx;dz=w*nz
   if old_z>.418:
    k=smoother((old_z-.418)/.014);dx*=1-k;dz=dz*(1-k)+k
   L=max(math.hypot(dx,dz),1.e-7);x+=sign*v*dx/L;z+=v*dz/L;delta=v
  elif side and z<.407:
   v=(sample(y/1.4,z/1.4)-.6226)*gain*endpoint*zmask;v=max(-.0042,min(.0032,v));x+=math.copysign(v,x);delta=v
  elif z>.407:
   v=(sample(x/1.4,y/1.4)-.6226)*gain*endpoint*zmask;v=max(-.0042,min(.0032,v));z+=v;delta=v
 return (x,y,z),delta
def create(tier,n,gain,with_relief=True):
 pts=[];deltas=[]
 for j in range(n+1):
  for k in range(len(profile)):
   a,v=vertex(j/n,k,gain,with_relief);pts.append(a);deltas.append(v)
 w=len(profile);f=[]
 for j in range(n):
  for k in range(w):f.append((j*w+k,j*w+(k+1)%w,(j+1)*w+(k+1)%w,(j+1)*w+k))
 f.extend([tuple(reversed(range(w))),tuple(n*w+i for i in range(w))])
 me=bpy.data.meshes.new(tier+' actual single closed solid');me.from_pydata(pts,[],f);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new('Brackendale'+tier,me);sc.collection.objects.link(o);me.materials.append(m)
 uv=me.uv_layers.new(name='Local metric UV0')
 for face in me.polygons:
  idx=max(range(3),key=lambda j:abs(face.normal[j]));q=[i for i in range(3)if i!=idx];face.use_smooth=abs(face.normal.y)<.98
  for i in face.loop_indices:
   v=me.vertices[me.loops[i].vertex_index].co
   # Stable wall projected metric axes at actual sides. End caps have no material-derived geometry relief.
   uv.data[i].uv=(v[q[0]]/1.4,v[q[1]]/1.4)
 me.uv_layers.new(name='Lightmap UV2');me.uv_layers.active_index=1;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(55),island_margin=.002,area_weight=.2,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');me.uv_layers.active_index=0;me.calc_loop_triangles();me.calc_tangents(uvmap=me.uv_layers[0].name)
 o.hide_render=False
 return o,{'actual_triangles':len(me.loop_triangles),'source_height_displacement_mm_minmax':[float(x*1000)for x in [min(deltas),max(deltas)]],'actual_height_nonzero_vertices':int(sum(abs(x)>1.e-7 for x in deltas)),'sample_grid_segments':n,'height_gain_m_per_normalized_unit':gain}
records={}
for t,n,gain in [('Near',72,.030),('Far',28,.011)]:
 o,q=create(t,n,gain,t!='PhysicalReliefControl');bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;f=r/'production'/('Brackendale-'+t+'.glb');bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True);q.update({'native_sha256':sha(f),'bytes':f.stat().st_size});records[t]=q
 if t!='Near':o.hide_set(True);o.hide_render=True
f=r/'source/Brackendale-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(f))
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file()and sha(p)==images[p.name]['sha256']and im.packed_file is None;im.reload();assert min(im.size)>0
j={'asset_id':'D-CONCRETE_BARRIER-002','name':'Brackendale R2 corrected crown','local_meter_dims':[.348,.44,1.0],'actual_game_geometry_only':True,'actual_native_tiers':records,'original_material_map_pins':images,'original_height_pin':{'path':'work/map001/assets/03/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_HeightSource16.png','git_blob':'b259c3800659a003cabb87d66d884b43ded66223','sha256':sha(hfile),'bytes':hfile.stat().st_size,'actual_blender_height_pixels_minmax':[float(height.min()),float(height.max())]},'native_placement_first':{'x':.52,'y':.099,'z':0.},'actual_world_repeat_module':1.0,'actual_editable_reopened':{'sha256':sha(f),'bytes':f.stat().st_size},'source_geometry_stock_reference_only':True,'exact_previous_macro_control_referenced':'R1 PhysicalReliefControl GLB ce08565b8511b33fb29f9a28d698a98c5c221c1088ed7f44c8c53a5aa959bbc2','scope':'Adaptive macro crown and flute transition only, exact original material and stock receiver; unchanged original source preserved externally. Retain exact existing R1 zero-height macro control as separate original archive; R2 ships only two unique positive LODs.','prior_R1_author_source_sha256':'be2abea80ae9bbf311e4ecef0b01a03f78598f6559829ab3f72070f8140ec121'}
(r/'production/Brackendale-physical-register.json').write_text(json.dumps(j,indent=2)+'\n');print(j['actual_native_tiers'],j['actual_editable_reopened'],flush=True)
