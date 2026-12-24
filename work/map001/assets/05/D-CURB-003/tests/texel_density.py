from pathlib import Path
import json, numpy as np,sys
r=Path(__file__).resolve().parents[1];g=json.loads((r/'receiver/runtime/curb-receiving-meshes.json').read_text());report={}
for name in ['candidate','straightA']:
 s=g[name][0];p=np.array(s['p']);u=np.array(s['u']);ix=np.array(s['ix']).reshape(-1,3);f=p[ix];uv=u[ix];n=-np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]);na=np.linalg.norm(n,axis=1);n=n/na[:,None];center=f.mean(axis=1);vis=(n[:,1]>.56)&(center[:,1]>.002)&(np.abs(n[:,2])<.18)
 if name=='candidate':vis &= (-center[:,2]>1.55)&(-center[:,2]<2.45)
 x=f[:,1]-f[:,0];y=f[:,2]-f[:,0];ux=uv[:,1]-uv[:,0];uy=uv[:,2]-uv[:,0];den=ux[:,0]*uy[:,1]-ux[:,1]*uy[:,0];valid=vis&(np.abs(den)>1e-10)
 du=(x[valid]*uy[valid,1,None]-y[valid]*ux[valid,1,None])/den[valid,None]
 dv=(-x[valid]*uy[valid,0,None]+y[valid]*ux[valid,0,None])/den[valid,None]
 report[name]={'sample_triangles':int(valid.sum()),'along_m_per_atlas_uv_p0_10_50_90_100':np.percentile(np.linalg.norm(du,axis=1),[0,10,50,90,100]).tolist(),'across_m_per_atlas_uv_p0_10_50_90_100':np.percentile(np.linalg.norm(dv,axis=1),[0,10,50,90,100]).tolist(),'texel_pitch_if_undeformed_m':1/1024}
report['basis']='Actual native geometry and native UV0, 1024px stone atlas; visible top-facing curved shoulder at local 1.55–2.45m. Compare existing full-height stone upper profiles. Percentiles over component triangles, not a screen-space statistical score.';q=r/'evidence'/('texel-density-'+(sys.argv[1] if len(sys.argv)>1 else 'current')+'.json');q.write_text(json.dumps(report,indent=2)+'\n');print(report['candidate'])
