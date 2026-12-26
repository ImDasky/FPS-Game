"""Read Godot's actual generated Arrays; verify geometry and controls without running the source's height function."""
from pathlib import Path
from collections import Counter
import json,numpy as np,hashlib
r=Path(__file__).resolve().parents[1]; ev=r/'evidence'
def read(t,n):return json.loads((ev/f'{t}-{n}.json').read_text())
def surfaces(items):
 return [np.asarray(s['p'],float)[np.asarray(s['i'],int).reshape(-1,3)] for s in items]
def positive_intersection(T,x,t):
 # Godot clockwise winding, t=-world_z. Find first top surface without knowing factory's shape function.
 q=T[:,:,[0,2]].copy();q[:,:,1]*=-1
 minxy=q.min(1);maxxy=q.max(1);a=(minxy[:,0]<=x+1e-9)&(maxxy[:,0]>=x-1e-9)&(minxy[:,1]<=t+1e-9)&(maxxy[:,1]>=t-1e-9);T=T[a];q=q[a]
 if len(q)==0:return float('nan')
 ax=q[:,0,0];at=q[:,0,1];bx=q[:,1,0]-ax;bt=q[:,1,1]-at;cx=q[:,2,0]-ax;ct=q[:,2,1]-at;den=bx*ct-bt*cx
 den[np.abs(den)<1e-13]=np.nan;u=((x-ax)*ct-(t-at)*cx)/den;v=(bx*(t-at)-bt*(x-ax))/den
 ok=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7);h=T[:,0,1]*(1-u-v)+T[:,1,1]*u+T[:,2,1]*v
 return float(max(h[ok])) if ok.any() else float('nan')
doc={};fails=[]
for tier in ['Near','Far']:
 native=read(tier,'native');T=surfaces(native);M=surfaces(read(tier,'macro-only'));Z=surfaces(read(tier,'no-hard-lip'));allT=np.concatenate(T);cr=np.cross(allT[:,1]-allT[:,0],allT[:,2]-allT[:,0]);double_area=np.linalg.norm(cr,axis=1)
 # Pair position keys independently of generated normal/UV seams.
 edges=Counter();direct=Counter()
 for tri in np.rint(allT*1e6).astype('int64'):
  for aa,bb in ((0,1),(1,2),(2,0)):
   a=tuple(tri[aa]);b=tuple(tri[bb]);k=(a,b) if a<=b else (b,a);edges[k]+=1;direct[k]+=1 if a<=b else -1
 top=allT.reshape(-1,3);x,y,z=top.T;mask=((x<1e-8)|(x>2-1e-8)|(z>-.00000001)|(z<-2+.00000001))&(y>-.1)
 per=np.abs(y[mask]);sides=T[0];dv=abs(sides[:,:,0].mean(1)-1.23)<.15;dd=-np.cross(sides[:,1]-sides[:,0],sides[:,2]-sides[:,0]);ln=np.linalg.norm(dd,axis=1);vertical=dd[:,0]/np.maximum(1e-15,ln)>.75;lipfaces=sides[dv&vertical&(sides[:,:,1].mean(1)>-.08)]
 # For each through-section intersect that vertical lip's actual triangles; independently compare a matching flat control.
 def sections(tris):
  res=[]
  for t in [.23,.39,.53,.72,.817,.94,1.03,1.20,1.32,1.47,1.61,1.76]:
   pts=[]
   for tr in tris:
    distances=tr[:,2]+t
    for j,k in [(0,1),(1,2),(2,0)]:
     if distances[j]*distances[k]<0:
      pts.append(tr[j]+(tr[k]-tr[j])*(-distances[j])/(distances[k]-distances[j]))
   if pts:
    p=np.array(pts);lo=p[p[:,1].argmin()];hi=p[p[:,1].argmax()];res.append([t,float((hi[1]-lo[1])*1000),float((hi[0]-lo[0])*1000)])
  return res
 secs=sections(lipfaces)
 zt=Z[0];d=-np.cross(zt[:,1]-zt[:,0],zt[:,2]-zt[:,0]);zz=zt[(abs(zt[:,:,0].mean(1)-1.23)<.15)&(d[:,0]/np.maximum(1e-16,np.linalg.norm(d,axis=1))>.75)&(zt[:,:,1].mean(1)>-.08)]
 vals=[];unchanged=[]
 for xx in [1.36,1.42,1.51,1.62,1.74,1.82,1.88]:
  for tt in [.17,.36,.61,.84,1.04,1.29,1.52,1.74]:
   h=positive_intersection(T[1],xx,tt);m=positive_intersection(M[1],xx,tt);vals.append([xx,tt,h,m,(h-m)*1000])
 for xx in [.12,.61,1.05,1.11]:
  for tt in [.14,.46,.78,1.05,1.38,1.69]:
   h=positive_intersection(T[0],xx,tt);m=positive_intersection(M[0],xx,tt);unchanged.append(abs(h-m))
 signed=-np.einsum('ij,ij->i',allT[:,0],np.cross(allT[:,1],allT[:,2])).sum()/6
 topsoil=T[1];ground=np.vstack(topsoil);minh=float(ground[ground[:,1]>-.13,1].min());vals=np.array(vals)
 row={'triangles_by_role':[len(a) for a in T],'area_degenerate_count':int(sum(double_area<1e-10)),'edge_incidences_not_two':sum(k!=2 for k in edges.values()),'edges_opposite_direction_fail':sum(v!=0 for v in direct.values()),'closed_signed_volume_m3':float(signed),'perimeter_vertex_observations':len(per),'fixed_top_perimeter_max_error_m':float(per.max()),'scanned_grade_depths':vals.tolist(),'physical_scan_delta_mm_range':[float(vals[:,4].min()),float(vals[:,4].max())],'sites_over_point_two_mm':int(sum(abs(vals[:,4])>.2)),'asphalt_sites_unchanged':len(unchanged),'asphalt_delta_max_m':max(unchanged),'actual_soil_lowest_mm':1000*minh,'through_lip_sections_at_station_depth_undercut_mm':secs,'zero_lip_control_sections':len(sections(zz)),'scale_bounds_m':[top.min(0).tolist(),top.max(0).tolist()]}
 if row['area_degenerate_count'] or row['edge_incidences_not_two'] or row['edges_opposite_direction_fail'] or not (.43<signed<.55) or row['fixed_top_perimeter_max_error_m']>.000001 or row['sites_over_point_two_mm']<36 or row['asphalt_delta_max_m']>1e-8 or len(secs)<10 or row['zero_lip_control_sections']!=0:fails.append(tier)
 doc[tier]=row
doc['pass']=not fails;doc['fails']=fails;doc['scope']='Actual Godot readback, zero-lip & zero-scan controls no material reassignment. Does not verify subjective art quality/render budgets.';(ev/'actual-geometry.json').write_text(json.dumps(doc,indent=2)+'\n')
for name in ['Near','Far']:
 d=doc[name];print(name, d['triangles_by_role'],d['area_degenerate_count'],d['edge_incidences_not_two'],d['edges_opposite_direction_fail'],d['closed_signed_volume_m3'],d['physical_scan_delta_mm_range'],d['sites_over_point_two_mm'],len(d['through_lip_sections_at_station_depth_undercut_mm']),d['zero_lip_control_sections'])
print('fail',fails);raise SystemExit(bool(fails))
