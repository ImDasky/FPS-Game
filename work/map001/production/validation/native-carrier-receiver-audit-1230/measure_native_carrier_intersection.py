"""Read exact canonical receiving scenes; quantify true actual mesh contact in the already authored fixture, not render, change geometry, add visible carrier, or claim whole map."""
from pathlib import Path
import os,tempfile,shutil,subprocess,json,hashlib
import numpy as np
from scipy.stats import qmc
r=Path(__file__).resolve().parent;a=r.parent
proof=json.loads((r/'pinned-native-scenes-source.json').read_text())
with tempfile.TemporaryDirectory(prefix='actual-material-receiver-carrier-qa-')as td:
 root=Path(td);os.environ['MPLCONFIGDIR']=str(root/'numeric-mpl-conf');from matplotlib.tri import Triangulation,LinearTriInterpolator
 env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}}
 for f in proof['files']:
  b=f['inline_utf8'].encode() if 'inline_utf8'in f else (a/f['local_relative']).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['git_blob'];p=root/f['repository_path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 shutil.copyfile(r/'export_actual_receiving_scene.gd',root/'export.gd');(root/'project.godot').write_text('[application]\nconfig/name="Map001 exact actual carrier QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=140)
 for _ in range(2):
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-4000:]
 g=go(['--quit-after','180','-s','res://export.gd']);log=g.stdout+g.stderr;print(log,flush=True);(r/'native-export.log').write_text(log);assert g.returncode==0 and 'ERROR:' not in log and (root/'native-receiver-geometry.json').exists(),log
 native=json.loads((root/'native-receiver-geometry.json').read_text());meshes={}
 for path,q in native['unique_mesh_resources'].items():
  key=q['file_key'];vb=(root/('mesh-'+key+'.verts')).read_bytes();ib=(root/('mesh-'+key+'.faces')).read_bytes()
  v=np.frombuffer(vb,dtype='<f4').reshape(-1,3).astype('float64');f=np.frombuffer(ib,dtype='<i4').reshape(-1,3).copy();assert len(v)==q['vertices'] and f.size==q['indices']
  meshes[path]=(v,f);q.update({'native_vertex_bytes_sha256':hashlib.sha256(vb).hexdigest(),'native_index_bytes_sha256':hashlib.sha256(ib).hexdigest()})
 scene=native['scenes']['kit'];assert len(scene['meshes'])==80 and len(scene['colliders'])==2 and not scene['other_visuals']
 # Original receiver has 80 Near/Far visual mesh instances only, no plane carrier; numerically identify actual visible-source world height surfaces.
 real={'floor':{'Near':[],'Far':[]},'wall':{'Near':[],'Far':[]}}
 for q in scene['meshes']:
  name=q['node'];typ='floor'if name.startswith('Floor')else 'wall';tier='Near'if name.endswith('Near')else'Far'
  assert name.startswith(('Floor','Wall'))and q['mesh_class']=='ArrayMesh'and q['visible_tree']
  v,f=meshes[q['mesh_path']];f=f.copy();t=q['transform'];world=(v@np.array(t['basis_columns'])+np.array(t['origin']))*1000
  axes=(0,2)if typ=='floor'else(0,1);height_axis=1 if typ=='floor'else 2
  uv=world[:,axes];h=world[:,height_axis];a2=uv[f[:,1]]-uv[f[:,0]];b2=uv[f[:,2]]-uv[f[:,0]];cross=a2[:,0]*b2[:,1]-a2[:,1]*b2[:,0];assert np.min(abs(cross))>0
  f[cross<0]=f[cross<0][:,[0,2,1]]
  t=Triangulation(uv[:,0],uv[:,1],triangles=f);interp=LinearTriInterpolator(t,h)
  real[typ][tier].append((uv.min(0),uv.max(0),interp,q['node']))
 def surface(typ,tier,x,u):
  x,u=np.broadcast_arrays(x,u);out=np.full(x.shape,np.nan)
  for lo,hi,f,n in real[typ][tier]:
   m=(x>=lo[0]-1e-5)&(x<=hi[0]+1e-5)&(u>=lo[1]-1e-5)&(u<=hi[1]+1e-5)&np.isnan(out)
   if not np.any(m):continue
   a=f(x[m],u[m]);data=np.ma.filled(a,np.nan);out[m]=data
  assert np.all(np.isfinite(out)),(typ,tier,np.count_nonzero(~np.isfinite(out)),x[~np.isfinite(out)][:3],u[~np.isfinite(out)][:3])
  return out
 def stats(x):
  x=np.asarray(x);return {'min':float(x.min()),'p05':float(np.quantile(x,.05)),'median':float(np.median(x)),'p95':float(np.quantile(x,.95)),'max':float(x.max())}
 # True native indexed wall/floor geometry contact root at each cross-section.
 x=(np.arange(4096)+.5)/4096*4204.6318
 contacts=[]
 for wt in ['Near','Far']:
  for ft in ['Near','Far']:
   lower=np.full(x.shape,-14.95);upper=np.full(x.shape,49.95)
   def residual(z):
    y=surface('floor',ft,x,z)
    return z-surface('wall',wt,x,y),y
   a0,_=residual(lower);a1,_=residual(upper);assert np.all(a0<0)and np.all(a1>0)
   for _ in range(30):
    mid=(lower+upper)*.5;v,_=residual(mid);lower=np.where(v<0,mid,lower);upper=np.where(v>=0,mid,upper)
   zz=(lower+upper)*.5;g,yy=residual(zz);assert max(abs(g))<1e-4
   contacts.append({'wall_tier':wt,'floor_tier':ft,'sampled_x_cross_sections':len(x),'positive_physical_contact_root_count':int(np.count_nonzero(abs(g)<1e-4)),'world_wall_floor_root_y_mm':stats(yy),'world_wall_floor_root_z_mm':stats(zz),'max_root_residual_mm':float(max(abs(g))),'distance_root_from_nominal_floor_front_edge_minus15mm':stats(zz+15),'root_height_above_nominal_wall_bottom_minus6mm':stats(yy+6),'bracket_start_residual_mm':stats(a0),'bracket_end_residual_mm':stats(a1)})
 # Measure genuine native visible relief points inside the actual existing nominal collision boxes. Those boxes are not visual mesh nodes.
 boxes={q['node']:q for q in scene['colliders']};overlap=[]
 for typ in ['floor','wall']:
  box=next(q for name,q in boxes.items()if ('Floor' if typ=='floor'else'Wall')in name)
  assert box['shape_class']=='BoxShape3D'and not box['disabled']and not box['is_visible_geometry']
  tr=box['transform'];basis=np.array(tr['basis_columns']);origin=np.array(tr['origin'])*1000;half=np.array(box['box_size'])*500
  for tier in ['Near','Far']:
   pts=qmc.Sobol(d=2,scramble=True,seed=8309).random_base2(15);xx=.01+pts[:,0]*(4520-.02 if typ=='floor' else 4204.6318-.02)
   uu=-14.99+pts[:,1]*(2260-.02)if typ=='floor'else -5.99+pts[:,1]*(2102.3159-.02)
   hh=surface(typ,tier,xx,uu)
   world=np.column_stack([xx,hh,uu])if typ=='floor'else np.column_stack([xx,uu,hh])
   local=(world-origin)@np.linalg.inv(basis)
   inside=np.all(abs(local)<half,axis=1)
   overlap.append({'type':typ,'tier':tier,'points':len(xx),'inside_actual_nominal_collision_box':int(np.count_nonzero(inside)),'inside_fraction':float(np.mean(inside)),'actual_normal_relief_height_mm':stats(hh),'collider_is_visible_mesh':False})
 classification={}
 for key,s in native['scenes'].items():
  classes={}
  for q in s['meshes']:classes[q['mesh_class']]=classes.get(q['mesh_class'],0)+1
  classification[key]={'mesh_classes':classes,'collision_shapes':len(s['colliders']),'other_visual_instances':len(s['other_visuals']),'actual_additional_visible_carrier_alongside_relief':any(q['mesh_class']!='ArrayMesh'for q in s['meshes']) and 'ArrayMesh'in classes}
 assert all(not q['actual_additional_visible_carrier_alongside_relief']for q in classification.values())
 rep={'source_commit':proof['commit'],'native':native,'scene_classification':classification,'sampled_actual_junction_contact':contacts,'actual_collision_volume_overlap_not_visual_occlusion':overlap,'scope':'CPU true native mesh intersection/contact at actual installed fixture placement, not complete continuous coverage or GPU shadow/leak/visual validation. Additional visible carrier absent from these exact audited scenes only; not whole playable map. Separate flat optical coupons deliberately have no relief sibling.'}
 known={f['repository_path']for f in proof['files']if f['repository_path'].endswith('.obj')}
 assert len(known)==40 and set(native['unique_mesh_resources'])=={'res://'+x for x in known}
 for key,scene in native['scenes'].items():
  assert all(q['material'] for q in scene['meshes'])
  actual=all(q['mesh_path'].removeprefix('res://') in known for q in scene['meshes']if q['mesh_class']=='ArrayMesh');assert actual
  classification[key]['every_native_relief_mesh_is_known_exact_canonical_source']=actual
 rep['exact_relief_source_identity_check']={'actual_unique_mesh_resources':len(known),'all_40_exact_matching_source_mesh_paths':True,'coupon_material_bindings_nonnull':True,'canonical_source_count':len(proof['files']),'canonical_source_bytes':sum(x['bytes']for x in proof['files']),'clean_native_log_no_error':True}
 (r/'actual-carrier-contact-proof.json').write_text(json.dumps(rep,separators=(',',':'))+'\n')
 print('contact roots',[(q['wall_tier'],q['floor_tier'],q['positive_physical_contact_root_count'],q['max_root_residual_mm'])for q in contacts],flush=True)
 print('actual nominal nonrendered collider overlap',[(q['type'],q['tier'],q['inside_fraction'])for q in overlap],flush=True)
 print('scene classification',classification,flush=True)
