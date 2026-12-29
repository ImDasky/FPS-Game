"""A-WALL-012 Westbrook original contemporary 4m service façade.
Actual folded 1.4mm zinc sheet cassettes with a hollow rear cavity, physically seated hat rails,
recessed weather baffles and physically open lower/upper metal grille slots in front of closed masonry.
Existing original material sources only. +Y up, +Z street, x0..4, y0..3, nominal z=-.25..0.
Usage: python form_westbrook.py <brick donor directory> <plaster donor dir> <Concrete040 height PNG> <zinc authored height PNG> <native output>
"""
from pathlib import Path
import sys,json,hashlib,math
import numpy as np
from PIL import Image
import surface_kernel as K
B,P,C,Z,O=map(Path,sys.argv[1:]);K.configure(B,P,O)
def raw(p,sha):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==sha
 return np.asarray(Image.open(p),dtype=float)/65535
CH=raw(C,'e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508')
ZH=raw(Z,'1aeee6d634d7c82ddc8d3ee45bcdaf1d22c16356d5906c3de179c53135e6c4b7');zmed=float(np.median(ZH))
roles={}
# Actual recessed structural cavity plus closed backing; socket wings maintain full 250mm structural depth.
core=K.Mesh('ClosedMasonryStructuralCore')
r=[(0,-.25),(4,-.25),(4,-.020),(0,-.020)]
mid=[(0,-.25),(4,-.25),(4,-.020),(3.75,-.020),(3.75,-.085),(.25,-.085),(.25,-.020),(0,-.020)]
for n,poly,l,h in [('PlinthClosedCore',r,0,.42),('RecessedClosedMasonryCore',mid,.42,2.91),('UpperClosedCore',r,2.91,3)]:
 K.extrude(core,n,poly,l,h,lambda y,x,z:(x,y,z))
roles['Core']=core.write()
for tier,step in [('Near',.055),('Far',.145)]:
 pl=K.Mesh('Plaster'+tier)
 for name,x0,x1,y0,y1,q,dep in [('LeftExistingSocketWing',0,.25,0,3,0,.025),('RightExistingSocketWing',3.75,4,0,3,0,.025),('TopParapetBand',.25,3.75,2.91,3,0,.025),('ClosedRearPlaster',0,4,0,3,-.25,-.016)]:
  K.patch(pl,name,x0,x1,y0,y1,q,dep,lambda x,y,z:(x,y,z),np.array([0.,0.]),K.pl,2,2,step,.004,False,True)
 roles['Plaster'+tier]=pl.write()
 # Actual registered brick substrate physical scanned relief, hidden behind the ventilated panel system.
 bk=K.Mesh('RegisteredMasonryBacking'+tier)
 K.patch(bk,'ActualClosedRegisteredMasonryBacking',.25,3.75,.420,2.91,-.073,.022,lambda x,y,z:(x,y,z),np.array([.173,.402]),K.H,2.4,1.2,step*1.2,.014,True,True)
 roles['Masonry'+tier]=bk.write()
 c=K.Mesh('TrueCastPlinth'+tier)
 for name,x0,x1 in [('LeftCastPanel',.25,1.992),('RightCastPanel',2.008,3.75)]:
  K.patch(c,name,x0,x1,.008,.422,-.006,.028,lambda x,y,z:(x,y,z),np.array([0.,0.]),CH,1.4,1.4,step,.012,False,True)
 roles['Plinth'+tier]=c.write()
# Panel positions: 12 individual square-ish zinc cassettes, aligned real channels.
x0,x1=.280,3.720;y0,y1=.495,2.795;joint=.012;w=(x1-x0-3*joint)/4.;h=(y1-y0-2*joint)/3
panels=[]
for row in range(3):
 for col in range(4):
  a=x0+col*(w+joint);b=a+w;l=y0+row*(h+joint);u=l+h
  panels.append(dict(name=f'Cassette_{row+1}_{col+1}',row=row,column=col,x0=a,x1=b,y0=l,y1=u,closing_back_z_m=-.039))
centers=[x0]+[x0+i*(w+joint)-joint/2 for i in range(1,4)]+[x1]
hcenters=[y0+i*(h+joint)-joint/2 for i in range(1,3)]
# True thin formed metal: front plate field and inner rear sheet are parallel. Folded peripheral wraps and return lip
# make one closed material volume; the rear cavity remains physically hollow (not a solid 30mm box).
def cassette(mesh,p,tier):
 a,b,l,u=[p[k] for k in ['x0','x1','y0','y1']];r=.003;T=.0014
 step=.080 if tier=='Near' else .235
 xs=np.linspace(a+r,b-r,math.ceil((b-a-2*r)/step)+1);ys=np.linspace(l+r,u-r,math.ceil((u-l-2*r)/step)+1)
 xx,yy=np.meshgrid(xs,ys);pts=np.column_stack([xx.ravel(),yy.ravel()]);uv=pts/1.
 t=(pts-[a+r,l+r])/np.array([b-a-2*r,u-l-2*r]);edge=np.minimum(np.minimum(t[:,0],1-t[:,0]),np.minimum(t[:,1],1-t[:,1]));fade=np.clip(edge/.09,0,1);fade=fade*fade*(3-2*fade)
 # Manufactured sheet crown is broad physical geometry. Exact registered existing authored zinc micro field is
 # deliberately restrained (< sub-mm), not presented as scanned metal metrology or arbitrary new noise.
 # Slight deterministic installation variation row/column, tied to panel construction, not random noise.
 bow=(.00125+.00018*(p['row']+p['column'])% .0005)*np.sin(np.pi*t[:,0])*np.sin(np.pi*t[:,1])
 q=-.010+bow*fade+.00065*(K.sample(ZH,uv)-zmed)*fade
 v=np.column_stack([pts,q]).tolist();f=[];us=[];sm=[];n=len(xs)
 for j in range(len(ys)-1):
  for i in range(len(xs)-1):
   k=j*n+i;d=k+1;c=k+n+1;e=k+n
   f.extend([(k,d,c),(k,c,e)]);us.extend([uv[[k,d,c]],uv[[k,c,e]]]);sm.extend([1,1])
 ed={}
 for a0,b0,c0 in f:
  for i,j in [(a0,b0),(b0,c0),(c0,a0)]:
   k=tuple(sorted((i,j)))
   if k in ed:del ed[k]
   else:ed[k]=(i,j)
 edgeorder={i:j for i,j in ed.values()};start=min(edgeorder);rim=[start]
 while edgeorder[rim[-1]]!=start:rim.append(edgeorder[rim[-1]])
 assert len(rim)==len(edgeorder)
 # Profile u = inset from outer perimeter; z recessed behind nominal frontage. Both lip surfaces actual.
 if tier=='Near':
  profile=[(.001,-.0106),(0.,-.013),(0.,-.035),(.001,-.038),(.004,-.039),(.010,-.039),(.010,-.0376),(.004,-.0376),(.0024,-.036),(.0014,-.034),(.0014,-.014),(.0024,-.0118)]
 else:
  profile=[(0.,-.013),(0.,-.035),(.004,-.039),(.010,-.039),(.010,-.0376),(.003,-.0376),(.0014,-.034),(.0014,-.014)]
 norm=t[rim];arc=np.r_[0.,np.cumsum(np.linalg.norm(np.roll(pts[rim],-1,axis=0)-pts[rim],axis=1))]
 prev=rim;last=(r,-.010);s0=0.
 for inset,z in profile:
  nxt=list(range(len(v),len(v)+len(rim)))
  x=a+inset+norm[:,0]*(b-a-2*inset);y=l+inset+norm[:,1]*(u-l-2*inset)
  v.extend(np.column_stack([x,y,np.full(len(rim),z)]).tolist())
  s1=s0+math.hypot(inset-last[0],z-last[1])
  for i in range(len(rim)):
   j=(i+1)%len(rim);f.extend([(prev[j],prev[i],nxt[i]),(prev[j],nxt[i],nxt[j])]);us.extend([[(arc[i+1],s0),(arc[i],s0),(arc[i],s1)],[(arc[i+1],s0),(arc[i],s1),(arc[i+1],s1)]]);sm.extend([0,0])
  prev=nxt;last=(inset,z);s0=s1
 # Complete actual inner sheet field; shared ring closure and actual thin backface plate.
 off=len(v);v.extend(np.column_stack([pts,q-T]).tolist())
 nxt=[off+i for i in rim];s1=s0+math.hypot(r-last[0],-.010-T-last[1])
 for i in range(len(rim)):
  j=(i+1)%len(rim);f.extend([(prev[j],prev[i],nxt[i]),(prev[j],nxt[i],nxt[j])]);us.extend([[(arc[i+1],s0),(arc[i],s0),(arc[i],s1)],[(arc[i+1],s0),(arc[i],s1),(arc[i+1],s1)]]);sm.extend([0,0])
 for j in range(len(ys)-1):
  for i in range(len(xs)-1):
   k=j*n+i;d=k+1;c=k+n+1;e=k+n
   f.extend([(off+k,off+c,off+d),(off+k,off+e,off+c)]);us.extend([uv[[k,c,d]],uv[[k,e,c]]]);sm.extend([1,1])
 mesh.add(v,f,us,sm,p['name'])
 return dict(name=p['name'],field_grid=[len(xs),len(ys)],front_z_m=[float(q.min()),float(q.max())],face_thickness_m=T,actual_lip_z_m=-.039,actual_fold_outer_width_m=b-a,actual_sheet_closed_edges=True)
for tier in ['Near','Far']:
 m=K.Mesh('FoldedCassette'+tier);proof=[cassette(m,p,tier) for p in panels];roles['Cassette'+tier]=m.write();roles['Cassette'+tier]['cassette_details']=proof
# Physically thin folded centerline sweep. Offset adjacent segment normals gives actual material thickness with
# bounded miters at real bends. No self-intersecting manually assembled thin profile.
def thin_profile(points,t=.0015):
 p=np.array(points,float);d=np.diff(p,axis=0);d/=np.linalg.norm(d,axis=1)[:,None];n=np.column_stack([-d[:,1],d[:,0]])
 off=[n[0]*t/2]
 for i in range(1,len(p)-1):
  den=1+np.dot(n[i-1],n[i]);assert den>.12
  off.append((n[i-1]+n[i])*(t/2)/den)
 off.append(n[-1]*t/2);off=np.asarray(off)
 return np.concatenate([p+off,(p-off)[::-1]]).tolist()
# Forged/formed hat rails: actual thin open-back folded profile with real fascia seating plane z=-.039.
rails=K.Mesh('FormedHatRails')
profile=thin_profile([(-.034,-.07325),(-.020,-.07325),(-.020,-.03975),(.020,-.03975),(.020,-.07325),(.034,-.07325)])
for i,x in enumerate(centers):K.extrude(rails,f'ActualHatRail{i}',profile,.435,2.865,lambda y,u,z:(x+u,y,z))
roles['Rails']=rails.write()
# Physical horizontal weather baffles, separately folded, stop before rail centers and seat behind vertical supports.
baf=K.Mesh('FoldedWeatherBaffles')
prof=thin_profile([(-.012,-.060),(-.012,-.044),(-.009,-.041),(.009,-.041),(.012,-.044),(.012,-.060)])
for i,y in enumerate(hcenters):
 for c in range(4):
  lo=centers[c]+.024;hi=centers[c+1]-.024
  K.extrude(baf,f'ActualRecessedWeatherBaffle_{i}_{c}',prof,lo,hi,lambda x,u,z:(x,y+u,z))
roles['Baffles']=baf.write()
# Actual perforations: closed thin strip bars with physically empty slots, no alpha, no generated dark painted holes.
vent=K.Mesh('PhysicalSlottedVentGrilles');slots=[];bars=[]
def box(m,n,x0,x1,y0,y1,z0,z1):
 K.extrude(m,n,[(y0,z0),(y1,z0),(y1,z1),(y0,z1)],x0,x1,lambda x,y,z:(x,y,z))
for band,lo,hi in [('Bottom',.442,.482),('Top',2.810,2.850)]:
 v0=lo+.009;v1=hi-.009
 box(vent,band+'LowerFrame',.280,3.720,lo,v0,-.027,-.025)
 box(vent,band+'UpperFrame',.280,3.720,v1,hi,-.027,-.025)
 # 96 actual slots per band. Frame webs 19mm-ish, clear 16mm-wide holes.
 count=96;pitch=(3.720-.280)/count
 for i in range(count):
  start=.280+i*pitch;end=start+.016
  # The aperture is the actual missing volume from start to end, with small edge frame at x0.
  box(vent,f'{band}Web{i:03}',end,start+pitch,v0,v1,-.027,-.025)
  slots.append(dict(band=band,x0=start,x1=end,y0=v0,y1=v1))
  bars.append(dict(band=band,x0=end,x1=start+pitch,y0=v0,y1=v1))
roles['Vent']=vent.write()
# Actual thin folded reveal and water-shedding flashing profiles. Not a painted line.
trim=K.Mesh('FormedFlashings')
# Left and right closing side jamb. Physical return against recess and wing.
side=thin_profile([(.250,-.073),(.261,-.073),(.261,-.045),(.276,-.045),(.276,-.012),(.252,-.012),(.252,-.0015)])
K.extrude(trim,'ActualLeftRecessClosingJamb',side,.430,2.910,lambda y,x,z:(x,y,z))
K.extrude(trim,'ActualRightRecessClosingJamb',side,.430,2.910,lambda y,x,z:(4-x,y,z))
# Bottom flashing slopes towards street through lower drain edge; folded 1.5mm material.
lower=thin_profile([(.426,-.074),(.429,-.074),(.429,-.043),(.423,-.010),(.419,.00525),(.41475,.00525)])
K.extrude(trim,'ActualLowerDrainDrip',lower,.25,3.75,lambda x,y,z:(x,y,z))
upper=thin_profile([(2.861,-.07225),(2.90925,-.07225),(2.90925,-.012),(2.893,.00325),(2.88575,.00325)])
K.extrude(trim,'ActualTopWeatherDrip',upper,.25,3.75,lambda x,y,z:(x,y,z))
roles['Flashings']=trim.write()
report=dict(asset='A-WALL-012 Westbrook',nominal_grid_m=[4,3,.25],nominal_outer_z_m=0,rear_z_m=-.25,backing_front_nominal_z_m=-.073,cassette_nominal_front_z_m=-.010,cassette_material_thickness_m=.0014,cassette_return_lip_z_m=-.039,vent_grille_front_z_m=-.025,weather_baffle_front_z_m=-.040,actual_panels=panels,vertical_hat_centers_m=centers,horizontal_joint_centers_m=hcenters,actual_vent_slots=slots,actual_vent_webs=bars,source_zinc_height_sha256='1aeee6d634d7c82ddc8d3ee45bcdaf1d22c16356d5906c3de179c53135e6c4b7',source_concrete_height_sha256='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508',zinc_source_scope='Exact existing K-METAL-001 revision R2 original authored galvanized sheet PBR/height, no scan claim; material remains prior review-held. Existing original photographic Concrete040, Bricks085 and plaster source used for actual backing/plinth/socket. No stock duplication.',roles=roles)
(O/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print('Westbrook',len(panels),'panels',len(slots),'actual open slots',[(k,v['triangles']) for k,v in roles.items()])
