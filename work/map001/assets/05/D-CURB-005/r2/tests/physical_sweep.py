"""Compare actual physics / native triangle surfaces against original GLB donors. Flag manufacturing errors, not art grades."""
from pathlib import Path
import hashlib,json,struct,collections,numpy as np
r=Path(__file__).resolve().parents[1];E=r/'evidence';H=r/'host'
def glbmesh(p):
 b=p.read_bytes();nf=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+nf]);off=28+nf
 def acc(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];arity={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]
  assert not v.get('byteStride');return np.frombuffer(b,dtype=dt,count=a['count']*arity,offset=off+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,arity)
 out=[]
 for s in d['meshes'][0]['primitives']:
  v=acc(s['attributes']['POSITION']);i=acc(s['indices']).reshape(-1,3);out.append(v[i])
 return out
def native(p):
 return [np.array(s['p'])[np.array(s['i']).reshape(-1,3)]for s in json.loads(p.read_text())]
def project(T,x,t):
 q=T[:,:,[0,2]].copy();q[:,:,1]*=-1
 valid=(q[:,:,0].min(1)<=x+.0000003)&(q[:,:,0].max(1)>=x-.0000003)&(q[:,:,1].min(1)<=t+.0000003)&(q[:,:,1].max(1)>=t-.0000003);q=q[valid];T=T[valid]
 if len(q)==0:return np.nan
 dx,dt=q[:,1,0]-q[:,0,0],q[:,1,1]-q[:,0,1];ex,et=q[:,2,0]-q[:,0,0],q[:,2,1]-q[:,0,1];den=dx*et-dt*ex;den[abs(den)<1e-13]=np.nan;vx,vt=x-q[:,0,0],t-q[:,0,1];a=(vx*et-vt*ex)/den;b=(dx*vt-dt*vx)/den;ok=(a>=-2e-6)&(b>=-2e-6)&(a+b<=1.+2e-6);y=T[:,0,1]*(1-a-b)+T[:,1,1]*a+T[:,2,1]*b;return float(np.max(y[ok])) if ok.any() else np.nan
def edgecheck(T):
 area=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1);cnt=collections.Counter();direc=collections.Counter()
 for pts in np.rint(T*1e5).astype('int64'):
  for a,b in ((0,1),(1,2),(2,0)):
   u,v=tuple(pts[a]),tuple(pts[b]);k=(u,v) if u<=v else (v,u)
   if u==v:continue
   cnt[k]+=1;direc[k]+=1 if u<=v else -1
 return {'triangles':len(T),'under_1e-11_m2':int(sum(area<2e-11)),'single_edges_at_10um':int(sum(v==1 for v in cnt.values())),'edges_n2plus_at_10um':int(sum(v>2 for v in cnt.values())),'nonopposite_edges':int(sum(v!=0 for v in direc.values()))}
def truth(points,A,B): 
 g=np.array([[x,t,project(A,x,t),project(B,x,t)] for x,t in points]);ok=np.isfinite(g).all(axis=1);return len(g),int(ok.sum()),float(np.max(abs(g[ok,2]-g[ok,3]))) if ok.any() else None
doc={};fails=[]; native_stats=json.loads((E/'native.json').read_text())
for tier in ['Near','Far']:
 boxes=glbmesh(H/f'D-CURB-001-{tier}.glb')+glbmesh(H/f'D-SIDEWALK-001-{tier}.glb');raw=native(E/f'{tier}-native.json');plain=native(E/f'{tier}-undropped-control.json');rp=np.concatenate(raw);op=np.concatenate(boxes);np0=np.concatenate(plain)
 terminal=[(x,t) for x in [.0031,.016,.081,.187,.201,.245,.43,.79,1.223,1.79,1.991] for t in [.001,.023,.096,3.901,3.973,3.999]]
 seat=[(x,t) for x in [1.61,1.77,1.898] for t in [.253,.67,1.05,1.85,2.2,2.7,3.19,3.62]]
 control=[(x,t)for x in [.0031,.016,.063,.175,.202,.36,.485,.83,.908,1.25,1.46,1.82,1.995]for t in [.018,.222,.465,.72,1.011,1.313,1.75,2.001,2.357,2.982,3.328,3.728,3.983]]
 top=[(x,t,project(rp,x,t))for x in [.062,.12,.184,.20001,.208,.55,.8,1.07,1.34,1.71]for t in [1.39,1.876,2.188,2.496,2.686]]
 positions_agree={}; 
 for names,pts,X,Y in [('terminal_to_original',terminal,rp,op),('fixed_rear_to_original',seat,rp,op),('undropped_to_actual_original',control,np0,op)]:
  positions_agree[names]=truth(pts,X,Y)
 grade=[]
 for x,t,g,_ in native_stats['grades']:
  y=project(rp,x,t);grade.append([x,t,g,y,None if not np.isfinite(y) else (y-g)*1000])
 arr=np.array([k[4] for k in grade if k[4] is not None]);e1=[edgecheck(t) for t in raw];e0=[edgecheck(t) for t in boxes];p0=[edgecheck(t) for t in plain];drop=[(project(op,x,t)-project(rp,x,t))*1000 for x in [.05,.096,.144,.177,.195]for t in [1.23,1.69,2.438,2.751]]
 doc[tier]={'original_donor_sha256':{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [H/f'D-CURB-001-{tier}.glb',H/f'D-SIDEWALK-001-{tier}.glb']},'precut_stones_and_original_apron_native':positions_agree,'donor_edge_checks_by_role':e0,'native_edge_checks_by_role':e1,'uncut_negative_edge_checks_by_role':p0,'center_drop_mm_range':[float(min(drop)),float(max(drop))],'center_crown_and_apron':top,'proxy_compare_n':len(arr),'proxy_difference_mm_percentiles':np.percentile(arr,[0,5,50,95,100]).tolist(),'native_grades':grade}
 if not all(q[0]==q[1] and q[2]<.00016 for q in positions_agree.values()) or min(drop)<93.5 or max(drop)>94.5 or len(arr)<160:fails.append(tier+' grade/control fit')
 if any(e['single_edges_at_10um']>e0[i]['single_edges_at_10um']+8 for i,e in enumerate(e1)):fails.append(tier+' new single-position edges versus original')
 print(tier,'seam',positions_agree,'center',doc[tier]['center_drop_mm_range'],'edges src',[(a['single_edges_at_10um'],a['edges_n2plus_at_10um']) for a in e0],'out',[(a['single_edges_at_10um'],a['edges_n2plus_at_10um'])for a in e1],'proxy',doc[tier]['proxy_difference_mm_percentiles'])
doc['fails']=fails;doc['scope']='Exact original input GLB bytes, actual native Godot output. Edge incidence by material, including existing original bed topology; compare originals/controls, no hardware or full game claim.';(E/'physical-sweep.json').write_text(json.dumps(doc,indent=2)+'\n');print('FAIL',fails);raise SystemExit(bool(fails))
