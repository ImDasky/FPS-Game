"""Unpacked actual Godot ArrayMesh ray tests; thresholds in mm. The control keeps the torn ink/outline
and thickness. Signed edge counts are per material assembly, not cancelled against accidental touching bodies."""
from pathlib import Path
from collections import defaultdict
import sys,json,hashlib,numpy as np
import profile as g
p,o=map(Path,sys.argv[1:]);native=json.loads((p/'native.json').read_text());sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
group={'prime':{'PrimerField','PrimerRim'},'lime':{'MineralCut','LimeBody'},'finish':{'PaintFace','PaintReverse','PaintFilmEdge'}}
points={}
for name,T,D in [('lifted',np.arange(189.3,220,2.77),[.5,1.7,3.,4.2]),('bonded',np.arange(73.2,139.,3.45),[.5,2.1,6.]),('secondary',np.arange(29.9,39,1.75),[.5,1.7]),('primer_shelf',np.arange(5.2,357,5.88),[-.6]),('exposed_inside',np.arange(5.2,356,5.88),[-5.5])]:
 pts=[]
 for th in T:
  t=np.deg2rad(th);u=np.array([np.cos(t),np.sin(t)])
  for d in D:pts.append((g.C+(g.ring(t)+d)*u).tolist())
 points[name]=pts
def loads(tier):
 f=p/(tier+'.json');want=next(v for v in native['meshes'] if v['tier']==tier);assert sha(f)==want['native_array_sha256']
 ge={s:defaultdict(int) for s in group};co={s:defaultdict(int) for s in group};a={};dn={}
 for surf in json.loads(f.read_text()):
  k=surf['role'];v=np.array(surf['p'])*1000;tri=v[surf['indices']];vs=np.round(v*1e5).astype(int);idx=np.array(surf['indices']);cl=next(n for n,b in group.items() if k in b)
  for t in idx:
   for i,j in [(0,1),(1,2),(2,0)]:
    aa=tuple(vs[t[i]].tolist());bb=tuple(vs[t[j]].tolist());ft=(aa,bb) if aa<bb else (bb,aa);ge[cl][ft]+=1 if aa<bb else -1;co[cl][ft]+=1
  a[k]=tri
 q={k:{'oriented_edges':len(ge[k]),'wrong_oriented':sum(x!=0 for x in ge[k].values()),'not_exactly_two':sum(x!=2 for x in co[k].values())} for k in ge}
 return a,q
def ray(tri,xy):
 pt=np.array(xy);T=tri[(tri[:,:,:2].min(1)<=pt+1e-6).all(1)&(tri[:,:,:2].max(1)>=pt-1e-6).all(1)]
 if not len(T):return []
 a=T[:,0];b=T[:,1]-a;c=T[:,2]-a;v=pt-a[:,:2];det=b[:,0]*c[:,1]-b[:,1]*c[:,0];o=np.abs(det)>1.e-9
 u=(v[:,0]*c[:,1]-v[:,1]*c[:,0])/np.where(o,det,1);w=(b[:,0]*v[:,1]-b[:,1]*v[:,0])/np.where(o,det,1);o &= (u>=-1.e-5)&(w>=-1.e-5)&(u+w<=1.00001)
 return sorted(set(np.round((a[:,2]+b[:,2]*u+c[:,2]*w)[o],6).tolist()))
def stat(q):return [float(x) for x in np.percentile(q,[0,50,100])]
report={};bounds={}
for tier in ['near','far','bonded_control']:
 mesh,closed=loads(tier);res={}
 for kind,pts in points.items():
  air=[];coat=[];primer=[];bare=[];skin_hits=0
  for xy in pts:
   values={k:ray(mesh[k],xy) for k in ['PaintFace','PaintReverse','PrimerField','LimeBody']};skin_hits+=bool(values['PaintFace']);bare.extend(values['LimeBody'])
   if values['PrimerField']:primer.append(max(values['PrimerField']))
   if values['PaintFace'] and values['PaintReverse']:
    coat.append(max(values['PaintFace'])-max(values['PaintReverse']))
    if values['PrimerField']:air.append(max(values['PaintReverse'])-max(values['PrimerField']))
  res[kind]={'count':len(pts),'got_skin':skin_hits,'got_lime':len(bare),'air_min_med_max_mm':stat(air) if air else None,'film_thickness_min_med_max_mm':stat(coat) if coat else None,'primer_height_range_mm':stat(primer) if primer else None,'substrate_elevation_mm':stat(bare)}
 report[tier]={'native_sha':sha(p/(tier+'.json')),'closed_components':closed,'rays':res}
o.with_name('diagnostic-current-returned-skin.json').write_text(json.dumps(report,indent=2)+'\n')
assert all(all(v['wrong_oriented']==0 and v['not_exactly_two']==0 for v in t['closed_components'].values()) for t in report.values()),report
for tier in ['near','far']:
 a=report[tier]['rays'];ctl=report['bonded_control']['rays']
 for k in ['lifted','bonded','secondary']:assert a[k]['got_skin']==a[k]['count'] and a[k]['film_thickness_min_med_max_mm'][0]>.10
 assert a['lifted']['air_min_med_max_mm'][1]>.7 and a['lifted']['air_min_med_max_mm'][2]>1.5
 assert max(abs(v) for v in a['bonded']['air_min_med_max_mm'])<.015 and a['secondary']['air_min_med_max_mm'][1]>.20
 assert max(abs(v) for v in ctl['lifted']['air_min_med_max_mm'])<.015
 assert a['primer_shelf']['got_skin']==0 and a['primer_shelf']['primer_height_range_mm'] and a['exposed_inside']['got_skin']==0 and not a['exposed_inside']['primer_height_range_mm']
out={'id':'K-PLASTER-004','run':'Independent vertical intersections on actual Godot returned triangles in all 3 material bodies. Signed film to primer air and physical thickness. Negative control remains 3 bodies with proper rim and color. No inferred GPU/map grade.','point_sets':points,'actual':report,'pass':True};o.write_text(json.dumps(out,indent=2)+'\n');print(sha(o),[(k,v['rays']['lifted']['air_min_med_max_mm'],v['rays']['lifted']['film_thickness_min_med_max_mm']) for k,v in report.items()])
