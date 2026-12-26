"""Read the actual asphalt triangles. Find broken top outline and lower return, with no model function/texture sampling."""
from pathlib import Path
import json,numpy as np,hashlib
r=Path(__file__).resolve().parents[1];E=r/'evidence'
def edges(t,document):
 d=document[0];a=np.asarray(d['p'],float)[np.asarray(d['i']).reshape(-1,3)];ds=a[:,:,2]+t;n=-np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);n/=np.maximum(1e-20,np.linalg.norm(n,axis=1))[:,None]
 useful=(ds.min(1)<0)&(ds.max(1)>0)&(a[:,:,0].mean(1)>1.07)&(a[:,:,0].mean(1)<1.36)&(a[:,:,1].min(1)>-.10)
 pts=[];up=[]
 for tr,dv,norm in zip(a[useful],ds[useful],n[useful]):
  for ii,jj in ((0,1),(1,2),(0,2)):
   if dv[ii]*dv[jj]<0:
    q=tr[ii]+(tr[jj]-tr[ii])*(-dv[ii]/(dv[jj]-dv[ii]));pts.append(q[:2])
    if norm[1]>.987:up.append(q[:2])
 pts=np.array(pts);up=np.array(up);top=up[up[:,0].argmax()];below=pts[(pts[:,1]<top[1]-.0022)&(pts[:,1]>top[1]-.0235)]
 return [float(top[0]),float(top[1]),float(below[:,0].max()) if len(below) else None]
out={};fail=[];stations=[.793,.8292,.8427,.8513,.8604,.869,.8774,.8819,.8923,.8974,.9058,.913,.9219,.9301,.9678,1.287]
for tier in ['Near','Far']:
 actual=json.loads((E/f'{tier}-native.json').read_text());old=json.loads((E/f'{tier}-no-breakout.json').read_text());rows=[]
 for t in stations:
  x=edges(t,actual);y=edges(t,old);rows.append({'station_m':t,'top_x_mm':1000*x[0], 'old_top_x_mm':1000*y[0], 'missing_top_mm':1000*(y[0]-x[0]), 'real_lower_shelf_beyond_broken_top_mm':None if x[2] is None else 1000*(x[2]-x[0]),'control_lower_shelf_beyond_intact_top_mm':None if y[2] is None else 1000*(y[2]-y[0])})
 affected=[z for z in rows if .855<z['station_m']<.91];untouched=[z for z in rows if not .831<z['station_m']<.923]
 mx=max(z['missing_top_mm'] for z in affected);shelf=max(z['real_lower_shelf_beyond_broken_top_mm'] for z in affected)
 un=max(abs(z['missing_top_mm']) for z in untouched)
 if not (26<mx<34 and 20<shelf<33 and un<.02):fail.append(tier)
 out[tier]={'sections':rows,'maximum_missing_top_mm':mx,'remaining_lower_shelf_beyond_top_mm':shelf,'unaffected_max_difference_mm':un}
out['fails']=fail;out['scope']='actual native triangle-plane intersections, matched no-breakout geometry. No texture-based inference, subjective appearance, or game GPU claims.';(E/'physical-breakout.json').write_text(json.dumps(out,indent=2)+'\n');print([(n,out[n]['maximum_missing_top_mm'],out[n]['remaining_lower_shelf_beyond_top_mm'],out[n]['unaffected_max_difference_mm']) for n in ('Near','Far')],fail)
raise SystemExit(bool(fail))
