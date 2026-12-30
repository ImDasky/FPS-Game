"""Numeric analysis of exact native imported Greystone indexed faces and authenticated signed 16-bit physical source. No graphics, no mesh regeneration. Temporary native buffers removed with isolated host."""
from pathlib import Path
import os,tempfile,shutil,subprocess,json,hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.stats import qmc
from scipy.spatial.distance import cdist
r=Path(__file__).resolve().parent; a=r.parent
receipt=json.loads((r/'pinned-source-reference.json').read_text());proofpath=a/'greystone-r1/evidence/true-physical-material.json';b=proofpath.read_bytes();assert hashlib.sha256(b).hexdigest()==receipt['verified_physical_encoding_receipt']['sha256']; phys=json.loads(b)
asset=receipt['asset'];original=a/asset['local_dir']
lo,hi=phys['signed_height_mm_range'];scale=phys['geometry_calibration_mm_per_unit'];zero=phys['zero_source_quantile']
for f in asset['canonical_files']:
 b=(original/Path(f['path']).name).read_bytes()
 assert hashlib.sha256(b).hexdigest()==f['sha256']and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==f['git_blob']
sig=np.asarray(Image.open(original/'TEX_Greystone_SignedHeight16.png'),dtype=np.float64)
assert sig.shape==(2048,2048)and sig.min()==0 and sig.max()==65535
height=lo+(hi-lo)*sig/65535
raw=np.asarray(Image.open(original/'TEX_Greystone_SourceHeight16.png'),dtype=np.float32)/65535.
recon=(gaussian_filter(raw,1.35,mode='wrap')-zero)*scale
quant_error=float(np.max(np.abs(height-recon)));assert quant_error<.0001,quant_error
def source(x,z):
 x,z=np.broadcast_arrays(x,z);return map_coordinates(height,[(z.ravel()%2000)*2048/2000-.5,(x.ravel()%2000)*2048/2000-.5],order=1,mode='grid-wrap').reshape(x.shape)
def stat(x):
 x=np.asarray(x);q=abs(x)
 return {'n':len(x),'signed_mean_mm':float(np.mean(x)),'rms_mm':float(np.sqrt(np.mean(x*x))),'p50_abs_mm':float(np.quantile(q,.5)),'p95_abs_mm':float(np.quantile(q,.95)),'p99_abs_mm':float(np.quantile(q,.99)),'max_abs_mm':float(np.max(q)),'fraction_gt_1mm':float(np.mean(q>1)),'fraction_gt_2mm':float(np.mean(q>2))}
with tempfile.TemporaryDirectory(prefix='greystone-native-lod-qa-') as td:
 root=Path(td);dest=root/'Greystone';dest.mkdir();env={**os.environ,**{k:str(root/'roots'/k)for k in ['XDG_DATA_HOME','XDG_CONFIG_HOME','XDG_CACHE_HOME']}};os.environ['MPLCONFIGDIR']=str(root/'numeric-mpl-config')
 # Numeric TriFinder/linear interpolator use exact actual exported index order, no triangulation or image plotting.
 from matplotlib.tri import Triangulation,LinearTriInterpolator
 for f in asset['canonical_files']:shutil.copyfile(original/Path(f['path']).name,dest/Path(f['path']).name)
 shutil.copyfile(r/'export_native_arrays.gd',root/'export.gd')
 (root/'project.godot').write_text('[application]\nconfig/name="Greystone exact native LOD numeric QA"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n')
 def go(args):return subprocess.run(['godot','--headless','--path',str(root),*args],env=env,text=True,capture_output=True,timeout=140)
 for _ in range(2):
  g=go(['--editor','--import','--quit']);assert g.returncode==0,(g.stdout+g.stderr)[-3000:]
 g=go(['--quit-after','180','-s','res://export.gd']);log=g.stdout+g.stderr;print(log,flush=True);(r/'native-export.log').write_text(log);assert g.returncode==0 and (root/'native-arrays.json').exists(),log
 native=json.loads((root/'native-arrays.json').read_text());meshes={};interp={}
 for q in native['meshes']:
  n=q['node'];vb=(root/(n+'.positions.bin')).read_bytes();ib=(root/(n+'.indices.bin')).read_bytes()
  v=np.frombuffer(vb,dtype='<f4').reshape(-1,3).astype('float64')*1000;f=np.frombuffer(ib,dtype='<i4').reshape(-1,3).copy()
  assert len(v)==q['vertex_count'] and f.size==q['index_count'];a2=v[f[:,1],:][:,[0,2]]-v[f[:,0],:][:,[0,2]];b2=v[f[:,2],:][:,[0,2]]-v[f[:,0],:][:,[0,2]];cross=a2[:,0]*b2[:,1]-a2[:,1]*b2[:,0];assert np.min(abs(cross))>0
  neg=cross<0;f[neg]=f[neg][:,[0,2,1]] # winding-only numerical convention, same actual triangle index sets.
  q.update({'positions_native_byte_sha256':hashlib.sha256(vb).hexdigest(),'indices_native_byte_sha256':hashlib.sha256(ib).hexdigest(),'triangle_count':len(f)})
  meshes[n]=v;tri=Triangulation(v[:,0],v[:,2],triangles=f);interp[n]=LinearTriInterpolator(tri,v[:,1])
 def sample_cell(cell,tier,x,z):
  v=interp[f'Tile{cell[0]}{cell[1]}{tier}'](x,z);assert not np.any(np.ma.getmaskarray(v)),(cell,tier);return np.asarray(v)
 def samples(tier,x,z):
  x=np.asarray(x);z=np.asarray(z);x,z=np.broadcast_arrays(x,z);x=np.clip(x%2000,1e-7,2000-1e-7);z=np.clip(z%2000,1e-7,2000-1e-7);result=np.zeros(x.shape)
  for i in range(2):
   for j in range(2):
    sel=(x>=i*1000)&(x<(i+1)*1000)&(z>=j*1000)&(z<(j+1)*1000)
    if np.any(sel):result[sel]=sample_cell((i,j),tier,x[sel],z[sel])
  return result
 per=[];full={k:[]for k in ['source','near','far']};band_errors={k:[]for k in ['0-1mm','1-4mm','4-8mm','8-16mm']}
 for i in range(2):
  for j in range(2):
   points=qmc.Sobol(d=2,scramble=True,seed=93001+i*10+j).random_base2(15)*1000+np.array([i,j])*1000
   x,z=points.T;s=source(x,z);n=sample_cell((i,j),'Near',x,z);f=sample_cell((i,j),'Far',x,z)
   per.append({'tile':[i,j],'near_minus_source':stat(n-s),'far_minus_source':stat(f-s),'switch_far_minus_near':stat(f-n)})
   for k,v in [('source',s),('near',n),('far',f)]:full[k].append(v)
 # Aggregate fixed source strata; not manufactured mortar.
 ss={k:np.concatenate(v)for k,v in full.items()};s,n,f=ss['source'],ss['near'],ss['far'];thresholds=np.quantile(s,[.1,.9]);groups={'matrix_lowest_source_decile':s<=thresholds[0],'aggregate_highest_source_decile':s>=thresholds[1],'mid_80pct':(s>thresholds[0])&(s<thresholds[1])}
 strata={k:{'source_height_mm_range':[float(s[v].min()),float(s[v].max())],'near_minus_source':stat(n[v]-s[v]),'far_minus_source':stat(f[v]-s[v]),'switch_far_minus_near':stat(f[v]-n[v])}for k,v in groups.items()}
 # Continuous matched tier/neighbor seam using actual native edge vertices, compare 1mm samples along actual piecewise linear border. Both internal and wrap edges, all tier pairings.
 seams=[]
 def edge(cell,tier,axis,val):
  v=meshes[f'Tile{cell[0]}{cell[1]}{tier}'];v=v[abs(v[:,axis]-val)<.001];other=2 if axis==0 else 0;v=v[np.argsort(v[:,other])];assert len(v)==126;return v[:,other],v[:,1]
 for i in range(2):
  for j in range(2):
   for axis in [0,2]:
    c=(i,j);nc=((i+1)%2,j)if axis==0 else(i,(j+1)%2);bound=(i+1)*1000 if axis==0 else(j+1)*1000;nextb=(nc[0]if axis==0 else nc[1])*1000;start=(j if axis==0 else i)*1000;pts=np.linspace(start,start+1000,1001)
    for t1 in ['Near','Far']:
     for t2 in ['Near','Far']:
      ex,ey=edge(c,t1,axis,bound);fx,fy=edge(nc,t2,axis,nextb);assert np.max(abs(ex-fx))<1e-5
      yy=np.interp(pts,ex,ey);zz=np.interp(pts,fx,fy);seams.append({'cell':list(c),'neighbor':list(nc),'axis':'x'if axis==0 else'z','tier_pair':[t1,t2],'identical_edge_stations':len(ex),'continuous_1mm_seam_absmax_mm':float(max(abs(yy-zz))),'deliberate_0p5mm_negative_control_absmax_mm':float(max(abs(yy-zz-.5)))})
    # Same-tier geometry changes just inside both sides at predefined offsets; seam endpoints not used to hide actual discontinuity.
    for age,(d0,d1)in {'0-1mm':(.01,1),'1-4mm':(1,4),'4-8mm':(4,8),'8-16mm':(8,16)}.items():
     dd,tt=np.meshgrid(np.linspace(d0,d1,5),np.linspace(start+.1,start+999.9,251))
     for side in [-1,1]:
      xx=bound+side*dd if axis==0 else tt;zz=tt if axis==0 else bound+side*dd
      band_errors[age].append(samples('Far',xx.ravel(),zz.ravel())-samples('Near',xx.ravel(),zz.ravel()))
 # Fixed 16 equal source strata, deliberately stress trough/crown profile selected from real source alone.
 profiles=[]
 for i in range(4):
  for j in range(4):
   xlo=i*500+40;xhi=(i+1)*500-40;zlo=j*500+40;zhi=(j+1)*500-40
   vx=np.arange(xlo,xhi+1,2.0);vz=np.arange(zlo,zhi+1,2.0);X,Z=np.meshgrid(vx,vz);V=source(X,Z);m=np.unravel_index(np.argmax(V),V.shape);cx,cz=float(X[m]),float(Z[m])
   ox,oz=np.meshgrid(np.arange(-24,25,1.),np.arange(-24,25,1.));mask=(ox*ox+oz*oz<=24*24)&(ox*ox+oz*oz>=8*8);vv=source(cx+ox[mask],cz+oz[mask]);k=int(np.argmin(vv));tx=cx+ox[mask][k];tz=cz+oz[mask][k];xx=np.linspace(cx,tx,65);zz=np.linspace(cz,tz,65);sp=source(xx,zz);npv=samples('Near',xx,zz);fp=samples('Far',xx,zz)
   profiles.append({'source_region':[i,j],'crown_mm':[cx,cz],'matrix_trough_mm':[float(tx),float(tz)],'length_mm':float(np.hypot(tx-cx,tz-cz)),'source_endpoint_relief_mm':float(sp[0]-sp[-1]),'near_endpoint_relief_mm':float(npv[0]-npv[-1]),'far_endpoint_relief_mm':float(fp[0]-fp[-1]),'near_profile_error':stat(npv-sp),'far_profile_error':stat(fp-sp),'switch_profile_difference':stat(fp-npv)})
 sc={'source_plane':'authentic washed cast aggregate/cement matrix, not manufactured masonry mortar; physical joint checks are repeat interfaces only','original_source_height_reconstruction_absmax_mm':quant_error,'source_signed_range_mm':[lo,hi],'native':native,'pinned_commit':receipt['revision'],'off_grid_source_points':len(s),'sampling':'four independent scrambled fixed Sobol 32768 points per actual 1m tile; indexed native faces, actual signed height texel-center wrap bilinear source','cells':per,'global':{'near_minus_source':stat(n-s),'far_minus_source':stat(f-s),'switch_far_minus_near':stat(f-n),'source_decile_thresholds_mm':[float(x)for x in thresholds]},'source_strata':strata,'actual_continuous_seams':seams,'within_seam_bands_switch_differences':{k:stat(np.concatenate(v))for k,v in band_errors.items()},'source_selected_aggregate_crown_to_matrix_profiles':profiles,'scope':'actual native indexed data CPU only; geometry switch spatial discontinuity proxy not observed renderer visibility, silhouette, flicker, shading, performance or user approval','new_baseline':0,'new_integrated':0}
 (r/'actual-native-lod-analysis.json').write_text(json.dumps(sc,indent=2)+'\n')
 print('source points',len(s),'global',sc['global'],flush=True)
