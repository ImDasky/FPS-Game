from pathlib import Path
import numpy as np,json,hashlib
D=Path(__file__).resolve().parents[1];j=json.loads((D/'native/geometry.json').read_text())
source={}
for tier,r in j['roles'].items():
 v=[];u=[];f=[];ft=[]
 for l in (D/'native'/r['file']).read_text().splitlines():
  if l.startswith('v '):v.append([float(x) for x in l.split()[1:]])
  if l.startswith('vt '):u.append([float(x) for x in l.split()[1:]])
  if l.startswith('f '):
   rr=[list(map(int,x.split('/')))for x in l.split()[1:]];f.append([x[0]-1 for x in rr]);ft.append([x[1]-1 for x in rr])
 v=np.array(v);u=np.array(u);f=np.array(f);ft=np.array(ft)
 vi=fi=0;by={}
 for c in r['components']:
  n=c['vertices']//2;ids=np.arange(fi,fi+c['triangles']);front=ids[np.all(f[ids]>=vi+n,axis=1)]
  front=front[np.all(f[front]<vi+2*n,axis=1)]
  vv=v[f[front]];uv=u[ft[front]]
  area=np.linalg.norm(np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]),axis=1).sum()/2
  norm=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]).sum(0);norm/=np.linalg.norm(norm)
  m=c['name'].rsplit('_',2)[0]
  by.setdefault(m,[]).append({'p':vv.reshape(-1,3),'uv':uv.reshape(-1,2),'area':area,'normal':norm,'comp':c['name']})
  vi+=2*n;fi+=c['triangles']
 source[tier]=by
assert source['Near'].keys()==source['Far'].keys()
rows=[]
for m in sorted(source['Near']):
 large={tier:max(source[tier][m],key=lambda x:x['area'])for tier in ['Near','Far']}
 a,b=large['Near'],large['Far']
 # Compare actual shared grain coordinate in the far primary plane; near/far surfaces may have slightly different
 # polygon contours but common physical coordinates and grain phase. Fit actual current source UV in same 2D metric axes.
 g=np.array([0.,1.,0.]) if 'stile' in m else np.array([1.,0.,0.]);n=b['normal'];c=np.cross(g,n);c/=np.linalg.norm(c)
 def data(x):
  return np.column_stack([x['p']@c,x['p']@g,np.ones(len(x['p']))])
 A=data(a);B=data(b)
 wa=np.linalg.lstsq(A,a['uv'],rcond=None)[0];wb=np.linalg.lstsq(B,b['uv'],rcond=None)[0]
 # Compare full primary actual near samples against far affine UV evaluation at the same physical coordinates.
 d=np.max(np.abs(A@wa-A@wb));fit=np.max(np.abs(A@wa-a['uv']))
 rows.append({'member':m,'near_main_plane':a['comp'],'far_main_plane':b['comp'],'actual_near_projection_fit_max':float(fit),'near_far_physical_same_coordinate_uv_phase_max':float(d),'pixels_at_2k':float(d*2048)})
maxd=max(r['near_far_physical_same_coordinate_uv_phase_max'] for r in rows)
assert maxd<1e-5,maxd
(D/'checks/principal-near-far-UV-phase.json').write_text(json.dumps({'scope':'Actual source largest physical grain face per original member, matched same physical coordinate across Near/Far using shared far-plane axes. Full original positions unchanged; near small bevel facets may differ physically.','members':len(rows),'maximum_phase_error_UV':maxd,'maximum_phase_error_pixels_at_2k':maxd*2048,'rows':rows},indent=2)+'\n')
print('Same actual physical-coordinate principal Near/Far UV phase pixels',maxd*2048,'44 members')
