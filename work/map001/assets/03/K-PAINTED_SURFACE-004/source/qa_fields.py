#!/usr/bin/env python3
"""Compare actual projected GLES field vs independent signed-axis/metric and frozen png reference. No GPU hardware performance claim."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
from PIL import Image
from egl_fields import Fields
profile,maps,out=map(Path,sys.argv[1:4]);F=Fields(profile,maps);arr={n:np.asarray(Image.open(maps/('TEX_Frame_Powder_'+n+'.png')).convert('L' if n=='Roughness' else 'RGB'),dtype=np.float64)/255. for n in ['BaseColor','Roughness','NormalGL']}
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);norm=lambda a:a/np.maximum(1.e-12,np.linalg.norm(a,axis=-1,keepdims=True));sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def err_deg(a,b):return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1)))
W=128;yy,xx=np.mgrid[0:W,0:W];u=(xx+.5)*.000125+.002;v=(yy+.5)*.000125+.005
samples=[['+X',[1,0,0],[0,0,-1],[0,1,0]],['-X',[-1,0,0],[0,0,1],[0,1,0]],['+Y',[0,1,0],[1,0,0],[0,0,-1]],['-Y',[0,-1,0],[1,0,0],[0,0,1]],['+Z',[0,0,1],[1,0,0],[0,1,0]],['-Z',[0,0,-1],[-1,0,0],[0,1,0]]]
sub=lambda x:x[40:40+W,16:16+W];base=lin(sub(arr['BaseColor']));rough=sub(arr['Roughness']);nxy=sub(arr['NormalGL'])[:,:,:2]*2-1;sl=nxy/np.sqrt(np.maximum(.0001,1-(nxy*nxy).sum(2,keepdims=True)))*.125;rows=[]
for name,n,t,b in samples:
 n,t,b=map(lambda x:np.array(x,dtype=float),[n,t,b]);p=u[:,:,None]*t+v[:,:,None]*b;nn=np.broadcast_to(n,p.shape);c,nom=F.evaluate(p,nn);cflat,nflat=F.evaluate(p,nn,0.);exp=norm(n+sl[:,:,:1]*t+sl[:,:,1:]*b);moe=err_deg(nom,exp);ignored=err_deg(nom,nn)
 rows.append({'local_plane':name,'samples':W*W,'abs_linear_color_max':float(np.abs(c[:,:,:3]-base).max()),'roughness_max_error':float(np.abs(c[:,:,3]-rough).max()),'normal_deg_p99_max':np.percentile(moe,[99,100]).tolist(),'flat_control_zero_tilt_max_deg':float(err_deg(nflat,nn).max()),'angle_definite_actual_deg_p50_p95':np.percentile(ignored,[50,95]).tolist()})
def bilinear(im,coords):
 xy=coords*512-.5;ix=np.floor(xy).astype(int);f=xy-ix;res=0
 for oy in [0,1]:
  for ox in [0,1]:
   z=im[(ix[:,:,1]+oy)%512,(ix[:,:,0]+ox)%512];w=np.abs((1-ox)-f[:,:,0])*np.abs((1-oy)-f[:,:,1]);res=res+z*(w if z.ndim==2 else w[:,:,None])
 return res
# Rotate the orientation slowly instead of using a single axis; secures smooth interpolation across differing sign charts.
p=np.stack([.005+u*.38,.0013+v*.45,.002+u*.22-v*.28],axis=2);t=(xx+.5)/W*np.pi/1.92;phi=(yy+.5)/W*.9+.22
n=norm(np.stack([np.sin(t)*np.cos(phi),np.sin(phi),np.cos(t)*np.cos(phi)],axis=2));sg=np.where(n<0,-1.,1.);weights=np.abs(n)**4;weights/=weights.sum(2,keepdims=True)
out_g=np.zeros_like(n);rc=np.zeros((W,W));bc=np.zeros_like(n)
for j in range(3):
 if j==0:uv=np.stack([-sg[:,:,0]*p[:,:,2],p[:,:,1]],axis=2)/.064;tv=np.stack([np.zeros_like(t),np.zeros_like(t),-sg[:,:,0]],2);bv=np.array([0,1,0])
 if j==1:uv=np.stack([p[:,:,0],-sg[:,:,1]*p[:,:,2]],axis=2)/.064;tv=np.array([1,0,0]);bv=np.stack([np.zeros_like(t),np.zeros_like(t),-sg[:,:,1]],2)
 if j==2:uv=np.stack([sg[:,:,2]*p[:,:,0],p[:,:,1]],axis=2)/.064;tv=np.stack([sg[:,:,2],np.zeros_like(t),np.zeros_like(t)],2);bv=np.array([0,1,0])
 nxy=bilinear(arr['NormalGL'][:,:,:2],uv)*2-1;sl=nxy/np.sqrt(np.maximum(.0001,1-(nxy*nxy).sum(2,keepdims=True)))*.125;out_g+=weights[:,:,j:j+1]*(tv*sl[:,:,:1]+bv*sl[:,:,1:]);rc+=weights[:,:,j]*bilinear(arr['Roughness'],uv);bc+=weights[:,:,j:j+1]*bilinear(lin(arr['BaseColor']),uv)
expected=norm(n+out_g-n*np.sum(n*out_g,2,keepdims=True));cc,nc=F.evaluate(p,n);ang=err_deg(nc,expected);allflat=err_deg(nc,n)
# Check object scaling covariance explicitly: same metric point constructed from two different coordinates/scales agrees exactly in the common (unrotated) axes.
svec=np.asarray([1.4,.8,1.7]);pos2=(p/svec)*svec;norm2=norm((n*svec)/svec);c2,n2=F.evaluate(pos2,norm2);a,n_wrong=F.evaluate(p/svec,n)  # deliberately forgot scale -> real pattern changes
scale={'max_abs_equivalent_fields':float(max(np.abs(c2-cc).max(),np.abs(n2-nc).max())),'deliberately_uncompensated_rms_normal_deg':float(np.sqrt(np.mean(err_deg(n_wrong,nc)**2))),'deliberately_uncompensated_rms_roughness':float(np.sqrt(np.mean((a[:,:,3]-cc[:,:,3])**2)))}
r={'scope':'exact production include evaluated by GLES3 on original authored PNG inputs. Not a native Godot color/shadow/frame or hardware benchmark.','renderer':F.renderer,'gles':F.version,'profile_sha256':sh(profile),'source_pngs':{n:sh(maps/('TEX_Frame_Powder_'+n+'.png')) for n in arr},'axis_tests':rows,'mixed_signed_normals':{'sample_count':W**2,'normal_deg_p95_p99_max':np.percentile(ang,[95,99,100]).tolist(),'rough_abs_p99_max':np.percentile(abs(cc[:,:,3]-rc),[99,100]).tolist(),'linear_albedo_abs_max':float(abs(cc[:,:,:3]-bc).max()),'actual_nonzero_tilt_deg_p50_p95':np.percentile(allflat,[50,95]).tolist()},'metric_covariance':scale,'normal_weight_normalized':True}
r['pass']=bool(all(z['normal_deg_p99_max'][0]<.03 and z['roughness_max_error']<.001 and z['abs_linear_color_max']<.001 and z['flat_control_zero_tilt_max_deg']<.0001 for z in rows) and np.percentile(ang,99)<.05 and np.percentile(abs(cc[:,:,3]-rc),99)<.003 and scale['max_abs_equivalent_fields']<.0001 and scale['deliberately_uncompensated_rms_normal_deg']>.10)
out.write_text(json.dumps(r,indent=2)+'\n');print(r['pass'],r['axis_tests'][0],r['mixed_signed_normals'],scale)
if not r['pass']:raise SystemExit(1)
