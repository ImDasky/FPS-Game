from pathlib import Path
import numpy as np,json,hashlib,sys
# Intersect vertical lines with actual native-axis OBJ triangles, by author component name.
def obj(p):
 vs=[];G={};now=None
 for ln in p.read_text().splitlines():
  w=ln.split()
  if not w:continue
  if w[:2]==['#','component']:now=w[2];G[now]=[]
  if w[0]=='v':vs.append(list(map(float,w[1:4])))
  if w[0]=='f':G[now].append([int(s.split('/')[0])-1 for s in w[1:]])
 V=np.array(vs);return {k:V[np.array(v)]for k,v in G.items()}
def levels(t,x,z):
 p=t[:,:,[0,2]];a=p[:,0];b=p[:,1]-a;c=p[:,2]-a;l=[x,z]-a;d=b[:,0]*c[:,1]-b[:,1]*c[:,0]
 ok=np.abs(d)>1e-10;u=np.zeros(len(t));v=u.copy();u[ok]=(l[ok,0]*c[ok,1]-l[ok,1]*c[ok,0])/d[ok];v[ok]=(b[ok,0]*l[ok,1]-b[ok,1]*l[ok,0])/d[ok]
 ok&=(u>=-1e-10)&(v>=-1e-10)&(u+v<=1+1e-10);y=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+v*(t[:,2,1]-t[:,0,1])
 return np.unique(np.round(y[ok],7))
def probe(T,x,z):
 v=levels(T,x*.001,z*.001)*1000;assert len(v)>1,(x,z,v);return v
def probe_x(T,y,z):
 return levels(T[:,:,[1,0,2]],y*.001,z*.001)*1000
def main(root):
 d=root/'production/Map001/Props/C-SHELVING-002/meshes';out={};tiers=[(205,-165,211),(515,-164,130),(826,-164,-5)]
 for lod in ['Near','Far']:
  wo=d/f'SM_Marin_wood_{lod}.obj';mt=d/f'SM_Marin_steel_{lod}.obj';w=obj(wo);m=obj(mt);assert len(w)+len(m)==55
  bearing=[];no_pad=[];keeper=[];tubes=[];holes=0;rear_ledgers=[]
  for ti,(base,back,front)in enumerate(tiers):
   for j,z0 in enumerate([back+12,front-12]):
    rail=m[f'bearing_crossrail_{ti}_{j}']
    for sx in[-1,1]:
     pad=m[f'black_seat_pad_{ti}_{sx}_{j}'];deck=w[f'oiled_timber_display_deck_{ti}']
     for xx in [-17.4,-5.1,6.8,18.4]:
      for dz in [-3.1,.24,3.2]:
       x=sx*492+xx;z=z0+dz;ds=probe(deck,x,z).min();p=probe(pad,x,z);r=probe(rail,x,z)
       bearing.append([ds-p.max(),p.min()-r.max()])
       no_pad.append(ds-r.max())
     # Face of actual ledger and inner face of actual keeper eye share local x. Centre bore is true air.
     eye=m[f'removable_keeper_eye_{ti}_{sx}_{j}'];led=m[f'bow_ledger_{ti}_{sx}'];yi=base-11.25
     for ang in [.281,1.29,2.36,4.5,5.66]:
      yy=yi+4.4*math.cos(ang);zz=z0+4.4*math.sin(ang)
      ef=probe_x(eye,yy,zz)*sx;lf=probe_x(led,yy,zz)*sx;assert len(ef)>=2 and len(lf)>=2
      keeper.append(ef.min()-lf.max())
     assert len(probe_x(eye,yi+.07,z0+.12))==0;holes+=1
     # Rear posts are physically joined to the end-ledgers, rather than drawn beside them.
     if j==0:
      for dx in[-5.3,.11,4.1]:
       # Trace through actual Y/X fixed section in Z: rear post is hollow. The ledger
       # crosses the front wall of that tube; treating its empty bore as material is invalid.
       xx=(sx*558+dx)*.001;yy=(yi+.24)*.001;perm=[0,2,1]
       lz=levels(led[:,:,perm],xx,yy)*1000;tz=levels(m['bow_end_hollow_tube_'+str(sx)][:,:,perm],xx,yy)*1000
       assert len(lz)>=2 and len(tz)%2==0
       overlap=sum(max(0,min(b,lz.max(),-169)-max(a,lz.min(),-193))for a,b in zip(tz[::2],tz[1::2]))
       assert 1.4<overlap<3.7,(lz,tz,overlap);rear_ledgers.append(float(overlap))
  for sx in[-1,1]:
   for j,z0 in enumerate([-193,236]):
    tube=m['bow_end_hollow_tube_'+str(sx)];shoe=m[f'floor_shoe_{sx}_{j}']
    for dx,dz in [(10.8,.5),(-10.8,-.6),(11.2,-.4)]:
     t=probe(tube,sx*558+dx,z0+dz);sh=probe(shoe,sx*558+dx,z0+dz);tubes.append([sh.min(),t.min()-sh.max()])
  b=np.array(bearing);no=np.array(no_pad);ke=np.array(keeper);tu=np.array(tubes)
  assert np.max(abs(b[:,0]+.2))<.002 and np.max(abs(b[:,1]+.05))<.002
  assert no.min()>.549 and no.max()<.551 and ke.min()>-.15 and ke.max()<-.05,(lod,no.min(),no.max(),ke.min(),ke.max())
  assert np.max(abs(tu[:,0]))<.01 and np.max(abs(tu[:,1]+.5))<.04,(lod,tu.min(axis=0),tu.max(axis=0))
  out[lod]={'verified_component_count':len(w)+len(m),'real_wood_and_frame':{wo.name:hashlib.sha256(wo.read_bytes()).hexdigest(),mt.name:hashlib.sha256(mt.read_bytes()).hexdigest()},'native_axis_wood_pad_rail_vertical_stations':len(b),'wood_bottom_minus_pad_top_mm':[float(b[:,0].min()),float(b[:,0].max())],'pad_bottom_minus_bearing_rail_top_mm':[float(b[:,1].min()),float(b[:,1].max())],'reject_if_pad_removed_individual_air_mm':[float(no.min()),float(no.max())],'through_bores_really_open':holes,'actual_end_ledger_to_outer_eye_stations':len(ke),'eye_mount_seat_mm':[float(ke.min()),float(ke.max())],'rear_ledger_to_real_tube_front_skin_stations':len(rear_ledgers),'actual_rear_ledger_to_tube_wall_overlap_mm':[min(rear_ledgers),max(rear_ledgers)],'tube_to_shoe_stations':len(tu),'sole_lowest_mm':float(tu[:,0].min()),'tube_shoe_overlap_mm':[float(tu[:,1].min()),float(tu[:,1].max())]}
 (root/'proof/actual-seats-and-opening-control.json').write_text(json.dumps({'asset':'C-SHELVING-002 Marin','source':'Measured actual role/tier triangles at non-edge sample locations; not target-native frame or load rating.','tiers':out,'pass':True},indent=2)+'\n')
 for k,v in out.items():print(k,v['native_axis_wood_pad_rail_vertical_stations'],v['wood_bottom_minus_pad_top_mm'],v['reject_if_pad_removed_individual_air_mm'],v['eye_mount_seat_mm'],v['tube_shoe_overlap_mm'])
if __name__=='__main__':
 import math
 main(Path(__file__).resolve().parents[1])
