"""Actual imported native indexed face source/profile and clearance QA. No plotting, render, mesh generation/edits or actual physical survey."""
from pathlib import Path
import os,tempfile,shutil,subprocess,json,hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
from scipy.signal import find_peaks
from scipy.stats import qmc
r=Path(__file__).resolve().parent;a=r.parent
receipt=json.loads((r/'pinned-source-reference.json').read_text());asset=receipt['asset'];original=a/asset['local_dir'];proof={}
for f in receipt['source_calibration_and_prior_probe_references']:
 b=(a/'narrow-seam-r1/evidence'/Path(f['path']).name).read_bytes();assert hashlib.sha256(b).hexdigest()==f['sha256'];proof[Path(f['path']).stem]=json.loads(b)
cal=proof['true-physical-material'];W=cal['dimensions_m'][0]*1000;C=W/2
lo,hi=cal['signed_height_mm_range'];scale=cal['geometry_calibration_mm_per_unit'];zero=cal['zero_source_quantile']
for f in asset['canonical_files']:
 b=(original/Path(f['path']).name).read_bytes()
 assert hashlib.sha256(b).hexdigest()==f['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['git_blob']
sig=np.asarray(Image.open(original/'TEX_Tavernell_SignedHeight16.png'),dtype=np.float64)
assert sig.shape==(2048,2048)and sig.min()==0 and sig.max()==65535
height=lo+(hi-lo)*sig/65535
raw=np.asarray(Image.open(original/'TEX_Tavernell_SourceHeight16.png'),dtype=np.float32)/65535.
recon=(gaussian_filter(raw,1.10,mode='wrap')-zero)*scale
quant_error=float(np.max(np.abs(height-recon)));assert quant_error<.00043,quant_error
def source(x,z):
 x,z=np.broadcast_arrays(x,z);return map_coordinates(height,[(z.ravel()%W)*2048/W-.5,(x.ravel()%W)*2048/W-.5],order=1,mode='grid-wrap').reshape(x.shape)
def stat(x):
 x=np.asarray(x);q=abs(x)
 return {'n':int(x.size),'signed_mean_mm':float(np.mean(x)),'rms_mm':float(np.sqrt(np.mean(x*x))),'p50_abs_mm':float(np.quantile(q,.5)),'p95_abs_mm':float(np.quantile(q,.95)),'p99_abs_mm':float(np.quantile(q,.99)),'max_abs_mm':float(np.max(q)),'fraction_gt_1mm':float(np.mean(q>1)),'fraction_gt_2mm':float(np.mean(q>2))}
def vstat(x):
 x=np.asarray(x);return {'n':int(x.size),'min':float(x.min()),'p05':float(np.quantile(x,.05)),'median':float(np.median(x)),'p95':float(np.quantile(x,.95)),'max':float(x.max()),'mean':float(np.mean(x))}
with tempfile.TemporaryDirectory(prefix='tavernell-native-joint-lod-qa-') as td:
 root=Path(td);dest=root/'Tavernell';dest.mkdir();env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}};os.environ['MPLCONFIGDIR']=str(root/'numeric-mpl-config')
 from matplotlib.tri import Triangulation,LinearTriInterpolator
 for f in asset['canonical_files']:shutil.copyfile(original/Path(f['path']).name,dest/Path(f['path']).name)
 shutil.copyfile(r/'export_actual_joint_arrays.gd',root/'export.gd')
 (root/'project.godot').write_text('[application]\nconfig/name="Tavernell exact native cast joint numeric QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=140)
 for _ in range(2):
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
 g=go(['--quit-after','180','-s','res://export.gd']);log=g.stdout+g.stderr;print(log,flush=True);(r/'native-export.log').write_text(log);assert g.returncode==0 and (root/'actual-native-joints.json').exists(),log
 native=json.loads((root/'actual-native-joints.json').read_text());meshes={};interp={}
 for q in native['meshes']:
  n=q['node'];vb=(root/(n+'.positions.bin')).read_bytes();ib=(root/(n+'.indices.bin')).read_bytes()
  v=np.frombuffer(vb,dtype='<f4').reshape(-1,3).astype('float64')*1000;f=np.frombuffer(ib,dtype='<i4').reshape(-1,3).copy()
  assert len(v)==q['vertex_count'] and f.size==q['index_count'];a2=v[f[:,1],:][:,[0,2]]-v[f[:,0],:][:,[0,2]];b2=v[f[:,2],:][:,[0,2]]-v[f[:,0],:][:,[0,2]];cross=a2[:,0]*b2[:,1]-a2[:,1]*b2[:,0];assert np.min(abs(cross))>0
  neg=cross<0;f[neg]=f[neg][:,[0,2,1]]
  q.update({'positions_native_byte_sha256':hashlib.sha256(vb).hexdigest(),'indices_native_byte_sha256':hashlib.sha256(ib).hexdigest(),'triangle_count':len(f),'native_y_range_mm':[float(v[:,1].min()),float(v[:,1].max())]})
  meshes[n]=v;interp[n]=LinearTriInterpolator(Triangulation(v[:,0],v[:,2],triangles=f),v[:,1])
 def sample_cell(cell,tier,x,z):
  v=interp[f'Tile{cell[0]}{cell[1]}{tier}'](x,z);assert not np.any(np.ma.getmaskarray(v)),(cell,tier);return np.asarray(v)
 def samples(tier,x,z):
  x=np.asarray(x);z=np.asarray(z);x,z=np.broadcast_arrays(x,z);x=np.clip(x%W,0.0001,W-.0001);z=np.clip(z%W,.0001,W-.0001);result=np.zeros(x.shape)
  for i in range(2):
   for j in range(2):
    sel=(x>=i*C)&(x<(i+1)*C)&(z>=j*C)&(z<(j+1)*C)
    if np.any(sel):result[sel]=sample_cell((i,j),tier,x[sel],z[sel])
  return result
 full={k:[]for k in ['x','z','source','near','far']}
 for i in range(2):
  for j in range(2):
   points=qmc.Sobol(d=2,scramble=True,seed=99107+i*10+j).random_base2(14)*C+np.array([i,j])*C;x,z=points.T
   for k,v in [('x',x),('z',z),('source',source(x,z)),('near',sample_cell((i,j),'Near',x,z)),('far',sample_cell((i,j),'Far',x,z))]:full[k].append(v)
 ss={k:np.concatenate(v)for k,v in full.items()};x,z,s,n,f=[ss[k]for k in ['x','z','source','near','far']];allregions={'full_period':np.ones(s.shape,dtype=bool),'calibrated_panel_x_ge_340_px':x>=340*W/2048,'rib_scope_proportional_inference_not_surveyed':x<340*W/2048}
 fields={}
 for k,v in allregions.items():
  fields[k]={'near_minus_source':stat(n[v]-s[v]),'far_minus_source':stat(f[v]-s[v]),'switch_far_minus_near':stat(f[v]-n[v]),'source_below_nominal_plane_fraction':float(np.mean(s[v]<0)),'native_near_below_nominal_plane_fraction':float(np.mean(n[v]<0)),'native_far_below_nominal_plane_fraction':float(np.mean(f[v]<0))}
 # Real detected repeated horizontal troughs on exclusively calibrated source panel.
 med=np.median(height[:,360:1880],axis=1);pks,_=find_peaks(-gaussian_filter1d(med,3),distance=180,prominence=.8);pks=pks[(pks>45)&(pks<1995)]
 prior=proof['actual-native-cast-joint-probes'];assert pks.tolist()==prior['detected_source_joint_rows_px']
 # 97 off-grid columns, chosen independently across broad photographed panel, no repeated earlier six-column point probes.
 xp=np.linspace(362.37,1876.63,97);xmm=(xp+.5)*W/2048
 profiles=[];profile_arrays=[]
 def aperture_width(d,zaxis,threshold):
  # Exact piecewise-linear length above threshold over the sampled profile; crossing interpolation.
  a=d[:-1]-threshold;b=d[1:]-threshold;dx=np.diff(zaxis);both=(a>=0)&(b>=0);cross=(a>=0)!=(b>=0)
  return float(np.sum(dx[both])+np.sum(dx[cross]*np.where(a[cross]>=0,a[cross]/(a[cross]-b[cross]),b[cross]/(b[cross]-a[cross]))))
 for row in pks:
  for xx in xmm:
   zguess=(row+.5)*W/2048;center_scan=zguess+np.linspace(-16*W/2048,16*W/2048,65)
   ys=source(xx,center_scan);center=center_scan[np.argmin(ys)]
   offsets=np.linspace(-24*W/2048,24*W/2048,101);zz=center+offsets;xc=np.full(zz.shape,xx)
   vals=[source(xc,zz),samples('Near',xc,zz),samples('Far',xc,zz)]
   ds=[np.linspace(v[0],v[-1],len(v))-v for v in vals] # physical recess below local line connecting actual flanking face heights
   source_depth=float(np.max(ds[0]));i_peak=int(np.argmax(ds[0]));near_depth,far_depth=[float(np.max(v))for v in ds[1:]]
   half=source_depth/2; widths=[aperture_width(v,zz,2.0)for v in ds];halfw=[aperture_width(v,zz,half)for v in ds]
   fmask=ds[0]>=2.; blocked=[float(np.mean(v[fmask]<2))if np.any(fmask)else None for v in ds[1:]]
   profiles.append({'joint_row_px':int(row),'x_mm':float(xx),'source_selected_center_mm':float(center),'source_trough_depth_mm':source_depth,'near_trough_depth_mm':near_depth,'far_trough_depth_mm':far_depth,'near_depth_at_source_trough_mm':float(ds[1][i_peak]),'far_depth_at_source_trough_mm':float(ds[2][i_peak]),'near_minimum_surface_mm':float(vals[1].min()),'far_minimum_surface_mm':float(vals[2].min()),'source_2mm_clearance_width_mm':widths[0],'near_2mm_clearance_width_mm':widths[1],'far_2mm_clearance_width_mm':widths[2],'source_half_depth_aperture_mm':halfw[0],'near_half_source_depth_aperture_mm':halfw[1],'far_half_source_depth_aperture_mm':halfw[2],'near_lost_source_2mm_clearance_fraction':blocked[0],'far_lost_source_2mm_clearance_fraction':blocked[1]})
   profile_arrays.append((ds,vals))
 p=profiles;qual=[q for q in p if q['source_trough_depth_mm']>=2.0]
 def summary(ps):
  out={}
  for k in ['source_trough_depth_mm','near_trough_depth_mm','far_trough_depth_mm','near_depth_at_source_trough_mm','far_depth_at_source_trough_mm','source_2mm_clearance_width_mm','near_2mm_clearance_width_mm','far_2mm_clearance_width_mm','source_half_depth_aperture_mm','near_half_source_depth_aperture_mm','far_half_source_depth_aperture_mm','near_lost_source_2mm_clearance_fraction','far_lost_source_2mm_clearance_fraction']:
   vals=[q[k]for q in ps if q[k]is not None];out[k]=vstat(vals)if vals else None
  src=np.array([x['source_trough_depth_mm']for x in ps]);ne=np.array([x['near_trough_depth_mm']for x in ps]);fa=np.array([x['far_trough_depth_mm']for x in ps])
  out.update({'near_depth_error':stat(ne-src),'far_depth_error':stat(fa-src),'near_source_depth_retained_fraction':vstat(ne/np.maximum(src,.00001)),'far_source_depth_retained_fraction':vstat(fa/np.maximum(src,.00001)),'near_entire_2mm_clearance_lost_profiles':sum(q['near_2mm_clearance_width_mm']<=.00001 for q in ps),'far_entire_2mm_clearance_lost_profiles':sum(q['far_2mm_clearance_width_mm']<=.00001 for q in ps)})
  return out
 # actual mixed physical section borders, 151 native boundary stations each; compare continuous profile + negative control. These are mesh boundaries, not intentionally recessed source joints.
 seams=[]
 def edge(cell,tier,axis,val):
  v=meshes[f'Tile{cell[0]}{cell[1]}{tier}'];v=v[abs(v[:,axis]-val)<.001];other=2 if axis==0 else 0;v=v[np.argsort(v[:,other])];assert len(v)==151;return v[:,other],v[:,1]
 for i in range(2):
  for j in range(2):
   for axis in [0,2]:
    c=(i,j);nc=((i+1)%2,j)if axis==0 else(i,(j+1)%2);bound=(i+1)*C if axis==0 else(j+1)*C;nextb=(nc[0]if axis==0 else nc[1])*C;start=(j if axis==0 else i)*C;pts=np.linspace(start,start+C,1053)
    for t1 in ['Near','Far']:
     for t2 in ['Near','Far']:
      ex,ey=edge(c,t1,axis,bound);fx,fy=edge(nc,t2,axis,nextb);assert max(abs(ex-fx))<1e-4;yy=np.interp(pts,ex,ey);zz=np.interp(pts,fx,fy);seams.append({'cell':list(c),'neighbor':list(nc),'axis':'x'if axis==0 else'z','tier_pair':[t1,t2],'actual_native_edge_stations':len(ex),'continuous_profile_absmax_mm':float(max(abs(yy-zz))),'deliberate_0p5mm_negative_control_absmax_mm':float(max(abs(yy-zz-.5)))})
 support={}
 for t in ['Near','Far']:
  v=np.concatenate([v for k,v in meshes.items()if k.endswith(t)]);hmin=float(v[:,1].min());support[t]={'native_vertex_minimum_local_normal_mm':hmin,'required_visible_carrier_setback_mm_to_not_cover_any_native_linear_face_if_carrier_spans_period':max(0,-hmin),'native_vertex_maximum_local_normal_mm':float(v[:,1].max())}
 report={'scope':'Actual existing calibrated panel groove relative-clearance numerical study; not holes through wall, physical survey, optical proof, GPU time, actual LOD transition or collision game change. Macro rib inference not surveyed.','pinned_commit':receipt['revision'],'source_height_encoding_reconstruction_absmax_mm':quant_error,'native_export':native,'source_sampler':'65,536 independent scrambled Sobol source points; actual imported indexed triangles barycentric interpolation; relative depth profile based on each real local flanking plane.','field_stats':fields,'source_joint_rows_px':pks.tolist(),'source_selected_joint_transects':len(p),'qualified_source_depth_ge_2mm_profiles':len(qual),'samples_per_profile':101,'profile_x_columns':len(xmm),'profile_quant_summary_all':summary(p),'profile_quant_summary_depth_ge_2mm':summary(qual),'per_joint_depth_ge_2mm':[{'row':int(row),'metrics':summary([q for q in qual if q['joint_row_px']==row])}for row in pks],'profiles':p,'mixed_native_section_interfaces':seams,'nominal_visible_carrier_interference':support,'no_new_baseline':True,'no_new_integrated':True}
 rows=report.pop('profiles');cols=list(rows[0]);assert all(list(row)==cols for row in rows)
 report['profiles_table']={'columns':cols,'rounding':'per-profile rows rounded to 6 decimal places; full precision summary retained','rows':[[round(row[k],6) if isinstance(row[k],float) else row[k] for k in cols]for row in rows]}
 (r/'actual-cast-joint-lod-metrics.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
 print('native source pts',len(s),'joint profiles',len(p),'qual',len(qual),'full',fields['full_period']['switch_far_minus_near'],flush=True)
 print('joint source/N/F depth median',*[report['profile_quant_summary_depth_ge_2mm'][k]['median']for k in ['source_trough_depth_mm','near_trough_depth_mm','far_trough_depth_mm']])
 print('joint 2mm source/N/F median widths',*[report['profile_quant_summary_depth_ge_2mm'][k]['median']for k in ['source_2mm_clearance_width_mm','near_2mm_clearance_width_mm','far_2mm_clearance_width_mm']])
 print('carrier setback',support)
