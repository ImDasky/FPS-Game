"""On the actual OBJ triangles, demonstrate/deny a real re-entrant fracture lip, not shading or a fitted depth map.
The old asset remains an independent negative. Ray scan coordinates and pass/fail witnesses are retained for engine replay."""
from pathlib import Path
import numpy as np, json, hashlib, os, collections
P=Path(__file__).resolve().parents[1]; O=Path(os.environ.get('BRACKEN_ORIGINAL',str(P.parent/('r2'if(P.parent/'r2/production').is_dir()else'Bracken')/'production')))
def mesh(p):
 v=[];f=[];uv=[];u=[]
 for row in p.read_text().splitlines():
  if row.startswith('v '):v.append(list(map(float,row[2:].split())))
  if row.startswith('vt '):uv.append(list(map(float,row[3:].split())))
  if row.startswith('f '):
   ix=row[2:].split();f.append([int(x.split('/')[0])-1 for x in ix]);u.append([int(x.split('/')[1])-1 for x in ix])
 v=np.array(v);f=np.array(f);tri=v[f];tuv=np.array(uv)[np.array(u)];d=tuv[:,1]-tuv[:,0];e=tuv[:,2]-tuv[:,0];ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
 edges=collections.Counter((min(a,b),max(a,b))for t in f for a,b in zip(t,np.roll(t,-1)))
 directed=collections.Counter((int(a),int(b))for t in f for a,b in zip(t,np.roll(t,-1)))
 return {'points':v,'f':f,'t':tri,'metrics':{'triangles':len(f),'area_positive_all':bool((ar>1e-14).all()),'uv_positive_all':bool((abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])>1e-12).all()),'closed_edges':all(c==2 for c in edges.values()),'opposite_winding_all':all(directed[(a,b)]==directed[(b,a)]for a,b in directed),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}}
def yzhits(tri,y,z):
 a=tri[:,0];d=tri[:,1]-a;e=tri[:,2]-a;det=d[:,1]*e[:,2]-d[:,2]*e[:,1];ok=abs(det)>1e-17;ii=np.where(ok)[0];dy=y-a[ii,1];dz=z-a[ii,2];u=(dy*e[ii,2]-dz*e[ii,1])/det[ii];v=(d[ii,1]*dz-d[ii,2]*dy)/det[ii];good=(u>=-5e-7)&(v>=-5e-7)&(u+v<1.0000005);ii=ii[good];xs=np.sort(a[ii,0]+u[good]*d[ii,0]+v[good]*e[ii,0]);seen=[]
 for x in xs:
  if x>.04 and (not seen or x-seen[-1]>.000001):seen.append(float(x))
 return seen
out={}
for t in ('Near','Far'):
 new=mesh(P/'production/meshes'/f'{t}_Body.obj');old=mesh(O/'meshes'/f'{t}_Body.obj');w=json.load(open(P/'proof'/f'new-bed-design-{t}.json'))['ordered_boundary']
 ti=new['t'];before=old['t'];front=ti[ti[:,:,0].max(axis=1)>.04];control=before[before[:,:,0].max(axis=1)>.04];allprobe=[];triples=[]
 for j in range(len(w)):
  a=w[j];b=w[(j+1)%len(w)]
  for g in (.20,.35,.5,.65,.80):
   o=np.array(a['outer'])*(1-g)+np.array(b['outer'])*g;inn=np.array(a['inner'])*(1-g)+np.array(b['inner'])*g
   for h in (.25,.45,.65,.82):
    pt=o*(1-h)+inn*h;ys,zs=pt[1:];lh=yzhits(front,ys,zs);neg=yzhits(control,ys,zs);allprobe.append((len(lh),len(neg)))
    if len(lh)==3 and len(neg)==1 and min(np.diff(lh))>.000035:
     triples.append({'y_z':pt[1:].tolist(),'real_x_mm':(np.array(lh)*1000).tolist(),'old_x_mm':(np.array(neg)*1000).tolist(),'edge':j,'u':g,'fraction':h})
 # Spread native replay points across the confirmed crest; do not cherry-pick eight rays at one place.
 groups={e:sorted([q for q in triples if q['edge']==e],key=lambda q:-min(np.diff(q['real_x_mm']))) for e in sorted({q['edge']for q in triples})};spread=[]
 for rank in range(max(map(len,groups.values()),default=0)):
  for edge,G in groups.items():
   if rank<len(G):spread.append(G[rank])
  if len(spread)>=8:break
 weld=np.asarray(w[4]['outer']);weld_new=1000*np.linalg.norm(new['points']-weld,axis=1).min();weld_old=1000*np.linalg.norm(old['points']-weld,axis=1).min()
 if t=='Near':assert weld_old<.0001 and weld_new<.0001 and w[4]['inner']==w[4]['outer'],(weld_old,weld_new)
 shared=len(set(map(tuple,new['points'])).intersection(set(map(tuple,old['points']))))
 # Count original body points retained outside the intentional 27x13 mm fracture work-window.
 oldv=old['points'];newv=set(map(tuple,new['points']));masked=oldv[(oldv[:,0]>.04)&((oldv[:,1]<.014)|(oldv[:,1]>.030)|(oldv[:,2]<-.008)|(oldv[:,2]>.009))];out[str(t)]={'old':old['metrics'],'new':new['metrics'],'unchanged_position_count':shared,'old_total_positions':len(oldv),'old_positions_outside_fracture_window':len(masked),'original_outside_positions_retained':sum(tuple(q)in newv for q in masked),'challenge_count':len(allprobe),'actual_three_x_crossings_with_old_single_and_each_gap_gt_0_035mm':len(triples),'positive_sites_per_polygon_return':{k:len(v)for k,v in groups.items()},'tip_xyz':weld.tolist(),'nearest_original_and_new_vertices_to_tip_mm':[weld_old,weld_new],'selected_eight':spread[:8]}
 print(t,out[t]['new'],len(triples),out[t]['original_outside_positions_retained'],len(masked))
assert all(d['new']['opposite_winding_all'] and d['new']['closed_edges'] and d['new']['area_positive_all'] and d['new']['uv_positive_all'] and d['actual_three_x_crossings_with_old_single_and_each_gap_gt_0_035mm']>=8 for d in out.values())
(P/'proof/physical-bed-receipt.json').write_text(json.dumps(out,indent=2)+'\n')
