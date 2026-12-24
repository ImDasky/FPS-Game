"""Independent native array measurements of actual component sheet width, secondary cap seating and UV density. Uses no producer checks/code or physics constants beyond documented axes and dimensions."""
from pathlib import Path
import json,numpy as np,sys
p=Path(sys.argv[1]);out={}
def tris(path):
 q=json.loads(path.read_text());ii=np.asarray(q['idx']).reshape(-1,3);return np.asarray(q['p'])[ii],np.asarray(q['n'])[ii],np.asarray(q['uv'])[ii]
def ray_xy(v,x,y):
 q=v[:,:,0:2];base=q[:,0];a=q[:,1]-base;b=q[:,2]-base;h=np.array([x,y])-base;d=a[:,0]*b[:,1]-a[:,1]*b[:,0];mask=abs(d)>1e-12
 a,b,h,d=a[mask],b[mask],h[mask],d[mask];w=(h[:,0]*b[:,1]-h[:,1]*b[:,0])/d;u=(a[:,0]*h[:,1]-a[:,1]*h[:,0])/d;j=(w>=-3e-7)&(u>=-3e-7)&(w+u<=1.0000003);f=v[mask]
 return sorted(set(np.round((f[:,0,2]+w*(f[:,1,2]-f[:,0,2])+u*(f[:,2,2]-f[:,0,2]))[j],9)))
def uv(v,uv):
 e=v[:,1]-v[:,0];f=v[:,2]-v[:,0];l=np.linalg.norm(e,axis=1);x=(e*f).sum(1)/l;h=np.linalg.norm(f-(x/l)[:,None]*e,axis=1)
 du=(uv[:,1]-uv[:,0])/l[:,None];dv=((uv[:,2]-uv[:,0])-x[:,None]*du)/h[:,None];sv=np.linalg.svd(np.stack([du,dv],1),compute_uv=False);asp=sv[:,0]/sv[:,1];idx=np.argsort(asp);A=(l*h*.5)[idx];W=(np.cumsum(A)-.5*A)/A.sum();return {'sample_area_m2':float(A.sum()),'aspect_p50_p95_p99':np.interp([.5,.95,.99],W,asp[idx]).tolist(),'largest':float(asp.max())}
for lod in ('Near','Far'):
 metal,_,uv0=tris(p/(lod+'Frame.readback.json'));pads,_,_=tris(p/(lod+'Buffers.readback.json'))
 ys=(.315,1.1,1.895);ls=[];gaps=[]
 for y in ys:
  # Off polygon diagonal by 0.73 mm. Look through the actual closed rubber toward the actual stop sheet adjoined behind.
  x=1.248-.0155+.00073;pz=ray_xy(pads,x,y+.00037);mz=ray_xy(metal,x,y+.00037)
  assert len(pz)==2
  mate=min(mz,key=lambda z:abs(z-pz[-1]));overlap=(pz[-1]-mate)*1000;thick=(pz[-1]-pz[0])*1000
  ls.append({'height_m':y,'buffer_thickness_mm':thick,'entered_fixing_sheet_mm':overlap,'minus_5mm_would_gap_mm':5-overlap});assert 0.01<overlap<.12 and thick>1.80
 # Through the two folded wall face returns (z=0 and .150) in the middle of the left rail, with surplus over the aperture.
 for x in (-.034,-.045):
  zs=ray_xy(metal,x,.4443);ls0=np.array(zs);gaps.append({'x_m':x,'z_hits_mm':[round(float(z*1000),5) for z in zs]})
  expect=0 if x>-.04 else .15
  assert min(abs(ls0-expect))<4e-6 and len(zs)>=2
 out[lod]={'three_buffers_native_seated':ls,'both_sheet_returns':gaps,'physical_uv_aspect':uv(metal,uv0*.064)}
out['scope']='Independent from native fixture QA; actual exported triangles and UVs, not nominal parameter lookups. Per-part overhead joints are real independently finished pieces; no artificial seam continuity claimed.'
(p/'independent-geometry.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
