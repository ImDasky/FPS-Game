"""Measure a calibrated, reusable nine-knot courtyard incident-light profile from the actual Overcourt receiver.
Blender -b -t 2 -P thisfile -- ORIGINAL_INPUTS ORIGINAL_STREET_FOUNDATION.
Native runtime only consumes the compact scene-linear knot values; this upstream estimator stays editable."""
import sys,runpy,json,math,hashlib
from pathlib import Path
import numpy as np
from mathutils import Vector
r=Path(__file__).resolve().parents[1];r1=r.parent/'r1'
a=sys.argv[sys.argv.index('--')+1:];inp,street=map(lambda s:Path(s).resolve(),a[:2]);old=sys.argv[:]
sys.argv=['blender','--',str(inp),str(street),'init-only'];S=runpy.run_path(str(r1/'source/optical_replay.py'));sys.argv=old
raytree=S['alltree'];groups=S['groups'];norm=S['norm'];readlinear=S['linear'];center=S['center'];rad=S['rad'];pins=S['pins'];sha=S['sha'];reg=S['registration']
bounds=np.array([g[1] for g in groups]);ids=[g[2] for g in groups]
def key(face):
 return ids[np.searchsorted(bounds,face,side='right')]
def fam(key):return key.split('/')[1]
def role(key):return key.split('_')[0]
sfile=inp/'overcourt/r1/source/overcast-model.json';raw=sfile.read_bytes();assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='9b44aba30cebbe266310417b5d8a0cb0c78e3603';model=json.loads(raw)
Z=np.array(model['upper']['zenith_radiance_rgb']);H0=np.array(model['upper']['horizon_radiance_rgb']);G=np.array(model['lower']['physical_mean_ground_exitant_radiance_rgb'])
def sky(dir):
 h=dir[1]
 if h>=0:return (H0*(1-h)+Z*h)*(1+2*h)/3
 t=np.clip((h+.08)/.08,0,1);t=t*t*(3-2*t)
 return G*(1-t)+H0/3*t
banks=[{}, {}, {}];tot=0
for cam in reg['cameras']:
 name=cam['key'];src=inp/'raw'/(name+'.exr');meta=json.loads((inp/'raw'/(name+'.json')).read_text());assert sha(src.read_bytes())==meta['raw_linear_sha256']
 A=readlinear(src);h,w=A.shape[:2];o=np.array(cam['eye']);D=norm(np.array(cam['target'])-o);ri=norm(np.cross(D,[0,1,0]));up=norm(np.cross(ri,D));lens=cam['lens_mm'];eye=Vector(o)
 # Pixel-center matches exactly the fixed source projection; one sample per 5x5 stratum.
 for y in range(2,h,5):
  for x in range(2,w,5):
   dr=norm(D+ri*((x+.5)/w-.5)*36/lens+up*((y+.5)/h-.5)*36*h/w/lens);hit=raytree.ray_cast(eye,Vector(dr),45)
   if hit[2] is None:continue
   k=key(hit[2]);pix=A[y,x];tot+=1
   for b,idx in zip(banks,[k,fam(k),role(k)]):b.setdefault(idx,[]).append(pix.copy())
def mean(samples):
 v=np.asarray(samples);Y=v@np.array([.2126,.7152,.0722]);q=np.quantile(Y,[.025,.975]);keep=(Y>=q[0])&(Y<=q[1]);return (v[keep] if keep.any() else v).mean(axis=0)
radgroups=[{k:mean(vals) for k,vals in b.items()} for b in banks]
def receiver(k):
 for level,idx in enumerate([k,fam(k),role(k)]):
  if len(banks[level].get(idx,[]))>=18:
   return radgroups[level][idx],['exact_placed_part','same_source_part_family','same_receiver_role'][level]
 raise ValueError(('unmeasured receiver',k))
def sphere(count,phase):
 a=(np.arange(count)+.5)/count;yy=1-2*a;r=np.sqrt(np.maximum(0,1-yy*yy));az=(np.arange(count)*math.pi*(3-math.sqrt(5))+phase)%(2*math.pi)
 return np.c_[r*np.cos(az),yy,r*np.sin(az)]
def incoming(p,n,phase):
 raydirs=sphere(n,phase);o=Vector(p);total=np.zeros(3);weights={}
 for dr in raydirs:
  h=raytree.ray_cast(o,Vector(dr),45)
  if h[2] is None:L=sky(dr);label='verified_angular_sky_or_open_horizon'
  else:L,label=receiver(key(h[2]))
  weights[label]=weights.get(label,0)+1;total+=L
 return total/n,weights
nodes=[];mismatch=0.0
for j,z in enumerate([-.85,0,.85]):
 for i,x in enumerate([-.85,0,.85]):
  p=center+rad*[x,0,z];p[1]=.39  # Sample within the optically dense part, above actual 10cm raised pavement.
  m0,w0=incoming(p,3072,.17);m1,w1=incoming(p,6144,1.08);err=float(np.max(abs(m0-m1)));mismatch=max(err,mismatch)
  assert err<.0080 and np.all(m1>0) and np.all(m1<Z),('radiance convergence',p,m0,m1,err)
  nodes.append({'id':f'knot_{j}{i}','field_unit_xz':[x,z],'probe_world_xyz_m':p.tolist(),'linear_incident_rgb':m1.tolist(),'alternate_angular_rgb':m0.tolist(),'max_second_sampling_delta':err,'ray_classes_6144':w1})
 original=S['tint']
assert max(max(k['linear_incident_rgb']) for k in nodes)<min(original)*.8
assert max(a['linear_incident_rgb'][1] for a in nodes)-min(a['linear_incident_rgb'][1] for a in nodes)>.004
data={'asset':'M-HAZE-002 Marshbank R2','derivation':'Isotropic single-scatter source estimate measured across actual original Overcourt fixed camera EXRs and actual world surfaces. Within each original geometric part, trim the lowest/highest 2.5% luminance sample tails for stability. For unseen/very small parts use measured sibling or named receiver-family reflectance, all reported. For a visible sky direction use the original CIE angular model exactly. This is a bounded offline measured approximation to directional exitant light, not a renderer-independent physically exact GI solution. No analytic HDR sky substituted for physical opaque surfaces.','reference_original_overcast_model_git_blob':'9b44aba30cebbe266310417b5d8a0cb0c78e3603','input_raw_frames_sha256':{n:json.loads((inp/'raw'/(n+'.json')).read_text())['raw_linear_sha256'] for n in ['court','cross','sill']},'input_exact_geometry_sha256':pins,'source_placed_hits':tot,'placed_parts_with_18_samples':sum(len(v)>=18 for v in banks[0].values()),'source_families':{k:{'samples':len(banks[1][k]),'linear_rgb':v.tolist()} for k,v in radgroups[1].items()},'emissive_or_fake_fill_sources':0,'old_constant_airlight_linear_rgb':original.tolist(),'angular_sampling_counts_per_probe':[3072,6144],'worst_channel_convergence':mismatch,'nodes_z_major_x_minor':nodes}
(r/'source/measured-overcourt-airlight.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n');print('Measured',tot,'actual source-photo surface samples;',len(nodes),'native knots;',mismatch,'max convergence; old linear',original,'new knot range',np.min([n['linear_incident_rgb'] for n in nodes],axis=0),np.max([n['linear_incident_rgb'] for n in nodes],axis=0))
