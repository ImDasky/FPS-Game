"""Three distinct original static cooling-enclosure environmental props.
Actual decorative shell/annular opening/opaque recess/guards and louvers only.
No operative fan, compressor, controls, electrical or mechanical system design.
Reuse existing exact Fenside authored coating and physical material roles."""
from pathlib import Path
import math,numpy as np,json,hashlib,time,os,importlib.util
from collections import defaultdict
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
helper=Path(os.environ.get('FENSIDE_CIVIC_SOURCE_HELPER',str(ROOT.parent/'fenside-sheet-fixture-firstpass/author.py')))
if not helper.exists():helper=ROOT.parent/'fenside-civic-sheet-family-firstpass-001/author.py'
if not helper.exists():helper=ROOT/'original-fenside-helper.py'
spec=importlib.util.spec_from_file_location('existing_fenside_shared_author',helper);fenside=importlib.util.module_from_spec(spec);spec.loader.exec_module(fenside)
base_geom=fenside.geom
fenside.HOST=HOST
UVROLES=fenside.UVROLES
def box(n,c,d,ax=2,role='shell',r=.003,b=.001,rotation_axis=None,angle=0.):
 a=fenside.box(n,c,d,ax,role,r,b,0)
 if rotation_axis is not None:a['other_axis_rotation']=[rotation_axis,angle]
 return a
def annular(n,center,axis,outer,inner,thick,role='face',bevel=.002):
 return {'name':n,'kind':'annular_panel','center':center,'axis':axis,'outer':outer,'inner':inner,'thick':thick,'bevel':bevel,'role':role}
def torus(n,center,axis,major,minor,role='hardware'):
 return {'name':n,'kind':'torus','center':center,'axis':axis,'major':major,'minor':minor,'role':role}
def disc(n,center,axis,r,thick,role='hardware'):
 return {'name':n,'kind':'disc','center':center,'axis':axis,'radius':r,'thick':thick,'role':role}
def ring_panel(c,lod):
 C=np.asarray(c['center'],float);ax=c['axis'];ort=[i for i in range(3)if i!=ax];N=80 if lod=='Near'else 40;A=c['outer'][0];B=c['outer'][1];b=c['bevel'];r=c['inner'];t=c['thick'];V=[];rr=[]
 for outer,dim,a in [(True,b,-t/2),(True,0,-t/2+b),(True,0,t/2-b),(True,b,t/2),(False,r+b,t/2),(False,r,t/2-b),(False,r,-t/2+b),(False,r+b,-t/2)]:
  row=[]
  for i in range(N):
   theta=i*2*math.pi/N;co=math.cos(theta);si=math.sin(theta)
   rad=((abs(co)/(A-dim))**8+(abs(si)/(B-dim))**8)**(-1/8)if outer else dim
   v=C.copy();v[ax]+=a;v[ort]+=[rad*co,rad*si];row.append(len(V));V.append(v)
  rr.append(row)
 F=[]
 for a,b in zip(rr,rr[1:]+rr[:1]):
  for i in range(N):
   j=(i+1)%N;F.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
 return np.asarray(V),np.asarray(F),0
def round_geom(c,lod):
 C=np.asarray(c['center'],float);ax=c['axis'];ort=[i for i in range(3)if i!=ax];N=64 if lod=='Near'else 32;V=[];F=[]
 if c['kind']=='torus':
  S=10 if lod=='Near'else 6;r=c['major'];w=c['minor']
  for i in range(N):
   t=i*2*math.pi/N
   for j in range(S):
    k=j*2*math.pi/S;v=C.copy();v[ort]+=[(r+w*math.cos(k))*math.cos(t),(r+w*math.cos(k))*math.sin(t)];v[ax]+=w*math.sin(k);V.append(v)
  for i in range(N):
   for j in range(S):
    a=i*S+j;b=(i+1)%N*S+j;c0=(i+1)%N*S+(j+1)%S;d=i*S+(j+1)%S;F.extend([[a,b,c0],[a,c0,d]])
  return np.asarray(V),np.asarray(F),0
 else:
  r=c['radius'];t=c['thick'];b=min(.0015,t*.22,r*.20)
  rings=[]
  for a,rad in [(-t/2,0),(-t/2,r-b),(-t/2+b,r),(t/2-b,r),(t/2,r-b),(t/2,0)]:
   row=[]
   for j in range(N if rad>0 else 1):
    q=j*math.pi*2/N;v=C.copy();v[ax]+=a;v[ort]+=[rad*math.cos(q),rad*math.sin(q)];row.append(len(V));V.append(v)
   rings.append(row)
  for a,b0 in zip(rings,rings[1:]):
   if len(a)==1:
    for i in range(N):F.append([a[0],b0[(i+1)%N],b0[i]])
   elif len(b0)==1:
    for i in range(N):F.append([a[i],a[(i+1)%N],b0[0]])
   else:
    for i in range(N):j=(i+1)%N;F.extend([[a[i],a[j],b0[j]],[a[i],b0[j],b0[i]]])
  return np.asarray(V),np.asarray(F),2
def geom(c,lod):
 if c['kind']not in ['torus','disc','annular_panel']:
  pos,v,f,n,adj,R,rec=base_geom(c,lod)
  if 'other_axis_rotation'in c:
   ax,t=c['other_axis_rotation'];ort=[i for i in range(3)if i!=ax];R=np.eye(3);R[ort[0],ort[0]]=math.cos(t);R[ort[1],ort[1]]=math.cos(t);R[ort[0],ort[1]]=-math.sin(t);R[ort[1],ort[0]]=math.sin(t);ctr=np.asarray(c['center']);pos=(v-ctr)@R.T+ctr
  return pos,v,f,n,adj,R,rec
 v,f,target=(ring_panel(c,lod)if c['kind']=='annular_panel'else round_geom(c,lod));vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);length=np.linalg.norm(n,axis=1);assert length.min()>1e-12 and vol>1e-12,c['name'];n/=length[:,None];edges=defaultdict(list);adj=defaultdict(list)
 for i,row in enumerate(f):
  for x in row:adj[x].append(i)
  for x,y in zip(row,np.roll(row,-1)):edges[tuple(sorted((x,y)))].append(x<y)
 e=len(v)-len(edges)+len(f);assert e==target and all(len(x)==2 and x[0]!=x[1] for x in edges.values()),(c['name'],e)
 rec={'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(v),'Euler':e,'closed_edges':len(edges),'volume_m3':float(vol),'bounds':[v.min(0).tolist(),v.max(0).tolist()]}
 return v.copy(),v,f,n,adj,np.eye(3),rec
fenside.geom=geom
def grill(tag,ctr,axis,opening,panel_name):
 # Decorative solid passive guarding only, with actual wide separated apertures and
 # a blind opaque cavity behind. No modeled mechanical components behind guard.
 C=np.asarray(ctr,float);ort=[i for i in range(3)if i!=axis];parts=[];join=[]
 def at(a):v=C.copy();v[axis]+=a;return v.tolist()
 outer=tag+'OuterRoundRetainingLip';parts.append(torus(outer,at(0),axis,opening+.001,.007));join.append((outer,panel_name))
 hoops=[]
 for j,r in enumerate([opening*.26,opening*.50,opening*.74,opening*.93]):
  n=tag+'RoundDecorativeHoop'+str(j);parts.append(torus(n,at(.006),axis,r,.0035));hoops.append(n)
 hub=tag+'CentralOpaqueMedallion';parts.append(disc(hub,at(.006),axis,.037,.013))
 for j in range(8):
  ang=j*math.pi/4;low=.025;high=opening+.005;mid=(low+high)*.5;pos=C.copy();pos[axis]+=.004;pos[ort]+=[mid*math.cos(ang),mid*math.sin(ang)]
  size=[.009,.009,.009];size[ort[0]]=high-low;size[ort[1]]=.009;size[axis]=.010
  n=tag+'PassiveRadialGuard'+str(j);parts.append(box(n,tuple(pos),tuple(size),axis,'hardware',.002,.0007,axis,ang));join.extend([(n,outer),(n,hub)]+[(n,hoop)for hoop in hoops])
 return parts,join
# Compact wall-side rectangular enclosure; single true sculpted circular plate
# aperture, passive round grill, blind back plate, separate passive rear pads.
A=[
 box('OpaqueBackPan',(0,.318,.018),(.746,.551,.025),2,'shell',.009,.0015),
 box('OuterLeft',(-.368,.318,.155),(.021,.551,.285),0,'shell',.009,.0018),
 box('OuterRight',(.368,.318,.155),(.021,.551,.285),0,'shell',.009,.0018),
 box('TopCap',(0,.602,.158),(.777,.028,.306),1,'shell',.011,.0020),
 box('BottomCap',(0,.034,.152),(.765,.029,.294),1,'shell',.009,.0018),
 annular('TrueCircularFrontPanel',(0,.318,.296),2,(.371,.275),.204,.024,'face',.0018),
 box('OpaqueBlindLiner',(0,.318,.118),(.737,.542,.021),2,'liner',.006,.0014),
 box('LeftDecorativeCorbel',(-.24,.059,.15),(.062,.048,.282),1,'shell',.006,.0014),
 box('RightDecorativeCorbel',(.24,.059,.15),(.062,.048,.282),1,'shell',.006,.0014)
]
AJ=[('OpaqueBackPan','OuterLeft'),('OpaqueBackPan','OuterRight'),('OpaqueBackPan','TopCap'),('OpaqueBackPan','BottomCap'),('OuterLeft','TopCap'),('OuterRight','TopCap'),('OuterLeft','BottomCap'),('OuterRight','BottomCap'),('TrueCircularFrontPanel','OuterLeft'),('TrueCircularFrontPanel','OuterRight'),('TrueCircularFrontPanel','TopCap'),('TrueCircularFrontPanel','BottomCap'),('OpaqueBlindLiner','OuterLeft'),('OpaqueBlindLiner','OuterRight'),('LeftDecorativeCorbel','BottomCap'),('RightDecorativeCorbel','BottomCap'),('LeftDecorativeCorbel','OpaqueBackPan'),('RightDecorativeCorbel','OpaqueBackPan')]
for i,x in enumerate([-.266,.266]):
 for j,y in enumerate([.10,.535]):
  k='RearPad%d%d'%(i,j);A.append(box(k,(x,y,.008),(.053,.052,.016),2,'gasket',.007,.0014));AJ.append((k,'OpaqueBackPan'))
q,j=grill('CircularFace',(0,.318,.308),2,.204,'TrueCircularFrontPanel');A+=q;AJ+=j
# Tall ground-standing passive utility enclosure with two stacked rectangular
# louver openings, true individual tilted opaque grille fins and a blind liner.
B=[
 box('SoleLeft',(-.218,.027,0),(.099,.054,.435),1,'shell',.012,.0024),
 box('SoleRight',(.218,.027,0),(.099,.054,.435),1,'shell',.012,.0024),
 box('BaseCarrier',(0,.066,0),(.610,.039,.429),1,'shell',.006,.0016),
 box('SideL',(-.300,.675,0),(.021,1.196,.424),0,'shell',.007,.0016),
 box('SideR',(.300,.675,0),(.021,1.196,.424),0,'shell',.007,.0016),
 box('RearPanel',(0,.6735,-.200),(.615,1.195,.025),2,'shell',.007,.0017),
 box('TopCanopy',(0,1.286,0),(.632,.036,.453),1,'shell',.010,.0022),
 box('FrontBottomPanel',(0,.171,.208),(.612,.185,.027),2,'face',.007,.0015),
 box('FrontCenterBand',(0,.673,.208),(.612,.122,.027),2,'shell',.006,.0015),
 box('FrontTopPanel',(0,1.207,.208),(.612,.120,.027),2,'face',.006,.0015),
 box('FrontSideFrameL',(-.265,.670,.207),(.082,1.178,.030),2,'shell',.005,.0014),
 box('FrontSideFrameR',(.265,.670,.207),(.082,1.178,.030),2,'shell',.005,.0014),
 box('FullOpaqueBlindLiner',(0,.673,.048),(.602,1.184,.020),2,'liner',.007,.0014)
]
BJ=[('SoleLeft','BaseCarrier'),('SoleRight','BaseCarrier'),('BaseCarrier','SideL'),('BaseCarrier','SideR'),('BaseCarrier','RearPanel'),('RearPanel','SideL'),('RearPanel','SideR'),('TopCanopy','SideL'),('TopCanopy','SideR'),('TopCanopy','RearPanel'),('FrontBottomPanel','SideL'),('FrontBottomPanel','SideR'),('FrontCenterBand','SideL'),('FrontCenterBand','SideR'),('FrontTopPanel','SideL'),('FrontTopPanel','SideR'),('FrontSideFrameL','SideL'),('FrontSideFrameR','SideR'),('FullOpaqueBlindLiner','SideL'),('FullOpaqueBlindLiner','SideR')]
B_louvers=[]
for area,base in [('Lower',.304),('Upper',.768)]:
 ys=[]
 for i in range(7):
  y=base+i*.046;ys.append(y);n=area+'BlindPassiveLouver%02d'%i
  B.append(box(n,(0,y,.223),(.490,.014,.042),1,'hardware',.003,.0011,0,math.radians(21)))
  BJ.extend([(n,'FrontSideFrameL'),(n,'FrontSideFrameR')])
 B_louvers.append(ys)
# Low horizontal ground service enclosure with two actual separate top plate
# apertures/guard structures. No operational fan, parts are inert source art.
D=[
 box('ContinuousBaseSoleL',(-.225,.024,0),(.094,.048,1.192),1,'shell',.009,.002),
 box('ContinuousBaseSoleR',(.225,.024,0),(.094,.048,1.192),1,'shell',.009,.002),
 box('BottomCarrier',(0,.063,0),(.632,.036,1.208),1,'shell',.007,.0015),
 box('LeftOuterSide',(-.312,.289,0),(.022,.460,1.211),0,'shell',.007,.0015),
 box('RightOuterSide',(.312,.289,0),(.022,.460,1.211),0,'shell',.007,.0015),
 box('FrontSolidEnd',(0,.289,.600),(.642,.460,.025),2,'face',.006,.0015),
 box('RearSolidEnd',(0,.289,-.600),(.642,.460,.025),2,'shell',.006,.0015),
 box('CentralCrossRail',(0,.520,0),(.642,.050,.034),1,'shell',.004,.0013),
 box('OpaqueBlindHorizontalLiner',(0,.318,0),(.615,.024,1.191),1,'liner',.006,.0015)
]
DJ=[('ContinuousBaseSoleL','BottomCarrier'),('ContinuousBaseSoleR','BottomCarrier'),('BottomCarrier','LeftOuterSide'),('BottomCarrier','RightOuterSide'),('BottomCarrier','FrontSolidEnd'),('BottomCarrier','RearSolidEnd'),('LeftOuterSide','FrontSolidEnd'),('RightOuterSide','FrontSolidEnd'),('LeftOuterSide','RearSolidEnd'),('RightOuterSide','RearSolidEnd'),('CentralCrossRail','LeftOuterSide'),('CentralCrossRail','RightOuterSide'),('OpaqueBlindHorizontalLiner','LeftOuterSide'),('OpaqueBlindHorizontalLiner','RightOuterSide'),('OpaqueBlindHorizontalLiner','FrontSolidEnd'),('OpaqueBlindHorizontalLiner','RearSolidEnd')]
for j,z in enumerate([-.305,.305]):
 tag='TopBay'+str(j);n=tag+'TrueTopAperturePlate';D.append(annular(n,(0,.529,z),1,(.323,.308),.225,.023,'face',.0017))
 DJ.extend([(n,'LeftOuterSide'),(n,'RightOuterSide'),(n,'CentralCrossRail'),(n,'RearSolidEnd'if j==0 else'FrontSolidEnd')])
 q,w=grill(tag,(0,.541,z),1,.225,n);D+=q;DJ+=w
def wallprobes(x,ys,sx,sy):
 return [[float(a+u),float(b+v)]for a in [-x,x]for b in ys for u,v in [(0,0),(sx,0),(-sx,0),(0,sy),(0,-sy)]]
def circular_samples(centers,axis,rad=.082):
 out=[]
 for a,b in centers:
  for t in [math.pi/8,3*math.pi/8,9*math.pi/8,13*math.pi/8]:
   out.append([a+rad*math.cos(t),b+rad*math.sin(t)])
 return out
PROPS={
'B-AC_UNIT-001':{'name':'RidgecroftWallCoolingEnclosure','purpose':'Compact passive wall-mounted contemporary cooling-enclosure art, one physically circular front panel aperture, concentric and radial decorative solid guard, blind opaque liner, separate closed shell and rear seat pads. No working air conditioner or mechanism.','components':A,'joins':AJ,'lod':6.6,'seat_mode':'wall','native_seat':wallprobes(.266,[.10,.535],.017,.017),'receiver':[.51,.82,.25],'recess_axis':2,'recess_samples':circular_samples([(0,.318)],2,.081),'adjacent_samples':[[.29,.318],[-.29,.318],[.0,.55]],'recess_min_depth':.11,'collision':[0,.317,.158,.729,.55,.285]},
'B-AC_UNIT-002':{'name':'HaversickTallCoolingServiceCabinet','purpose':'Original ground service cabinet with taller outline, two distinct stacked rectangular blind recesses containing physically modeled passive louver grilles. Fixed feet and capped shell. No operational cooling components or systems.','components':B,'joins':BJ,'lod':7.2,'seat_mode':'floor','native_seat':[[x,z]for x in [-.218,.218]for z in [-.15,0,.15]],'receiver':[.61,0.,-1.65],'recess_axis':2,'recess_samples':[[0.,(a+b)/2]for ys in B_louvers for a,b in zip(ys,ys[1:])],'adjacent_samples':[[0.,y]for ys in B_louvers for y in ys],'recess_min_depth':.12,'collision':[0,.667,0,.60,1.19,.41]},
'B-AC_UNIT-003':{'name':'BrackenwickLowTwinTopGuardEnclosure','purpose':'Low horizontal service enclosure with two actual separately formed top apertures and individually modeled circular guard assemblies against a blind opaque liner, long base feet and distinct silhouette. Ground station witness only; no operational cooling/mechanical systems or rooftop fit claim.','components':D,'joins':DJ,'lod':7.0,'seat_mode':'floor','native_seat':[[x,z]for x in [-.225,.225]for z in [-.52,-.24,0,.24,.52]],'receiver':[1.42,0.,-2.58],'recess_axis':1,'recess_samples':circular_samples([(0,-.305),(0,.305)],1,.092),'adjacent_samples':[[.29,-.30],[-.29,.30],[0.,.0]],'recess_min_depth':.15,'collision':[0,.29,0,.62,.46,1.20]},
}
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for id,p in PROPS.items():
  for lod in ['Near','Far']:rows.append(fenside.write(id,p,lod))
  fenside.scene(id,p)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'existing_fenside_helper_sha256':hashlib.sha256(helper.read_bytes()).hexdigest(),'existing_sella_helper_sha256':hashlib.sha256(fenside.helper.read_bytes()).hexdigest(),'guarded_atlas_regions':UVROLES,'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{id:{**{k:p[k]for k in ['name','lod','seat_mode','native_seat','receiver','recess_axis','recess_samples','adjacent_samples','recess_min_depth','collision']},'triangles':{r['lod']:r['triangles']for r in rows if r['asset_id']==id},'role_counts':{r['lod']:{role:sum(c['triangles']for c in r['components']if c['role']==role)for role in UVROLES}for r in rows if r['asset_id']==id}}for id,p in PROPS.items()},'guarded_atlas_regions':UVROLES},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['triangles'],len(r['components']))for r in rows])
