#!/usr/bin/env python3
"""Independent physical sign/density/rebuild and camera-control isolation checks against actual native decoded bytes; not a GPU visual benchmark."""
from pathlib import Path
import numpy as np,hashlib,json,sys
from PIL import Image
d=Path(sys.argv[1]);rebuild=Path(sys.argv[2]);a,b=[Path(p) for p in sys.argv[3:5]];out=Path(sys.argv[5]);sc=json.loads((d/'evidence'/'source-final.json').read_text());hsh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rest={};names={}
for k,pin in sc['fields'].items():
 path=d/('source/physical_fields' if 'Height16' in k else 'production')/k
 assert path.exists() and hsh(path)==pin['sha256']==hsh(rebuild/k);rest[k]={'identical':True,'sha256':pin['sha256'],'bytes':pin['bytes']};names[k.split('_')[-1].replace('.png','')]=path
height=(np.array(Image.open(names['Height16']),dtype=np.float64)/65535.-.5)*.00002 # metres
H,W=height.shape;dx,dy=.064/W,.048/H
g=np.dstack([(np.roll(height,-1,1)-np.roll(height,1,1))/(2*dx),-(np.roll(height,-1,0)-np.roll(height,1,0))/(2*dy)])
raw=np.array(Image.open(names['NormalGL']).convert('RGB'),dtype=np.float64)/255*2-1
remember=-raw[...,:2]/raw[...,2:]*.25
def angular(x,y):
 X=np.dstack([x,np.ones(x.shape[:2])]); X/=np.linalg.norm(X,axis=-1)[:,:,None]
 Y=np.dstack([y,np.ones(y.shape[:2])]); Y/=np.linalg.norm(Y,axis=-1)[:,:,None]
 return np.rad2deg(np.arccos(np.clip((X*Y).sum(-1),-1,1)))
orig=angular(remember,g);vertical=angular(remember*np.array([1.,-1.]),g);full=angular(remember*4.,g);trans=angular(remember[:,:,::-1],g)
cdf=lambda x,p:float(np.percentile(x,p))
array=lambda x:np.asarray(x,dtype=np.float64)
refs={};got={}
for dirkey,nn in [('canonical',a),('relocated',b)]:
 r=json.loads((nn/'native-receipt.json').read_text());assert r['pass'];links={}
 for f in r['source_fields']:
  assert f['native_base_mip_byte_equal'] and f['mips_after_base']==(7 if f['role']=='albedo_texture' else 10); links[f['role']]=(f['source_sha256'],f['native_rgba_sha256'])
 streams={j['path']:j['stream_sha256'] for j in r['test_geometry']};refs[dirkey]={'target':r['actual_default_tres'],'source_fields_and_RGBA':links,'stream_sha256':streams}
assert refs['canonical']['source_fields_and_RGBA']==refs['relocated']['source_fields_and_RGBA'] and refs['canonical']['stream_sha256']==refs['relocated']['stream_sha256'] and refs['canonical']['target']!=refs['relocated']['target']
def nnkey(t):return json.loads((a/(t+'-native.json')).read_text())
mesh,cross=nnkey('coupon'),nnkey('cross-axis');p=array(mesh['positions']);f=np.array(mesh['godot_indices']);n=array(mesh['normals']);n2=array(cross['normals']);uv=array(mesh['godot_top_left_uv']);uv2=array(cross['godot_top_left_uv'])
assert mesh['positions']==cross['positions'] and mesh['godot_indices']==cross['godot_indices'];assert not np.allclose(uv,uv2)
mat=[]
for nrm in (n,n2):mat.append(nrm/np.linalg.norm(nrm,axis=1)[:,None])
nrm_angle=np.rad2deg(np.arccos(np.clip((mat[0]*mat[1]).sum(1),-1,1)))
# OBJ proper bottom-origin UV rotation (u,v)->(v,-u) with both cold host Godot imports Y flipped and compressed by importer. 
expected=np.c_[1-uv[:,1],1+uv[:,0]];delta=uv2-expected;uv_range=np.linalg.norm(delta*np.array([1000,1000]),axis=1) # coordinate units metres -> mm
assert uv_range.max()<.065 
frac=[]
for ax in (0,1):
 step=np.abs(height-np.roll(height,1,ax)); curve=step.mean(axis=1-ax);frac.append({'axis':'v' if ax==0 else 'u','seam_mean_abs_step_um':float(curve[0]*1e6),'mean_all_adjacent_step_um':float(curve.mean()*1e6),'boundary_rank_percent':float(100*(curve<=curve[0]).mean()),'max_interior_adjacent_step_um':float(curve[1:].max()*1e6)})
# Compare true height slopes in each axis against an equal-energy 90-degree wrong chart and a four-times stronger decoding.
assert cdf(orig,99)<.09 and cdf(vertical,95)>.6 and cdf(full,95)>1.0 and cdf(trans,95)>.6
velocity=np.sqrt(np.mean(g*g,axis=(0,1)));assert velocity[1]/velocity[0]>5
j={'id':'K-PLASTIC-003','scope':'Original physical source regenerated; base-mip byte parity from real native imports; geometric/tangent controls and data, not an engine render, profiler or material identity score.','rasters_pinned_and_recreated':rest,'engine_imports':refs,'physical_height_decode':{'normalGL_4x_decoded_at_point25_p99_error_deg':cdf(orig,99),'deliberate_green_inversion_p95_deg':cdf(vertical,95),'deliberate_unscaled_normal_p95_deg':cdf(full,95),'deliberate_axes_swap_p95_deg':cdf(trans,95),'absolute_height_RMS_um':float(height.std()*1e6),'rms_v_over_u':float(velocity[1]/velocity[0]),'boundary_behavior':frac,'comment':'Boundary is a periodic neighbor including quiet areas of finished lay, not an intentional high-contrast painted seam. Numeric ratios are not an art score.'},'negative_control_isolation':{'native_positions_identical':True,'native_indices_identical':True,'genuine_cross_axis_native_UV_not_equal':True,'max_native_orientation_change_from_repacked_normals_deg':float(nrm_angle.max()),'max_cross_chart_coordinate_rounding_error_mm':float(uv_range.max()),'native_tangents_per_coupon':len(mesh['native_tangent_sign']),'companion_measurement':'Technically, the importer slightly repacks normals when the UV/tangent rotates. The published single-variable Cycles control therefore deliberately takes the ORIGINAL reference native positions/normals/winding, and the altered independently imported UV stream only.'},'pass':True}
out.write_text(json.dumps(j,indent=2)+'\n');print(j['physical_height_decode'],j['negative_control_isolation'])
