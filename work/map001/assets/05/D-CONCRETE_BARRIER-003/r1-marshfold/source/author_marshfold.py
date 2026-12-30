"""Marshfold original gently curved decorative plaza furnishing scenery. No real-world structural/protective function or installation design. Exact physical game-art near/far and original shared photogrammetry."""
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

# Smoothly swept quarter-circle ornamental planter surround, fully closed game-art solid. Center is the shared pivot; each adjoining quarter is an exact 90-degree instance.
R=.48
profile=[(-.084,0),(.084,0),(.084,.014),(.082,.024),(.076,.031),(.070,.038),(.067,.058),(.064,.081),(.063,.116),(.062,.151),(.064,.171),(.072,.176),(.077,.182),(.078,.192),(.075,.201),(.068,.207),(.057,.212),(.040,.216),(.020,.219),(0,.220),(-.020,.219),(-.042,.216),(-.058,.211),(-.068,.203),(-.073,.193),(-.072,.183),(-.066,.173),(-.062,.158),(-.061,.118),(-.061,.081),(-.065,.058),(-.072,.038),(-.078,.030),(-.084,.021)]
def sample(u,v):
 H,W=height.shape;xx=(u%1.)*(W-1);yy=(v%1.)*(H-1);ix,iy=int(xx),int(yy);dx,dy=xx-ix,yy-iy
 return float((1-dy)*((1-dx)*height[iy,ix]+dx*height[iy,(ix+1)%W])+dy*((1-dx)*height[(iy+1)%H,ix]+dx*height[(iy+1)%H,(ix+1)%W]))
def ease(x):x=min(max(x,0.),1.);return x*x*(3-2*x)
def compute(k,t,gain):
 d,z=profile[k];ang=t*math.pi/2;u=t*R*math.pi/2/1.4;w=math.sin(math.pi*t)**2
 # One light, localized physical worn outer lip, not replicated geometric flutes.
 nick=math.exp(-((t-.63)/.10)**2-((z-.206)/.020)**2) if d>.04 else 0
 d-=.0030*nick*w;z-=.0040*nick*w
 # Exact photographic height alters physical radial shell or rounded crown. Force identical adjoining terminal planes and base.
 amp=(sample(u+.11,z/1.4+.27)-.6226)*gain*w*ease(z/.06)
 amp=max(-.0018,min(.0018,amp))
 if z>.197:z+=amp
 elif z>.038:d+=math.copysign(amp,d)
 else:amp=0
 rad=R+d;return(rad*math.cos(ang),rad*math.sin(ang),z),amp
def create(tier,n,gain):
 v=[];a=[]
 for j in range(n+1):
  for k in range(len(profile)):
   p,x=compute(k,j/n,gain);v.append(p);a.append(x)
 N=len(profile);f=[]
 for j in range(n):
  for k in range(N):f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 f.extend([tuple(reversed(range(N))),tuple(n*N+i for i in range(N))]);me=bpy.data.meshes.new(tier+' actual source solid');me.from_pydata(v,[],f);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new('Marshfold'+tier,me);sc.collection.objects.link(o);me.materials.append(m);uv=me.uv_layers.new(name='Actual metric curved strip UV0')
 for face in me.polygons:
  ps=[me.vertices[me.loops[i].vertex_index].co for i in face.loop_indices]
  end=all(abs(p[0])<1e-6 for p in ps) or all(abs(p[1])<1e-6 for p in ps)
  face.use_smooth=not end and not all(abs(p[2])<1e-6 for p in ps)
  for i,p in zip(face.loop_indices,ps):
   rho=math.hypot(p.x,p.y)
   if end:uv.data[i].uv=(rho/1.4,p.z/1.4)
   else:
    ang=math.atan2(p.y,p.x);normal_z=abs(face.normal.z)
    uv.data[i].uv=(R*ang/1.4+.11,((rho-R)+.20 if normal_z>.78 else p.z)/1.4+.27)
  # Prevent texture-coordinate degeneracies at physical UV island boundaries.
  q=np.array([uv.data[i].uv[:] for i in face.loop_indices]);A=q[1]-q[0];B=q[2]-q[0]
  if abs(A[0]*B[1]-A[1]*B[0])<=1e-10:
   p=np.array([x[:]for x in ps]);e=p[1]-p[0];e=e/np.linalg.norm(e);axis=np.cross(np.asarray(face.normal),e)
   for i,k in zip(face.loop_indices,np.column_stack(((p-p[0])@e,(p-p[0])@axis))/1.4):uv.data[i].uv=k
 me.uv_layers.new(name='Lightmap UV2');me.uv_layers.active_index=1;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(55),island_margin=.002,area_weight=.2,correct_aspect=True,scale_to_bounds=True);bpy.ops.object.mode_set(mode='OBJECT');me.uv_layers.active_index=0;me.calc_loop_triangles();me.calc_tangents(uvmap=me.uv_layers[0].name)
 return o,{'actual_triangles':len(me.loop_triangles),'actual_height_vertices':int(sum(abs(i)>1e-7 for i in a)),'actual_height_mm_minmax':[float(x*1000)for x in [min(a),max(a)]],'stations':n}
records={}
for t,n,gain in [('Near',38,.015),('Far',16,.006),('PhysicalReliefControl',38,0.)]:
 o,q=create(t,n,gain);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;f=r/'production'/('Marshfold-'+t+'.glb');bpy.ops.export_scene.gltf(filepath=str(f),export_format='GLB',use_selection=True,export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_tangents=True,export_texcoords=True,export_normals=True);q.update({'native_sha256':sha(f),'bytes':f.stat().st_size});records[t]=q
 if t!='Near':o.hide_set(True);o.hide_render=True
f=r/'source/Marshfold-Editable.blend';bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,relative_remap=False);bpy.ops.wm.open_mainfile(filepath=str(f))
for im in bpy.data.images:
 if im.source=='FILE':
  p=Path(bpy.path.abspath(im.filepath));assert p.is_file()and sha(p)==images[p.name]['sha256']and im.packed_file is None;im.reload();assert min(im.size)>0
j={'asset_id':'D-CONCRETE_BARRIER-003','name':'Marshfold Curved Civic Planting Surround','scope':'Static fictional decorative plaza art only; no protection, installation or real-world engineering. Distinct curved closed planar end joined ornamental arc, not straight or fluted.','center_radius_m':R,'quarter_turn_deg':90,'actual_native_tiers':records,'original_material_map_pins':images,'original_height_pin':{'path':'work/map001/assets/03/K-CONCRETE-001/revision/production/textures/TEX_URB_Concrete_Cast_001_HeightSource16.png','git_blob':'b259c3800659a003cabb87d66d884b43ded66223','sha256':sha(hfile),'bytes':hfile.stat().st_size},'native_stock_fixture_center':[.82,.099,-1.0],'native_rotations_deg':[90,180],'actual_editable_reopened':{'sha256':sha(f),'bytes':f.stat().st_size},'source_geometry_stock_reference_only':True}
(r/'production/Marshfold-physical-register.json').write_text(json.dumps(j,indent=2)+'\n');print(records,j['actual_editable_reopened'],flush=True)
