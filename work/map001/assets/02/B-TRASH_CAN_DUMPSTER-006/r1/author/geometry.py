"""Kinsley Mews original static curved wall-side litter bin, real closed punched sheet.
Metric +Y up, +Z front. Actual decorative prop, not functional mechanical design."""
from pathlib import Path
from collections import defaultdict
import sys,os,hashlib,math,json
import numpy as np
R=Path(__file__).resolve().parents[1]
P=Path(os.environ.get('KINSL_NATIVE_PROJECT',str(R.parent/'brookmere/production'))).resolve()
A=P/'Map001/Props/B-TRASH_CAN_DUMPSTER-006';O=R/'proof'
helper=Path(os.environ.get('MAP001_CLOSED_MESH_HELPER',str(R.parent/'branwick/author/closed_mesh.py'))).resolve()
assert hashlib.sha256(helper.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256']
sys.path.insert(0,str(helper.parent))
from closed_mesh import Part,contour
Z0=-.065
def dcont(w,d,b,na):
 arc=[(w*math.sin(-math.pi/2+math.pi*i/na),Z0+d*math.cos(-math.pi/2+math.pi*i/na))for i in range(na+1)]
 r=min(.008,b*.25,w*.15)
 return arc+[(w,Z0-b+r),(w-r,Z0-b),(-w+r,Z0-b),(-w,Z0-b+r)]
def d_loft(name,role,levels,na,closed=False):
 p=Part(name,role);rings=[p.ring([(x,y,z)for x,z in dcont(w,d,b,na)])if w else [p.vtx((0,y,Z0))]for y,w,d,b in levels]
 p.profile_rings=[len(v)for v in rings];p.profile_loop=closed
 return p.seal(rings,closed)
def d_block(name,role,a,b,w,d,zback,na,e=.002):
 return d_loft(name,role,[(a,0,0,0),(a,w-e,d-e,zback-e),(a+e,w,d,zback),(b-e,w,d,zback),(b,w-e,d-e,zback-e),(b,0,0,0)],na)
def rectangular(name,role,c,axis,a,b,w,h,n,e=.0018):
 p=Part(name,role);x0,y0,z0=c;levels=[(a,0,0,0),(a,w-e,h-e,.006),(a+e,w,h,.008),(b-e,w,h,.008),(b,w-e,h-e,.006),(b,0,0,0)]
 rings=[]
 for g,x,z,r in levels:
  coords=contour(x,z,r,2,n)if x else [(0.,0.)]
  q=[(x0+i,y0+j,z0+g)for i,j in coords]if axis=='z'else [(x0+g,y0+j,z0+i)for i,j in coords]
  rings.append(p.ring(q))
 return p.seal(rings)
def panel(tier):
 """Welded actual sheet with fifty-four through-holes; closed manifold, no transparency/decals.
 Outer and inner surface patches share all common edge indices; individual hole walls are actual beveled mesh."""
 near=tier=='Near';N=16 if near else 8;cols,rows=9,8
 p=Part('Continuously_Punched_D_Curved_Front_Skin','paint')
 starts={};edge=defaultdict(list);angles=np.arange(N)*2*math.pi/N
 u0=-math.pi/2;u1=math.pi/2;y0=.086;y1=.647;du=(u1-u0)/cols;dy=(y1-y0)/rows
 def vtx(layer,u,y):
  key=(round(layer,6),round(u,12),round(y,12))
  if key not in starts:
   w=.207-layer;d=.193-layer
   starts[key]=p.vtx((w*math.sin(u),y,Z0+d*math.cos(u)))
  return starts[key]
 holes=[]
 for i in range(cols):
  for j in range(rows):
   uc=u0+(i+.5)*du;yc=y0+(j+.5)*dy;boundary=[]
   for th in angles:
    c,s=math.cos(th),math.sin(th);scale=1./max(abs(c),abs(s))
    boundary.append((uc+c*scale*du/2,yc+s*scale*dy/2))
   outer=[vtx(0,*q)for q in boundary];inner=[vtx(.003,*q)for q in boundary]
   for k in range(N):
    a,b=outer[k],outer[(k+1)%N];edge[tuple(sorted((a,b)))].append((a,b,inner[k],inner[(k+1)%N]))
   if 1<=j<=6:
    # Authentic punched elongated oval, real beveled edge into a 3mm sheet. Not a transparency substitute.
    rings=[]
    for layer,hu,hy in [(0,.061,.022),(.0006,.058,.0214),(.0024,.058,.0214),(.003,.061,.022)]:
     rings.append([vtx(layer,uc+hu*math.cos(th),yc+hy*math.sin(th))for th in angles])
    p.between(outer,rings[0])
    for a,b in zip(rings,rings[1:]):p.between(a,b)
    p.between(rings[-1],inner)
    holes.append({'column':i,'row':j,'u_rad':float(uc),'y_m':float(yc),'outer_center':[.207*math.sin(uc),yc,Z0+.193*math.cos(uc)],'half_width_param_radians':.061,'half_height_m':.022})
   else:
    p.between(outer,[vtx(0,uc,yc)]);p.between([vtx(.003,uc,yc)],inner)
 for k,ls in edge.items():
  assert len(ls)in(1,2),(k,ls)
  if len(ls)==1:
   oa,ob,ia,ib=ls[0];p.tri(oa,ia,ib);p.tri(oa,ib,ob)
 p.holes=holes
 return p
def make(tier):
 near=tier=='Near';n=7 if near else 3;na=60 if near else 28
 out=[]
 out.append(d_block('Separate_Grade_D_Plinth','base',0,.045,.207,.195,.046,na,.004))
 out.append(d_block('Hidden_Inner_Load_Seat','base',.040,.100,.200,.189,.042,na,.003))
 out.append(d_loft('Lower_Returned_Skin_Carrier','zinc',[(.078,.202,.188,.043),(.083,.213,.200,.049),(.096,.214,.201,.049),(.105,.210,.196,.047),
 (.105,.195,.182,.036),(.099,.192,.179,.035),(.088,.193,.180,.036),(.079,.200,.187,.041)],na,True))
 out.append(panel(tier))
 # Three separate pressed rear/side returns, actual overlaps only at closed seam.
 out.append(rectangular('Flat_Rear_Service_Skin','paint',(0,.365,-.107),'z',-.0025,.0025,.205,.283,n,.0014))
 for i,s in enumerate((-1,1)):
  out.append(rectangular('Pressed_Edge_Return_'+str(i),'paint',(s*.205,.367,-.087),'x',-.003,.003,.024,.278,n,.0012))
 # Inset true volume liner. Actual bottom at .095; walls taper and roll into the native upper seat.
 out.append(d_loft('Deep_Empty_Independent_D_Liner','liner',[
 (.096,0,0,0),(.096,.182,.170,.032),(.100,.187,.175,.035),(.129,.188,.176,.035),
 (.620,.195,.184,.038),(.649,.196,.185,.039),(.659,.195,.184,.038),
 (.659,.188,.177,.031),(.655,.185,.174,.029),(.630,.185,.174,.029),(.119,.179,.167,.026),(.110,.177,.165,.025),(.110,0,0,0)],na))
 # The rounded returned rim seats into separate liner and front/rear shell, preserving the full opening.
 out.append(d_loft('Raised_Contoured_Returned_Upper_Rim','zinc',[
 (.635,.205,.191,.043),(.640,.212,.201,.048),(.648,.218,.207,.050),(.661,.219,.208,.051),
 (.672,.216,.205,.048),(.678,.211,.200,.044),(.678,.181,.170,.026),(.674,.177,.166,.024),
 (.662,.176,.165,.024),(.650,.178,.167,.026),(.644,.188,.178,.036),(.642,.202,.190,.041),(.637,.204,.191,.042)],na,True))
 return out
def ring_uv(p,v):
 ls=getattr(p,'profile_rings',[]);non=[x for x in ls if x>1]
 if not non or len(set(non))!=1:return None
 cols=non[0];starts=np.r_[0,np.cumsum(ls)];rings=[v[starts[i]:starts[i+1]]for i in range(len(ls))]
 ref=max((q for q in rings if len(q)>1),key=lambda a:np.linalg.norm(np.ptp(a,axis=0)))
 dl=np.linalg.norm(np.roll(ref,-1,axis=0)-ref,axis=1);u=np.r_[0,np.cumsum(dl)];u=u/u[-1]*max(1,round(u[-1]/.36))
 vs=[0.]
 for a,b in zip(rings,rings[1:]):
  if len(a)==1:a=np.repeat(a,cols,axis=0)
  if len(b)==1:b=np.repeat(b,cols,axis=0)
  vs.append(vs[-1]+np.linalg.norm(a-b,axis=1).mean())
 if p.profile_loop:vs.append(vs[-1]+np.linalg.norm(rings[-1]-rings[0],axis=1).mean())
 return cols,starts,rings,u,np.array(vs)/.36
def write():
 O.mkdir(exist_ok=True);(A/'meshes').mkdir(parents=True,exist_ok=True);stats={};holes={}
 for tier in ('Near','Far'):
  groups=defaultdict(list);stats[tier]=[]
  for p in make(tier):groups[p.role].append(p)
  for role,parts in groups.items():
   vi=ti=ni=0;lines=['# Original Kinsley Mews curved through-punched sheet and D liner; metric +Y up; static decorative mesh.']
   for p in parts:
    v,f,fn,vn,meta=p.compute();stats[tier].append(meta);lines.append('o '+p.name);lines+=['v %.7f %.7f %.7f'%tuple(q)for q in v]
    ring=ring_uv(p,v)
    if hasattr(p,'holes'):holes[tier]=p.holes
    for ff,nn in zip(f,fn):
     axis=int(np.argmax(np.abs(nn)));norm=vn[ff].copy();vv=v[ff]
     # Closed curved actual punched skin remains smooth on the authored front profile; physically beveled hole walls.
     if ring is None and not hasattr(p,'holes') and abs(nn[axis])>.995:norm[:]=nn
     lines+=['vn %.7f %.7f %.7f'%tuple(q)for q in norm]
     if hasattr(p,'holes'):
      u=np.arctan2(vv[:,0]/.207,(vv[:,2]-Z0)/.193);uv=np.stack(((u+math.pi/2)/math.pi,(vv[:,1]-.075)/.60),axis=1)
     elif ring is not None:
      cols,start,rings,u,vs=ring;j=np.searchsorted(start,ff,side='right')-1;i=ff-start[j]
      i=np.where((i==0)&(i.max()==cols-1)&np.array([len(rings[k])>1 for k in j]),cols,i)
      if p.profile_loop:j=np.where((j==0)&(j.max()==len(rings)-1),len(rings),j)
      uu=u[i].copy();poles=np.array([len(rings[k%len(rings)])==1 for k in j]);uu[poles]=uu[~poles].mean() if np.any(poles)else 0.
      uv=np.stack((uu,vs[j]),axis=1)
     elif role=='paint':
      uv=np.stack(((vv[:,0]+.23)/.46 if axis==2 else (vv[:,2]+.14)/.29,(vv[:,1]-.075)/.60),axis=1)
     else:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/.36
     lines+=['vt %.6f %.6f'%tuple(q)for q in uv];lines+=['f '+' '.join('%d/%d/%d'%(vi+int(a)+1,ti+k+1,ni+k+1)for k,a in enumerate(ff))];ti+=3;ni+=3
    vi+=len(v)
   (A/'meshes'/f'SM_Kinsley_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');(O/'actual-punched-hole-coordinate-index.json').write_text(json.dumps(holes,indent=2)+'\n')
 print('KINSLEY_GEOMETRY',[(t,len(x),sum(q['triangles']for q in x),len(holes[t]))for t,x in stats.items()])
if __name__=='__main__':write()
