"""Atley visitor armchair. Editable original Map001 C-CHAIR-004 project-space source; millimetres design, actual OBJ Y-up metre outputs. Four curved cast spokes, physical glides, separate yokes and molded arm tops, tailored seat and wrapping back bolster. No seated player mechanic."""
from math import sin,cos,pi,tau,sqrt,exp
import numpy as np,math,hashlib,json
from pathlib import Path
from collections import defaultdict
from meshlib import Part
R=Path(__file__).resolve().parents[1];A=R/'production/Map001/Props/C-CHAIR-004';UP=np.array([0.,1.,0.])
def norm(x):return x/max(np.linalg.norm(x),1.e-10)
def rr(w,h,r,k):
 out=[];r=min(w*.96,h*.96,r)
 for j,(x,y) in enumerate([(w-r,h-r),(-w+r,h-r),(-w+r,-h+r),(w-r,-h+r)]):
  for a in np.linspace(j*pi/2,(j+1)*pi/2,k+1):out.append((x+r*cos(a),y+r*sin(a)))
 return out
def spline(points,n):
 ps=np.asarray(points,float);ex=np.vstack([ps[0],ps,ps[-1]]);out=[]
 for j in range(len(ps)-1):
  p0,p1,p2,p3=ex[j:j+4]
  for t in np.linspace(0.,1.,n,endpoint=False):out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
 out.append(ps[-1]);return np.array(out)
def swept(name,role,path,width,height,orient,bevel,k=2,quality=3,axis='other',end_bevel=.7):
 q=Part(name,role);q.axis=axis;ctr=spline(path,quality);u=np.linspace(0,1,len(ctr))
 base=np.vstack([ctr[0],ctr,ctr[-1]]);rows=[];orient=norm(np.asarray(orient,float))
 for i,c in enumerate(base):
  j=max(0,min(len(ctr)-1,i-1));t=u[j];v=norm(ctr[min(j+1,len(ctr)-1)]-ctr[max(j-1,0)])
  side=norm(orient-np.dot(orient,v)*v)
  if np.linalg.norm(side)<.5:side=norm(np.cross(v,[0,0,1]))
  h=norm(np.cross(v,side));w=width(t)if callable(width)else width;hh=height(t)if callable(height)else height
  if i==0:c=c-end_bevel*v;w=max(.4,w-2*end_bevel);hh=max(.4,hh-2*end_bevel)
  if i==len(base)-1:c=c+end_bevel*v;w=max(.4,w-2*end_bevel);hh=max(.4,hh-2*end_bevel)
  rows.append([q.at(c+x*side+y*h)for x,y in rr(w/2,hh/2,min(bevel,hh*.36),k)])
 cap(q,rows);return q
def cap(p,rows):
 for a,b in zip(rows,rows[1:]):p.bridge(a,b)
 for row,side in [(rows[0],0),(rows[-1],1)]:
  c=p.at(np.mean([p.v[i] for i in row],axis=0))
  if side:p.bridge(row,[c])
  else:p.bridge([c],row)
def turn(name,role,points,xc=0,zc=0,k=40):
 p=Part(name,role);p.axis='radial';rows=[]
 for r,y in points:
  if r==0:rows.append([p.at((xc,y,zc))]);continue
  rows.append([p.at((xc+r*sin(i*tau/k),y,zc+r*cos(i*tau/k)))for i in range(k)])
 for a,b in zip(rows,rows[1:]):p.bridge(a,b)
 if len(rows[0])>1 and len(rows[-1])>1:p.bridge(rows[-1],rows[0])
 return p
def rim_tube(name,role,points,width,k,axis):
 p=Part(name,role);p.axis=axis;rows=[];pts=np.array(points)
 for j,c in enumerate(pts):
  tangent=norm(pts[(j+1)%len(pts)]-pts[(j-1)%len(pts)])
  guide=UP if axis=='seat' else np.array([0.,0.,1.]);h=norm(guide-guide.dot(tangent)*tangent);x=norm(np.cross(tangent,h))
  rows.append([p.at(c+width*(h*cos(i*tau/k)+x*sin(i*tau/k)))for i in range(k)])
 for j,row in enumerate(rows):p.bridge(row,rows[(j+1)%len(rows)])
 return p
def boundary(t,part):
 # Vary both seat and back footprint; no affine box or uniform extrusion.
 power=2./(4.00 if part=='seat' else 3.06);a=cos(t);b=sin(t);return math.copysign(abs(a)**power,a),math.copysign(abs(b)**power,b)
def seatform(x,z):
 # Each front dart pulls down in a small neighborhood; pressure trough is inland, not painted AO.
 xn=x/231.;zn=z/212.;y=451.8+11.4*xn*xn+5.0*zn-3.8*zn**4
 y-=1.60*exp(-((abs(x)-161.)/7.2)**2)*exp(-((z+6.)/143.)**4)
 y-=2.7*exp(-((x/130.)**2+((z+47.)/132.)**2))
 y+=1.4*exp(-((z+140.)/46.)**2)*sin(x/81.)
 return y
def backform(x,y):
 # Front at lower lumbar swell, progressively reclined above; wings turn toward occupant in plan.
 yn=(y-666)/145
 z=-199.-.24*(y-559.)+34.*(abs(x)/212.)**1.9+13.2*exp(-((y-603.)/63.)**2)
 z-=1.15*exp(-((abs(x)-143.)/6.6)**2)*exp(-((y-681.)/101.)**4)
 return z
def nodeat(part,rho,ang,offset,waist=0.):
 ux,vz=boundary(ang,part)
 if part=='seat':
  z=rho*208.*vz+7.;x=rho*231.*ux*(.948+.056*rho*vz);return np.array([x,seatform(x,z)+offset,z])
 y=670.+rho*145.*vz;x=rho*213.*ux*(.968+.014*rho*vz+.039*exp(-((y-615.)/72.)**2));return np.array([x,y,backform(x,y)+offset])
def skin(name,role,mode,spec,n):
 p=Part(name,role);p.axis=mode;rows=[]
 for rad,offset in spec:
  if rad==0.:rows.append([p.at(nodeat(mode,rad,0,offset))])
  else:rows.append([p.at(nodeat(mode,rad,i*tau/n,offset))for i in range(n)])
 for a,b in zip(rows,rows[1:]):p.bridge(a,b)
 return p
def spoke(i,far):
 a=pi/4+(i*tau/4);end=np.array([300*sin(a),0,292*cos(a)]);rad=np.array([end[0],0,end[2]]);twist=np.array([rad[2],0,-rad[0]]);twist=norm(twist)
 ps=[]
 for t,yy,dev in [(0.,113.,0.),(.12,106.,3.3),(.32,81.,7.2),(.58,52.,7.4),(.81,32.,3.9),(.96,23.,.5),(1.,21.,0.)]:
  p=rad*(.09+.91*t)+twist*dev;p[1]=yy;ps.append(p)
 return swept('Cast_concave_spoke_'+str(i),'frame',ps,lambda t:46-22*t+2.8*sin(t*pi),lambda t:32-16*t+3.4*sin(t*pi),twist,4.7,2 if far else 3,2 if far else 4)
def make(far):
 nv=56 if far else 116;p=[];tier=1 if far else 2
 seat_top=[(0,0),(.19,.15),(.36,.22),(.52,.24),(.66,.03),(.77,-.25),(.84,-.55),(.91,-1.35),(.955,-2.7),(.984,-5.25),(1.,-9.2),(1.006,-15.),(1.004,-22.6),(.994,-29.),(.972,-33.2),(.924,-35.8),(.68,-36.7),(.35,-37.),(0,-37.)]
 back_front=[(0.,0),(.20,0),(.40,.1),(.60,0),(.73,-.15),(.84,-.35),(.93,-1.2),(.975,-3.3),(.994,-6.5),(1.002,-11.4),(.996,-17.7),(.975,-22.3),(.936,-24.7),(.70,-25.),(.33,-25.),(0.,-25.)]
 if far:seat_top=[x for j,x in enumerate(seat_top)if j not in [1,3,6,8,11,13,16]];back_front=[x for j,x in enumerate(back_front)if j not in [1,3,5,7,10,13]]
 p.append(skin('Tailored_oxblood_saddle_seat','cloth','seat',seat_top,nv))
 p.append(skin('Tailored_wrapping_lumbar_and_shoulder_back','cloth','back',back_front,nv))
 # Back and underside are a separate molded structural shell, with a fine seam/shadow and full mating flange.
 p.append(skin('Injection_formed_vaulted_underpan','poly','seat',[(0,-36.9),(.65,-36.6),(.928,-35.3),(.969,-33.4),(.982,-33.45),(.98,-37.2),(.932,-42.0),(.70,-48.),(.36,-54.5),(0,-56.)],64 if far else 96))
 p.append(skin('Shaped_back_external_shell','poly','back',[(0,-24.85),(.72,-24.8),(.935,-24.1),(.972,-22.55),(.979,-23.7),(.975,-26.8),(.94,-30.),(.72,-33.4),(.40,-34.9),(0,-35.4)],64 if far else 96))
 for mode,num,rr,offset,th in [('seat',nv,1.001,-10.5,1.75),('back',nv,.996,-8.1,1.5)]:
  ps=[nodeat(mode,rr,i*tau/num,offset)for i in range(num)];p.append(rim_tube('Continuous_sewn_'+mode+'_edge_welt','welt',ps,th,5 if far else 8,mode))
 # Tailored double forward darts: near-only individual low halved thread loops seated into actual fabric channel.
 if not far:
  for s in [-1.,1.]:
   for j in range(27):
    z=-98.+j*7.8;x=s*(160.1+.84*sin(z/110.));points=[]
    for dz,h in [(0.,-.17),(1.1,.54),(3.6,.55),(4.7,-.17)]:
     points.append((x,seatform(x,z+dz)+h,z+dz))
    p.append(swept('Closed_stitch_'+str(int(s))+'_'+str(j),'welt',points,1.18,.64,[1,0,0],.17,1,1,'seat',.05))
 # Each molded nylon glide has a cyclic foot groove and a real seated bearing. Four supports, no casters.
 for i in range(4):
  theta=pi/4+i*tau/4;xc=300*.955*sin(theta);zc=292*.955*cos(theta)
  p.append(spoke(i,far));p.append(turn('Quiet_glide_and_captive_stem_'+str(i),'rubber',[(0,0),(13.,0),(16.4,.6),(18.2,2.4),(18.7,4.7),(18.4,6.7),(16.8,8.2),(10.5,9.1),(9.4,10.5),(9.2,18.7),(0,18.7)],xc,zc,20 if far else 32))
 p.append(turn('Four_way_die_cast_hub','frame',[(0,72),(28,72),(36.5,78),(42,89),(44.3,110),(43.6,119),(40,124),(33,128),(0,128)],0,0,32 if far else 52))
 p.append(turn('Pedestal_column_stepped_with_collar','frame',[(0,114),(26,114),(30.8,119),(32.,129),(32.,328),(30.,338),(27.,341),(25.1,341.5),(24.8,366),(27.,371),(31,379),(31,383),(0,383)],0,0,32 if far else 56))
 p.append(turn('Bright_formed_stem_seating_ring','bright',[(23.5,338),(28.6,338),(29.6,339.2),(29.5,342.4),(27.4,343.2),(23.5,343.2)],0,0,32 if far else 48))
 for side in [-1,1]:
  s=float(side)
  # Seat receiver bridge and true rear yoke; no free-floating back enclosure.
  p.append(swept('Pedestal_receiver_seat_branch_'+str(side),'frame',[(s*9,374,0),(s*35,381,-2),(s*78,390,-4),(s*129,397,0),(s*156,409,4)],lambda t:59-12*t,lambda t:17.5-4*t,[0,0,1],3.3,2 if far else 3,2 if far else 4))
  p.append(swept('Rear_shell_yoke_'+str(side),'frame',[(s*100,395,-76),(s*100,393,-126),(s*102,390,-167),(s*105,389,-188),(s*108,393,-205),(s*109,406,-216),(s*110,434,-224),(s*111,480,-225),(s*111,500,-215.1),(s*111,518,-213.2),(s*110.5,540,-216.05),(s*110,558,-218.)],lambda t:31-4*t,lambda t:17+3*sin(t*pi),[1,0,0],5.4,2 if far else 3,2 if far else 4))
  p.append(swept('Curved_cantilever_arm_'+str(side),'frame',[(s*147,402,-93),(s*182,401,-97),(s*209,400,-102),(s*227,401,-104),(s*239,410,-106),(s*247,429,-106),(s*250,471,-106),(s*248,522,-102),(s*245,562,-89),(s*246,585,-58),(s*246,592,-15),(s*245,594,46),(s*244,591,98)],lambda t:24+3.5*sin(t*pi),lambda t:16.5-3.5*t,[1,0,0],4.8,2 if far else 3,2 if far else 4))
  p.append(swept('Rounded_molded_palm_rest_'+str(side),'poly',[(s*245,589,-89),(s*247,597,-66),(s*248,600,-17),(s*249,602,38),(s*249,601,78),(s*247,598,109),(s*245,594,119)],lambda t:(22.+22*sin(pi*t)**.58),lambda t:13.+4.*sin(pi*t),[1,0,0],5.0,2 if far else 4,2 if far else 5,end_bevel=2.0))
 return p
def write(lv,ps):
 out=A/'meshes';out.mkdir(parents=True,exist_ok=True);res={};allparts=[]
 for role in sorted(set(m.role for m in ps)):
  V=[];ns={};uvs={};Fs=[]
  for p in [v for v in ps if v.role==role]:
   vv,ff,normals,rec=p.inspect();rec['local_UV_orientation']=p.axis;allparts.append(rec);start=len(V);V+=vv.tolist();adj=defaultdict(list);axis=p.axis
   for i,tri in enumerate(ff):
    for x in tri:adj[x].append(i)
   Fs+=['# component '+p.name]
   for i,tri in enumerate(ff):
    pts=vv[tri];normal=normals[i];dom=int(np.argmax(abs(normal)));axes={0:(2,1),1:(0,2),2:(0,1)}[dom]
    if role in ['cloth','welt']:
     if axis=='seat' and abs(normal[1])>.27:axes=(0,2)
     if axis=='back' and abs(normal[2])>.27:axes=(0,1)
    uv=pts[:,axes]/(.33 if role=='cloth'else .157 if role=='welt'else .163)
    u,v=uv[1]-uv[0],uv[2]-uv[0]
    if abs(u[0]*v[1]-u[1]*v[0])<1e-12:uv=pts[:,{0:(2,1),1:(0,2),2:(0,1)}[dom]]/.21
    refs=[]
    for k,idx in enumerate(tri):
     near=normals[adj[idx]];N=norm(near[(near@normal)>.74].sum(0));nn=ns.setdefault(tuple(np.round(N,7)),len(ns)+1);ut=uvs.setdefault(tuple(np.round(uv[k],8)),len(uvs)+1);refs.append(f'{start+idx+1}/{ut}/{nn}')
    Fs+=['f '+' '.join(refs)]
  title=f'SM_Atley_{role}_{lv}.obj';b=('# Original Atley visitor chair (Y-up metres). '+role+'\n'+'\n'.join(['v %.7f %.7f %.7f'%tuple(x) for x in V]+['vt %.8f %.8f'%x for x in uvs]+['vn %.7f %.7f %.7f'%x for x in ns]+Fs)+'\n').encode();(out/title).write_bytes(b);res[title]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
 return {'tier':lv,'triangles':sum(p['triangles']for p in allparts),'closed_components':len(allparts),'components':allparts,'files':res}
if __name__=='__main__':
 q={l:write(l,make(l=='Far'))for l in ['Near','Far']};(R/'proof/geometry.json').write_text(json.dumps(q,sort_keys=True,indent=2)+'\n');print([(k,o['closed_components'],o['triangles'])for k,o in q.items()])
