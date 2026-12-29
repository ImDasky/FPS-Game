"""Independent written actual OBJ closed thin panel topology, physical sheet/void/seat and open-slot proof."""
from pathlib import Path
import json,sys
import numpy as np
D=Path(sys.argv[1]);J=json.loads((D/'source-dimensions.json').read_text())
def load(role):
 r=J['roles'][role];v=[];f=[];u=[];ix=[]
 for l in (D/r['file']).read_text().splitlines():
  if l.startswith('v '):v.append(list(map(float,l.split()[1:])))
  elif l.startswith('vt '):u.append(list(map(float,l.split()[1:])))
  elif l.startswith('f '):
   a=np.array([list(map(int,x.split('/'))) for x in l.split()[1:]])-1;f.append(a[:,0]);ix.append(a[:,1])
 return np.array(v),np.array(f),np.array(u),np.array(ix),r
def hits(tri,x,y):
 q=np.array([x,y]);t=tri[:,:,:2];p=t[:,0];a=t[:,1]-p;b=t[:,2]-p;den=a[:,0]*b[:,1]-a[:,1]*b[:,0];sel=abs(den)>1e-12
 d=q-p[sel];aa=a[sel];bb=b[sel];de=den[sel]
 u=(d[:,0]*bb[:,1]-d[:,1]*bb[:,0])/de;v=(aa[:,0]*d[:,1]-aa[:,1]*d[:,0])/de;ok=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)
 z=tri[sel][:,:,2];val=(z[:,0]+u*(z[:,1]-z[:,0])+v*(z[:,2]-z[:,0]))[ok]
 v=np.sort(val);groups=[]
 for x in v:
  if not groups or abs(x-groups[-1][-1])>2e-6:groups.append([x])
  else:groups[-1].append(x)
 return np.array([np.mean(g) for g in groups])
def mesh(role):
 v,f,uv,ix,r=load(role);return v[f]
rail=mesh('Rails');vent=mesh('Vent');baf=mesh('Baffles');res={}
for tier in ['Near','Far']:
 v,f,u,ix,r=load('Cassette'+tier);o=n=0;bounds=[];thin=[];seats=[];rat=[];cavity=0;parts=0
 for p,d in zip(J['actual_panels'],r['parts']):
  vv=v[o:o+d['vertices']];ff=f[n:n+d['triangles']]-o;uv=u[ix[n:n+d['triangles']]]
  assert ff.min()==0 and ff.max()==len(vv)-1
  ed=np.concatenate([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]);_,co=np.unique(np.sort(ed,axis=1),axis=0,return_counts=True);assert (co==2).all()
  assert np.array_equal(np.sort(ed[:,0].astype('i8')*len(vv)+ed[:,1]),np.sort(ed[:,1].astype('i8')*len(vv)+ed[:,0]))
  t=vv[ff];norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);assert np.linalg.norm(norm,axis=1).min()>1e-12
  vol=np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6;assert vol>0
  lo=vv.min(0);hi=vv.max(0);bounds.append((lo,hi));rat.append(vol/np.prod(hi-lo))
  a,b,l,h=p['x0'],p['x1'],p['y0'],p['y1']
  for fx,fy in [(.5,.5),(.25,.25),(.75,.25),(.25,.75),(.75,.75)]:
   z=hits(t,a+fx*(b-a),l+fy*(h-l));assert len(z)==2,(p['name'],tier,z)
   assert abs(z[1]-z[0]-.0014)<2e-6, (p['name'],tier,z)
   thin.append((z[1]-z[0])*1000)
   if not np.any((z>-.060)&(z<-.020)):cavity+=1
  for x in [a+.007,b-.007]:
   y=(l+h)/2
   z=hits(t,x,y);ra=hits(rail,x,y)
   assert len(z)>=4 and len(ra)>=2,(p['name'],tier,z,ra)
   dist=abs(z.min()-ra.max())*1000;seats.append(dist);assert dist<.003,(p['name'],tier,dist,z,ra)
  o+=len(vv);n+=len(ff);parts+=1
 assert o==len(v) and n==len(f) and parts==12
 overlap=0;gap=99
 for i,(lo,hi) in enumerate(bounds):
  for l,h in bounds[i+1:]:
   g=np.maximum(lo-h,l-hi)
   if (g<1e-7).all():overlap+=1
   else:gap=min(gap,float(g.max()))
 assert overlap==0 and gap>.011
 res[tier]=dict(closed_panels=parts,actual_triangles=len(f),actual_sheet_thickness_station_count=len(thin),actual_sheet_thickness_min_max_mm=[min(thin),max(thin)],empty_rear_cavity_station_count=cavity,actual_seat_stations=len(seats),max_rail_to_return_seat_gap_mm=max(seats),panel_volume_to_solid_bounds_min_max=[min(rat),max(rat)],pairwise_conservative_AABB_overlaps=overlap,min_panel_head_separation_mm=gap*1000)
holes=0;webs=0
for q in J['actual_vent_slots']:
 x=(q['x0']+q['x1'])/2;y=(q['y0']+q['y1'])/2
 if len(hits(vent,x,y))==0:holes+=1
for q in J['actual_vent_webs']:
 x=(q['x0']+q['x1'])/2;y=(q['y0']+q['y1'])/2
 z=hits(vent,x,y)
 if len(z)==2 and abs(z[1]-z[0]-.002)<2e-6:webs+=1
assert holes==len(J['actual_vent_slots']) and webs==len(J['actual_vent_webs'])
print(json.dumps(dict(scope="Actual written closed sheet volume and real material-thickness ray intersections, empty rear cavity, actual rail-to-lip source seat, separate actual grille holes and metal webs. Not a real-world construction calculation or native GPU claim.",panels=res,actual_written_open_slots=holes,actual_written_closed_vent_webs=webs),indent=2))
