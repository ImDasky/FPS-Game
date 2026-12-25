"""Measure genuine triangles from the native Godot source, rather than declared design fields; checks negative controls and deliberate removals."""
import json,numpy as np,sys,itertools,math
from pathlib import Path
from functools import lru_cache
p=Path(sys.argv[1]);W=1.248;H=1.224;labels=['Bottom','Right','Top','Left'];off=lambda q,xy:float(np.dot(q,xy))
@lru_cache(None)
def tri(level,part):
 d=json.loads((p/(level+'-'+part+'.readback.json')).read_text());return np.array(d['p'])[np.array(d['idx']).reshape(-1,3)]
def cuts(level,part,axis,virt):
 t=tri(level,part);dims=[i for i in range(3) if i!=axis];a=t[:,0][:,dims];b=t[:,1][:,dims]-a;c=t[:,2][:,dims]-a;v=np.asarray(virt)-a
 cross=lambda q,s:q[:,0]*s[:,1]-q[:,1]*s[:,0]
 det=cross(b,c);ok=np.abs(det)>1.e-13;inv=np.zeros(len(t));inv[ok]=1/det[ok];s=cross(v,c)*inv;u=cross(b,v)*inv;ok&=(s>=-1.3e-7)&(u>=-1.3e-7)&(s+u<=1.00000013)
 z=t[:,0,axis]+s*(t[:,1,axis]-t[:,0,axis])+u*(t[:,2,axis]-t[:,0,axis]);return np.unique(np.round(z[ok],7))
corn=np.array([[0,0],[W,0],[W,H],[0,H]]);toward=np.array([[1,1],[-1,1],[-1,-1],[1,-1]])/math.sqrt(2)
def xy(i,d,t):
 ends=corn+toward*d*math.sqrt(2);return ends[i]*(1-t)+ends[(i+1)%4]*t
def center_bounds(z,mid):
 z1=z[z<mid];z2=z[z>mid];return float(z1.max()),float(z2.min())
def info(a):return {'n':len(a),'min':float(np.min(a)),'max':float(np.max(a)),'mean':float(np.mean(a))}
report={}
for L in ['Near','Far']:
 covers=[]
 for i in range(4):
  diag=toward[i];pn=np.array([-diag[1],diag[0],0]);pa=np.array([diag[0],diag[1],0]);org=np.r_[corn[i],0]
  cs=[]
  for k in [i,(i-1)%4]:
   src=tri(L,labels[k]);dst=src-org;maxplane=np.abs(dst@pn).max(axis=1);ca=src[maxplane<2e-6];assert len(ca)>0
   cc=np.cross(ca[:,2]-ca[:,0],ca[:,1]-ca[:,0]);amp=np.linalg.norm(cc,axis=1)
   area=amp.sum()*.5;norms=(cc@pn)/amp
   assert min(abs(norms))>math.cos(math.radians(.30)) and max(norms)-min(norms)<.000014
   tri2=np.stack([(ca-org)@pa,ca[:,:,2]],axis=2)
   # cap meshes needn't choose the same diagonal; compare actual developed vertex and covered area.
   verts=np.unique(np.rint(tri2.reshape(-1,2)*1e5).astype(int),axis=0)
   cs.append((ca,verts,area,float(norms.mean()),float(np.abs((ca-org)@pn).max())))
  assert set(map(tuple,cs[0][1]))==set(map(tuple,cs[1][1])),(L,i)
  assert abs(cs[0][2]-cs[1][2])<5.0e-8 and cs[0][3]*cs[1][3]<-.99999,(L,i,cs[0][2],cs[1][2])
  moved=cs[0][0]+.005*pn
  assert np.max(np.abs((moved-org)@pn-.005))<.000002
  covers.append({'corner':i,'both_cap_triangles':[len(cs[0][0]),len(cs[1][0])],'developed_cut_vertices_coincident_10um':len(cs[0][1]),'cut_area_mm2_each':[q[2]*1e6 for q in cs],'worst_plane_gap_mm':max(q[4]*1000 for q in cs),'opposed_signed_normals':[q[3] for q in cs],'deliberate_5mm_separation_range_mm':[float(((moved-org)@pn).min()*1000),float(((moved-org)@pn).max()*1000)]})
 seats=[];metal=[];floor=[];apron=[];bite=[]
 for i,name in enumerate(labels):
  for t in [.13,.27,.43,.63,.79,.87]:
   for d in [.0500,.0506,.0510]:
    q=xy(i,d,t);a,b=center_bounds(cuts(L,'Seal',2,q),.070);assert abs(a-.066)<1.2e-6 and abs(b-.074)<1.2e-6
    sa=cuts(L,name,2,q)
    if len(sa)>=4:
     lo,hi=center_bounds(sa,.070);metal.append((hi-lo)*1000)
    seats.append([a,b]);bite.append(1000*(d-.038))
   # Actual intersections on diagonal -> which radial coordinate and sign?
   q=xy(i,.04,t);axis=1 if i%2==0 else 0
   for z0 in [.067,.070,.073]:
    rem=[j for j in range(3) if j!=axis];pt=np.r_[q,z0];zz=cuts(L,name,axis,pt[rem])
    assert len(zz)==2,(L,i,t,zz)
    ds=zz if i in (0,3) else (H-zz if i==2 else W-zz)
    floor.append(max(ds)*1000)
   for d in [-.004,-.007,-.011]:
    rr=cuts(L,'FaceAprons',2,xy(i,d,t));assert len(rr)==4,(L,i,rr);apron.append((rr[1],rr[2]))
 assert min(floor)>32.999 and max(floor)<33.001 and min(metal)>14
 a=np.array(seats);q=np.array(apron)
 assert np.abs(q[:,0]).max()<.000001 and np.abs(q[:,1]-.15).max()<.000001
 controls={}
 for label,z,thick in [('8mm-witness',.07,.008),('6mm-too-thin',.07,.006),('12mm-too-thick',.07,.012),('8mm-forward-2mm',.072,.008)]:
  rear=(z-thick/2-a[:,0])*1000;front=(a[:,1]-z-thick/2)*1000
  controls[label]={'rear_gap_positive_mm':info(rear),'front_gap_positive_mm':info(front)}
 assert max(abs(controls['8mm-witness'][k]['mean']) for k in controls['8mm-witness'])<.001
 assert controls['12mm-too-thick']['rear_gap_positive_mm']['max']<-1.99 and controls['6mm-too-thin']['front_gap_positive_mm']['min']>.99
 assert controls['8mm-forward-2mm']['rear_gap_positive_mm']['min']>1.99 and controls['8mm-forward-2mm']['front_gap_positive_mm']['max']<-1.99
 report[L]={'miter_cap_checks':covers,'actual_rubber_seat_span_mm':info((a[:,1]-a[:,0])*1000),'nominal_groove_floor_from_raw_aperture_mm':info(floor),'bearing_sample_distances_inside_witness_edge_mm':info(bite),'glass_edge_d38mm_floor_clearance_mm':info(38-np.asarray(floor)),'too_large_edge_d30mm_into_metal_mm':info(np.asarray(floor)-30),'clear_slot_without_removable_seals_mm':info(metal),'front_apron_rear_contact_mm':info(q[:,1]*1000),'rear_apron_front_contact_mm':info(q[:,0]*1000),'matched_seat_and_negatives':controls}
out={'asset':'A-WINDOW_FRAME-001','scope':'Inert fictitious static window kit in Godot. Measured both sets of actual near/far triangle readbacks and rigidly shifted negative inserts. No glass, weather performance or structural rating; units mm except where specified.','lods':report,'pass':True}
(p/'physical-four-corner-and-glazing-seat.json').write_text(json.dumps(out,indent=2)+'\n');print('4 mitres at each LOD,',report['Near']['actual_rubber_seat_span_mm'],'ungasketed',report['Near']['clear_slot_without_removable_seals_mm'])
