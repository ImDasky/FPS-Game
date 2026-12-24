#!/usr/bin/env python3
"""Create companion inspection charts *after* native export of the no-UV beam; actual production field runs in GLES at every chart sample. No runtime UV creation or new donor."""
import numpy as np,json,sys,hashlib
from pathlib import Path
from scipy.ndimage import distance_transform_edt
from PIL import Image
from egl_fields import Fields
native,maps,prof,out=map(Path,sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();g=Fields(prof,maps);reference=json.loads((native/'powder-native.json').read_text())
assert reference['pass'] and sha(native/'beam-native.json')==reference['beam_transfer_sha256'] and sha(native/'sphere-native.json')==reference['sphere_transfer_sha256']
beam=json.loads((native/'beam-native.json').read_text());ball=json.loads((native/'sphere-native.json').read_text());rv=np.array(beam['vertex_position_and_normal']);tr=np.array(beam['clockwise_triangles']).reshape(-1,3);R=beam['profile_rows'];C=beam['width_samples'];full=R*C;curve=np.array(beam['source_profile']);a_u=curve[:,4]/curve[-1,4];assert (R,C)==(43,9)
grp={};f_data=[];indices={}
for j,v in enumerate(rv[:2*full]):
 key=tuple(np.round(v[:3],7));l=j//full;i=(j%full)//C;c=j%C;indices[key]=(l,i,c)
def app(key,ii,tuv):
 ii=np.asarray(ii,dtype=int);tuv=np.asarray(tuv,dtype=float);grp.setdefault(key,[]).append((ii,tuv));f_data.append([key,ii.tolist(),tuv.tolist()])
for tri in tr:
 src=[indices[tuple(np.round(rv[j,:3],7))] for j in tri]
 lay=np.array([d[0] for d in src]);row=np.array([d[1] for d in src]);col=np.array([d[2] for d in src])
 if np.all(tri<full):tag='outer';U=a_u[row];V=col/(C-1)
 elif np.all((tri>=full)&(tri<2*full)):tag='inner';U=a_u[row];V=col/(C-1)
 elif np.all(col==0):tag='end_y_low';U=a_u[row];V=lay
 elif np.all(col==C-1):tag='end_y_high';U=a_u[row];V=lay
 elif np.all(row==0):tag='open_x_low';U=col/(C-1);V=lay
 elif np.all(row==R-1):tag='open_x_high';U=col/(C-1);V=lay
 else:raise ValueError(src)
 app(tag,tri,np.stack((U,V),1))
beam_records=f_data;f_data=[];sv=np.asarray(ball['vertex_position_normal_optional_uv']);bt=np.array(ball['clockwise_triangles']).reshape(-1,3)
for tri in bt:app('sphere',tri,sv[tri,6:8])
sphere_records=f_data;f_data=[];flat_d=json.loads((native/'flat-native.json').read_text());fv=np.asarray(flat_d['vertex_position_normal_optional_uv']);assert sha(native/'flat-native.json')==reference['flat_transfer_sha256']
for tri in np.array(flat_d['clockwise_triangles']).reshape(-1,3):app('flat',tri,fv[tri,6:8])
flat_records=f_data;(out/'diagnostic-uv.json').write_text(json.dumps({'scope':'Only for viewing the exact native fields in Cycles; the original folded receiver has no UV at all. Face/position data reference actual native mesh export.','beam':beam_records,'sphere':sphere_records,'flat':flat_records},separators=(',',':'))+'\n')
report={'scope':'New diagnostic maps for true native receivers, never production texture dependencies. Exact unchanged production shader include evaluated by GLES on original three maps. Native beam has no UV; temporary inspection charts let Blender see the same individual local surface samples.','renderer':g.renderer,'field_sha256':sha(prof),'beam_stream_sha256':sha(native/'beam-native.json'),'sphere_stream_sha256':sha(native/'sphere-native.json'),'flat_stream_sha256':sha(native/'flat-native.json'),'regions':{}}
for tag,records in grp.items():
 W,H=((768,512) if tag in ('outer','inner') else ((640,320) if tag=='sphere' else ((1024,1024) if tag=='flat' else (640,16))));v=sv[:,:6] if tag=='sphere' else (fv[:,:6] if tag=='flat' else rv);xyz=np.zeros((H,W,6));written=np.zeros((H,W),bool);repeated=0;sz=np.array([W,H])
 for tri,tuv in records:
  uv=tuv*sz;lo=np.maximum(0,np.floor(uv.min(0)-.5).astype(int));hi=np.minimum(sz-1,np.ceil(uv.max(0)-.5).astype(int))
  if np.any(hi<lo):continue
  A=uv[1]-uv[0];B=uv[2]-uv[0];det=A[0]*B[1]-A[1]*B[0]
  if abs(det)<1.e-10:continue
  Y,X=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1];x=X+.5-uv[0,0];y=Y+.5-uv[0,1];b1=(x*B[1]-y*B[0])/det;b2=(A[0]*y-A[1]*x)/det;b0=1-b1-b2;z=(b0>=-1e-10)&(b1>=-1e-10)&(b2>=-1e-10)
  if not z.any():continue
  X=X[z];Y=Y[z];repeated+=int(written[Y,X].sum());xyz[Y,X]=b0[z,None]*v[tri[0]]+b1[z,None]*v[tri[1]]+b2[z,None]*v[tri[2]];written[Y,X]=True
 if not written.all():
  it=distance_transform_edt(~written,return_distances=False,return_indices=True);xyz=xyz[it[0],it[1]]
 assert np.min(np.linalg.norm(xyz[:,:,3:],axis=2))>.5 and written.mean()>.994,(tag,float(written.mean()))
 norm=xyz[:,:,3:]/np.linalg.norm(xyz[:,:,3:],axis=2,keepdims=True);col,shad=g.evaluate(xyz[:,:,:3],norm);flat_col,zero=g.evaluate(xyz[:,:,:3],norm,0.)
 linear=col[:,:,:3];srgb=np.where(linear<=.0031308,12.92*linear,1.055*linear**(1/2.4)-.055);od=out/tag;od.mkdir(exist_ok=True)
 Image.fromarray(np.ascontiguousarray(np.uint8(np.clip(np.round(srgb*255),0,255))[::-1])).save(od/'pigment.png')
 Image.fromarray(np.ascontiguousarray(np.uint16(np.clip(np.round(col[:,:,3]*65535),0,65535))[::-1])).save(od/'rough.png')
 # Float texture arrays use native object normal, not a tangent map or a color texture. Store unencoded to avoid losing 0.6-degree slopes.
 np.save(od/'field-normal.npy',np.ascontiguousarray(shad,dtype=np.float32));np.save(od/'unperturbed.npy',np.ascontiguousarray(zero,dtype=np.float32))
 angle=np.degrees(np.arctan2(np.linalg.norm(np.cross(shad,norm),axis=2),np.sum(shad*norm,axis=2)));flaterr=np.degrees(np.arctan2(np.linalg.norm(np.cross(zero,norm),axis=2),np.sum(zero*norm,axis=2)))
 report['regions'][tag]={'shape':[W,H],'texels':int(W*H),'real_native_chart_fill':float(written.mean()),'edge_shared_coverage_count':repeated,'tilt_deg_p50_p95':np.percentile(angle,[50,95]).tolist(),'flat_angular_max_error_deg':float(flaterr.max()),'roughness_p01_p50_p99':np.percentile(col[:,:,3],[1,50,99]).tolist(),'file_sha256':{f.name:sha(f) for f in sorted(od.iterdir())}}
 print(tag,W,H,report['regions'][tag]['tilt_deg_p50_p95'],flush=True)
report['aggregate_evaluated_unique_chart_locations']=sum(v['texels'] for v in report['regions'].values());report['pass']=all(v['real_native_chart_fill']>.994 and v['flat_angular_max_error_deg']<.0001 and v['tilt_deg_p50_p95'][1]>.09 for v in report['regions'].values())
(out/'native-field-bakes.json').write_text(json.dumps(report,indent=2)+'\n');assert report['pass']
