"""Fenwick Close A-WALL-010: editable source for the blind exterior utility panel.
Inert fictional street architecture only. No wiring, access mechanism or interactive gameplay.
One y-up metre source, original pressed panel, buried reveal sleeve and compressed seal. Geometry is not a texture.
"""
import json,hashlib,math,sys
from pathlib import Path
import numpy as np
from scipy.spatial import Delaunay
O=Path(sys.argv[1]);O.mkdir(parents=True,exist_ok=True)
CX,CY=2.174,1.395
def ring(hx,hy,r,n):
 # CCW looking at the street face (+Z). Uses real rounded corners with equal sample count per turn.
 a=[]
 for q,(cx,cy,a0) in enumerate([(hx-r,hy-r,0),(-hx+r,hy-r,90),(-hx+r,-hy+r,180),(hx-r,-hy+r,270)]):
  for j in range(n+1):
   th=math.radians(a0+90*j/n);a.append((cx+r*math.cos(th),cy+r*math.sin(th)))
 return np.array(a)
def area(p):return .5*(np.roll(p[:,1],-1)*p[:,0]-np.roll(p[:,0],-1)*p[:,1]).sum()
def save(name,p,t,uv,smooth):
 p=np.asarray(p);t=np.array(t,dtype=int);uv=np.array(uv);assert uv.shape==(len(t),3,2)
 vol=np.einsum('ij,ij->i',p[t[:,0]],np.cross(p[t[:,1]],p[t[:,2]])).sum()/6
 if vol<0:t=t[:,[0,2,1]];uv=uv[:,[0,2,1]];vol=-vol
 ar=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1)/2;assert min(ar)>1e-12
 edges=np.sort(np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1);_,cnt=np.unique(edges,axis=0,return_counts=True);assert np.all(cnt==2)
 chk=np.abs(np.cross(uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]));assert chk.min()>1e-12
 fn='SM_URB_Fenwick'+name+'_010.obj';out=O/fn
 with out.open('w') as f:
  f.write('# Original closed manufactured sheet/edge, metres Y-up.\no Fenwick'+name+'\n')
  for x,y,z in p:f.write(f'v {x:.8f} {y:.8f} {z:.8f}\n')
  for x,y in uv.reshape(-1,2):f.write(f'vt {x:.8f} {y:.8f}\n')
  last=None
  for j,(a,b,c) in enumerate(t):
   status='1' if j<smooth else 'off'
   if status!=last:f.write('s '+status+'\n');last=status
   f.write(f'f {a+1}/{3*j+1} {b+1}/{3*j+2} {c+1}/{3*j+3}\n')
 return dict(file=fn,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),vertices=len(p),triangles=len(t),solid_volume_m3=float(vol),bounds_m=[p.min(0).tolist(),p.max(0).tolist()],worst_uv_area=float(chk.min()/2),edge_pairing_closed=True)
def closed_sweep(name,profile,n):
 vertices=[];tt=[];uvs=[]
 for hx,hy,r,z in profile:
  rr=ring(hx,hy,r,n);vertices.extend([(x+CX,y+CY,z) for x,y in rr])
 sz=len(rr);a=np.array(vertices)
 # Unwrapped developed peripheral UV; seams are at one corner, not independently reset on every face.
 for i in range(len(profile)):
  j=(i+1)%len(profile);q=a[i*sz:(i+1)*sz,:2];ds=np.linalg.norm(np.roll(q,-1,axis=0)-q,axis=1);u=np.r_[0,np.cumsum(ds)]/.35
  depth=(i+.25)*.042;next_depth=depth+max(.003,np.linalg.norm(np.subtract(profile[j][:2]+(profile[j][3],),profile[i][:2]+(profile[i][3],))))/.35
  for k in range(sz):
   l=(k+1)%sz;t=((i*sz+k,i*sz+l,j*sz+l),(i*sz+k,j*sz+l,j*sz+k));tuv=(((u[k],depth),(u[k+1],depth),(u[k+1],next_depth)),((u[k],depth),(u[k+1],next_depth),(u[k],next_depth)))
   tt.extend(t);uvs.extend(tuv)
 return save(name,vertices,tt,uvs,0)
def press(tier):
 near=tier=='Near';rim=ring(.518,.694,.018,8 if near else 4);assert area(rim)>0
 n=41 if near else 21
 ax=np.linspace(-.514,.514,n);ay=np.linspace(-.688,.688,int(n*1.31));xx,yy=np.meshgrid(ax,ay);ip=np.column_stack((xx.ravel(),yy.ravel()));keep=(abs(ip[:,0])<.498)|(abs(ip[:,1])<.674);ip=ip[keep]
 # The two actual rounded-end, shallow stamped channels contour bending. Seat/edge support samples keep them in both LODs.
 guides=[]
 for xc in [-.357,.342]:
  for rr in ([.012,.018,.022,.029] if near else [.012,.025]):
   yy=np.linspace(-.444,.437,20 if near else 10)
   guides.extend([(xc-rr,y) for y in yy]);guides.extend([(xc+rr,y) for y in yy])
   for y,sgn in [(-.444,-1),(.437,1)]:
    for a in np.linspace(0,math.pi,12 if near else 6):guides.append((xc+rr*math.cos(a),y+sgn*rr*math.sin(a)))
 pts=np.unique(np.round(np.vstack((rim,ip,np.array(guides))),8),axis=0);dt=Delaunay(pts);x,y=pts.T
 face=-.094+.0019*np.maximum(0,1-(x/.52)**2)*np.maximum(0,1-(y/.695)**2)
 for c in [-.357,.342]:
  rad=np.hypot(x-c,y-np.clip(y,-.444,.437));t=np.clip((rad-.012)/.014,0,1);t=t*t*(3-2*t);face-=.0032*(1-t)
 # 1.65mm formed leaf front & back follow the identical shape; distinct from its deeper perimeter return.
 n=len(pts);p=[(x+CX,y+CY,z)for(x,y),z in zip(pts,face)]+[(x+CX,y+CY,z-.00165)for(x,y),z in zip(pts,face)]
 fs=[tuple(q) for q in dt.simplices];fr=len(fs);fs += [tuple((np.array(q)[::-1]+n).tolist()) for q in fs.copy()];uv=[]
 for tri in fs:uv.append([((p[i][0]-.3)/.85,(p[i][1]+.2)/.85)for i in tri])
 edge={}
 for tri in dt.simplices:
  for i,j in zip(tri,[tri[1],tri[2],tri[0]]):
   kk=(min(i,j),max(i,j))
   if kk in edge:del edge[kk]
   else:edge[kk]=(i,j)
 for i,j in edge.values():
  length=float(np.linalg.norm(pts[j]-pts[i]))/.85;drop=.00165/.85
  fs.extend([(j,i,i+n),(j,i+n,j+n)]);uv.extend([[(length,0),(0,0),(0,drop)],[(length,0),(0,drop),(length,drop)]])
 return save('TwinFormedLeaf'+('' if near else '_LOD1'),p,fs,uv,fr*2)
# Precisely separate shell, formed lip and backed compression; all profiles form solid enclosed rings.
# x/y half-dimensions, plan fillet radius, depth behind exterior frontage.
role={}
role['BentRevealSleeve']=closed_sweep('BentRevealSleeve',[(.588,.764,.028,-.015),(.596,.772,.030,-.025),(.596,.772,.030,-.036),(.585,.761,.027,-.044),(.552,.728,.022,-.047),(.538,.714,.020,-.060),(.534,.710,.018,-.125),(.528,.704,.017,-.134),(.510,.686,.016,-.134),(.510,.686,.016,-.131),(.527,.703,.016,-.131),(.531,.707,.017,-.124),(.535,.711,.019,-.058),(.551,.727,.021,-.044),(.584,.760,.026,-.041),(.593,.769,.029,-.035),(.593,.769,.029,-.026),(.587,.763,.027,-.018)],6)
role['TurnedLeafEdge']=closed_sweep('TurnedLeafEdge',[(.518,.694,.018,-.094),(.522,.698,.019,-.096),(.524,.700,.020,-.100),(.524,.700,.020,-.119),(.521,.697,.019,-.122),(.507,.683,.017,-.122),(.507,.683,.017,-.1202),(.520,.696,.018,-.1202),(.5222,.6982,.019,-.1185),(.5222,.6982,.019,-.1005),(.5203,.6963,.018,-.0974),(.518,.694,.018,-.09565)],6)
role['CompressedStopSeal']=closed_sweep('CompressedStopSeal',[(.526,.702,.019,-.1207),(.529,.705,.020,-.122),(.529,.705,.020,-.129),(.526,.702,.019,-.132),(.515,.691,.017,-.132),(.512,.688,.017,-.129),(.512,.688,.017,-.123),(.515,.691,.018,-.1207)],4)
role['StampedNear']=press('Near');role['StampedFar']=press('Far')
rep={'asset':'A-WALL-010','scope':'FIRST EDITABLE PARTS ONLY: blank inert cover/sleeve for the original Fenwick Close street wall. Not a finished wall or electrical component; no game or electrical mechanism.','units':'metre, Godot +Y and +Z to viewer','outer_wall_goal_m':[4,3,.25],'panel_center_xy':[CX,CY],'source_leaf_sheet_thickness_m':.00165,'shallow_dished_long_channel_m':.0032,'material_intent':'existing verified A-DOOR_FRAME-002 powder and buffer maps; not yet installed','mesh_roles':role}
(O/'original-formed-panel-profile.json').write_text(json.dumps(rep,indent=2)+'\n');print([(k,v['triangles'])for k,v in role.items()])
