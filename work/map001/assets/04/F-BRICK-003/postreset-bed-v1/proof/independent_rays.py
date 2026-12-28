"""Parallel finite-ray intersections on the shipped OBJ and deliberately flattened nonproduction control. Double precision, per-triangle projected barycentric solve; not Godot's helper."""
from pathlib import Path
import json, hashlib, numpy as np
P=Path(__file__).resolve().parents[1];w=json.loads((P/'proof/design-witnesses.json').read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):
 v=[];f=[];u=[];n=[];uv=[]
 for r in p.read_text().splitlines():
  a=r.split();
  if not a:continue
  if a[0]=='v':v.append(list(map(float,a[1:])))
  if a[0]=='vt':u.append(list(map(float,a[1:])))
  if a[0]=='vn':n.append(list(map(float,a[1:])))
  if a[0]=='f':f.append([int(t.split('/')[0])-1 for t in a[1:]]);uv.append([int(t.split('/')[1])-1 for t in a[1:]])
 t=np.array(v)[np.asarray(f)];uv=np.array(u)[np.array(uv)];a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];uvarea=abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])/2;cross=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);norm=np.asarray(n);assert (np.linalg.norm(cross,axis=1)>1e-16).all() and np.isfinite(t).all() and np.isfinite(uv).all()
 return t,{'sha256':sha(p),'faces':len(t),'UV_zero_area_face_count':int((uvarea<1e-12).sum()),'UV_coverage_extent':[uv.min((0,1)).tolist(),uv.max((0,1)).tolist()],'min_normal_length':float(np.linalg.norm(norm,axis=1).min()),'max_normal_length':float(np.linalg.norm(norm,axis=1).max())}
def hit(t,axis,loc):
 cols=[i for i in range(3) if i!=axis];t0=t[:,0,cols];aa=t[:,1,cols]-t0;bb=t[:,2,cols]-t0;dd=loc-t0
 det=aa[:,0]*bb[:,1]-aa[:,1]*bb[:,0];ok=np.abs(det)>1e-15;ii=np.nonzero(ok)[0];det=det[ok];a=aa[ok];b=bb[ok];d=dd[ok];u=(d[:,0]*b[:,1]-d[:,1]*b[:,0])/det;v=(a[:,0]*d[:,1]-a[:,1]*d[:,0])/det;mask=(u>=-2e-6)&(v>=-2e-6)&(u+v<=1+2e-6);ind=ii[mask];out=t[ind,0,axis]+u[mask]*(t[ind,1,axis]-t[ind,0,axis])+v[mask]*(t[ind,2,axis]-t[ind,0,axis]);return np.unique(np.round(out,10))
res={};qa={}
for tier in ['Near','Far','flat']:
 base=P/'proof/flat-mesh' if tier=='flat' else P/'production/meshes';pref='Near' if tier=='flat' else tier
 ms={}
 for k in ['Body','Glaze']:
  ms[k],qa[tier+k]=load(base/f'{pref}_{k}.obj')
 p=ms['Body'];zg=ms['Glaze'];por=[]
 for item in w['pores'][:3 if tier=='Far' else 6]:
  yz=np.array(item['center_yz']);vals=[hit(p,0,np.array(q)).max() for q in item['ring_yz']];center=hit(p,0,yz).max();por.append(round((sorted(vals)[len(vals)//2]-center)*1000,4))
 depth=[];missing=[];seat=[]
 for q in w['coat']:
  xy=np.array([q['intact_x'],q['y']]);g=hit(zg,2,xy);b=hit(p,2,xy);depth.append(round((g.max()-g.min())*1000,4));seat.append(round((g.min()-b.max())*1000,4));xy[0]=q['chip_x'];missing.append({'clay':hit(p,2,xy).size,'glaze':hit(zg,2,xy).size})
 contacts=[round(float(hit(p,1,np.array([x,z])).min())*1000,5) for x in [-.060,-.030,0,.032,.050] for z in [-.017,0,.018]]
 res[tier]={'true_fracture_vs_ring_mm':por,'intact_glaze_thickness_mm':depth,'glaze_embedded_in_stock_mm':seat,'deliberately_lost_glaze':missing,'actual_base_contact_mm':contacts,'broken_overhang_mm':round(float(hit(p,1,np.array([.056,.018])).min())*1000,5)}
 if tier!='flat':
  assert min(por)>.31,(tier,'pore depths',por)
  assert all(i['glaze']==0 and i['clay']>=2 for i in missing),(tier,'chip rays',missing)
  assert max(abs(v) for v in contacts)<.001,(tier,'contact',contacts)
  assert res[tier]['broken_overhang_mm']>.35,(tier,'broken corner must not be invisible full rectangular support',res[tier]['broken_overhang_mm'])
 else:assert max(abs(v) for v in por)<.001
native=json.loads((P/'proof/actual-native-shared-final-a.json').read_text());dif=[abs(a-b) for tier in ['Near','Far'] for a,b in zip(res[tier]['true_fracture_vs_ring_mm'],native['data'][tier]['actual_center_vs_ring_pore_depth_mm'])]
result={'scope':'Unscaled metric, original OBJ doubles; ordinary ray test independent of the Godot helper. Non-delivered archived-R2 geometry with its cap flattened is the pore-negative control; original unflattened R2 is the separate bed-negative control. Preflight Godot metre-helper zeros were fixed epsilon / small projected triangle area, NOT fixed by changing geometry; identical source has physical pores.','maximum_native_vs_original_depth_difference_mm':max(dif),'results':res,'actual_input_mesh_checks':qa};(P/'proof/actual-matched-independent-rays.json').write_text(json.dumps(result,indent=2)+'\n');print({k:a['true_fracture_vs_ring_mm'] for k,a in res.items()},max(dif));print({k:a['UV_zero_area_face_count'] for k,a in qa.items()});
