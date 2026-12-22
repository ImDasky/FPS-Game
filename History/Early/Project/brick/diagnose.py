"""Geometry only. Never read RGB or bump data when judging the face shape."""
from pathlib import Path
import numpy as np,json,sys
from scipy.ndimage import map_coordinates
P=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else P/'relief'
def read(p):return json.loads(p.read_text())
def stats(arr):
    return {name:float(round(v,4)) for name,v in zip(['min','p05','median','p95','max'],np.percentile(arr,[0,5,50,95,100]))}
m=read(root/'model.json');orig=read(P.parent/'tools/example/geometry.json')
with (root/'mesh.f32').open('rb') as f:
    shape=np.fromfile(f,dtype='<u4',count=2)
    h=np.fromfile(f,dtype='<f4').reshape(shape)
assert list(shape)==m['mesh_shape'] and np.isfinite(h).all()
x0,z0,w,height=m['params']['patch_mm']
step=m['params']['mesh_mm']
assert (h.shape[1]-1)*step==w and (h.shape[0]-1)*step==height
assert x0+w<=orig['clear_mm'][0]
X=x0+step*np.arange(h.shape[1]);Z=z0+step*np.arange(h.shape[0])
src={r['id']:r for r in orig['brick_faces'] if r['rect_mm'][0]<x0+w and r['rect_mm'][1]<z0+height and r['rect_mm'][2]>x0 and r['rect_mm'][3]>z0}
prior={a['cell']:a for a in orig['anchors'] if a['cell'] in src}
t={r['id']:r for r in m['rows']}
assert t.keys()==src.keys() and len(t)==len(m['rows'])
assert {k:a['prior_event'] for k,a in t.items() if a['prior_event']}==prior
assert sum(v['pinned'] for v in prior.values())==1
samples=[]
residual=np.full_like(h,np.nan)
for k,item in t.items():
    assert item['rect_mm']==src[k]['rect_mm']
    a,b,c,d=item['rect_mm']
    xa,xb=max(a,x0)+12,min(c,x0+w)-12
    za,zb=max(b,z0)+12,min(d,z0+height)-12
    ix=np.where((X>=xa)&(X<=xb))[0];iz=np.where((Z>=za)&(Z<=zb))[0]
    assert len(ix)>0 and len(iz)>0
    x,z=np.meshgrid(X[ix],Z[iz])
    y=h[np.ix_(iz,ix)].ravel()
    A=np.stack([np.ones(x.size),x.flatten()-x.mean(),z.flatten()-z.mean()],axis=-1)
    mean,mx,mz=fit=np.linalg.lstsq(A,y,rcond=None)[0]
    e=y-A@fit
    residual[np.ix_(iz,ix)]=e.reshape(x.shape)
    samples.append(dict(id=k,original_front_mm=-src[k]['setback_mm'],mean_mm=round(mean,5),slope_deg=round(float(np.rad2deg(np.arctan(np.hypot(mx,mz)))),5),residual_span_mm=round(np.percentile(e,95)-np.percentile(e,5),5),rms_mm=round(np.sqrt(np.mean(e*e)),5)))
# Approximate cast-shadow geometry under a single grazing beam. This is not an engine visibility test.
def blocked(sign):
    r,c=np.indices(h.shape,dtype='f')
    r=r[::2,::2];c=c[::2,::2]
    probe=h[::2,::2];shade=np.zeros_like(probe,dtype=bool)
    for k in range(1,65):
        adj=map_coordinates(h,[r+1.45/1.8*k/step,c+sign*k/step],order=1,cval=-100)
        shade|=(adj>probe+.82/1.8*k+.035)
    return shade
L=blocked(-1);R=blocked(1)
window=np.s_[40:-40,40:-40]
result=dict(scope='World-space relief study. Samples begin 12 mm inside each visible cell rectangle. Bilinear shadow estimate excludes a perimeter and assumes one zero-width beam.',mesh_quads=int((h.shape[0]-1)*(h.shape[1]-1)),mesh_vertices=h.size,hosts=len(src),events=len(prior),pins=sum(v['pinned'] for v in prior.values()),mesh_height_mm=stats(h),interiors={k:stats([r[k] for r in samples]) for k in samples[0] if k!='id'},occluded_pct_left=round(float(100*L[window].mean()),3),occluded_pct_right=round(float(100*R[window].mean()),3),changed_direct_visibility_pct=round(float(100*(L^R)[window].mean()),3),by_host=samples)
# Same-phase 304.8 mm windows. Compare corresponding interiors, not the shared bond pattern.
patches=[];detail=[]
for z in [1298,1698]:
    for x in [248,648,1048]:
        reg=np.ix_(np.where((Z>=z)&(Z<z+304.8))[0],np.where((X>=x)&(X<x+304.8))[0])
        a=residual[reg].ravel()
        patches.append(a)
        detail.append(dict(origin_mm=[x,z],residual_span_mm=round(float(np.nanpercentile(a,95)-np.nanpercentile(a,5)),4)))
pairs=[]
for j,a in enumerate(patches):
    for k,b in enumerate(patches[:j]):
        valid=np.isfinite(a)&np.isfinite(b)
        pairs.append(dict(indices=[k,j],count=int(valid.sum()),correlation=round(float(np.corrcoef(a[valid],b[valid])[0,1]),5)))
result['square_foot_check']=dict(windows=detail,pairs=pairs,absolute_correlation=stats([abs(p['correlation']) for p in pairs]))
print(json.dumps(result,indent=2))
