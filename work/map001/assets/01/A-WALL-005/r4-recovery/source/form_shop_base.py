"""New A-WALL-005 R4 construction, not lost R3b source: metric rounded street-to-alley corner
with eight courses of running-bond purpose-formed glazed architectural faience. Height data are
registered to real individual CC0 worn ceramic samples; original floor stock/roughness is not
misrepresented as photographic green wall enamel. The physical green finish is separately specified."""
from pathlib import Path
import sys, math, json, hashlib
import numpy as np
from PIL import Image
src,out,material,plaster_h,rec = map(Path,sys.argv[1:6]);sys.path.insert(0,str(src));assert hashlib.sha256((src/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
import part_io as io
io.OUT=out;out.mkdir(exist_ok=True,parents=True)
R=.16;S=3.84;B=S+R*math.pi/2;END=B+.59
def frame(s):
 if s<S:return s,.25,0.,1.
 if s<B:
  t=(s-S)/R;return S+R*math.sin(t),.09+R*math.cos(t),math.sin(t),math.cos(t)
 return 4.,.09-(s-B),1.,0.
def pos(s,y,q):
 x,z,nx,nz=frame(s);return x+q*nx,y,z+q*nz
def n(s,k=1):
 _,_,x,z=frame(s);return x*k,0.,z*k
def tang(s,k=1):
 _,_,x,z=frame(s);return z*k,0.,-x*k
def panelstations(a,b,far,spacing):
 # Common angular skeleton for every ceramic, bedding, masonry and fenestration tier.
 cut={a,b};k=8 if far else 28
 for v in [S+(B-S)*j/k for j in range(k+1)]:
  if a<v<b:cut.add(v)
 for x0,x1 in [(a,min(b,S)),(max(a,B),b)]:
  if x1>x0:
   m=max(1,math.ceil((x1-x0)/spacing))
   for i in range(m+1):cut.add(x0+(x1-x0)*i/m)
 return sorted(set(round(v,9) for v in cut))
def tri(m,p,uv,hn):
 d=[p[1][k]-p[0][k] for k in range(3)];e=[p[2][k]-p[0][k] for k in range(3)];nn=(d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0])
 if sum(i*j for i,j in zip(nn,hn))<0:p=[p[0],p[2],p[1]];uv=[uv[0],uv[2],uv[1]]
 m.tri(*p,uv=uv)
def quad(m,p,uv,h):
 tri(m,p[:3],uv[:3],h);tri(m,[p[0],p[2],p[3]],[uv[0],uv[2],uv[3]],h)
def arcl(a,s,q):return s-a+max(0.,min(s,B)-max(a,S))*q/R
h=np.asarray(Image.open(material/'TEX_URB_Sablewick_RegisteredHeight16_005.png'),dtype=np.float64);assert h.shape==(2048,2048)
ph=np.asarray(Image.open(plaster_h),dtype=np.float64);assert ph.ndim==2
def bil(im,u,v,wrap=False):
 ht,w=im.shape
 if wrap:u=u%1.;v=v%1.
 x=min(w-1,max(0.,u*w-.5));y=min(ht-1,max(0.,(1.-v)*ht-.5));i=int(x);j=int(y);t=x-i;r=y-j
 return (im[j,i]*(1-t)+im[j,min(i+1,w-1)]*t)*(1-r)+(im[min(j+1,ht-1),i]*(1-t)+im[min(j+1,ht-1),min(i+1,w-1)]*t)*r
def save(m,base,far):
 name='SM_URB_Sablewick'+base+('_LOD1' if far else '')+'_005.obj';r=m.save(name);path=out/name
 with path.open('rb+') as f:
  # retain simple portable editable OBJ without rewriting positions
  data=f.read();f.seek(0);f.write(data.replace(b'# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates',b'# Map001 Sablewick R4, originally authored angular/metric porcelain and shell data'));f.truncate()
 r.update(bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest());return r
def field(m,a,b,y0,y1,row,col,seq,far):
 a+=.00155;b-=.00155;y0+=.00155;y1-=.00155;w=b-a;ht=y1-y0
 radius=.0019 if not far else .0018;ix=(col*5+row*7+(col//4)*3+int(col>=16)*2)%16
 length=arcl(a,b,.022);u_span=length/.394;v_span=ht/.394
 assert .05<w and u_span<.985 and 0<v_span<.5
 fu=.007+(.984-u_span)*(((seq*13+ix*2)%41)/40);fv=.007+(.984-v_span)*(((seq*7+ix*3)%31)/30)
 def chart(s,y):
  return ((ix%4+fu+arcl(a,s,.02)/.394)*.25,(ix//4+fv+(y-y0)/.394)*.25)
 # Crown height varies by a very small lot tolerance; local grain follows the photograph in situ.
 datum=.01910+.00011*((row*7+col*3)%9-4);glaze=.00036+.000055*((row*5+col*2)%6)
 def radius_inset(v):
  d=min(max(v,0.),max(0.,ht-v));return 0. if d>=radius else radius-math.sqrt(max(0.,radius*radius-(radius-d)**2))
 def eval(s,y,face):
  t=(s-a)/w;r=y-y0;inset=radius_inset(r)
  # Only outer first 3.5mm are curved: the circular outside wall cross-section remains on the shared datum.
  ds=min(1.,max(0.,1-(s-a)/.0035))*inset - min(1.,max(0.,1-(b-s)/.0035))*inset
  ss=s+ds;uv=chart(ss,y)
  if face:
   rel=max(-.00047,min(.00047,(bil(h,*uv)-35353.)*.00000013))
   along=min((ss-a-inset),(b-inset-ss),r,ht-r)
   # Rolled section, not a normal-map chamfer. Centre is smoother than a chipped structural brick.
   edge=max(.0,min(1.,1.-max(0.,along)/.00128));edge=1.-math.sqrt(max(0.,1.-edge*edge))
   crown=glaze*math.sin(math.pi*t)*math.sin(math.pi*r/ht)
   q=datum+rel+crown-.00114*edge
  else:q=.0035
  return pos(ss,y,q),uv,ss,q
 ss=set(panelstations(a,b,far,.070 if not far else .23));yy=set([y0,y1])
 for d in ([.00039,.00105,.0019,.0035] if not far else [.00128,.0035]):
  ss.update([a+d,b-d]);yy.update([y0+d,y1-d])
 num=4 if not far else 2
 yy.update(y0+ht*k/num for k in range(1,num));ss=sorted(set(round(v,8) for v in ss));yy=sorted(set(round(v,8) for v in yy))
 ev={(s,y,f):eval(s,y,f) for s in ss for y in yy for f in (True,False)}
 for s0,s1 in zip(ss,ss[1:]):
  for v0,v1 in zip(yy,yy[1:]):
   idx=[(s0,v0),(s1,v0),(s1,v1),(s0,v1)]
   for fc in (True,False):
    vv=[ev[s,y,fc] for s,y in idx];quad(m,[v[0] for v in vv],[v[1] for v in vv],n((s0+s1)*.5,1 if fc else -1))
  for y,k in [(yy[0],-1.),(yy[-1],1.)]:
   vv=[ev[s,y,f] for s,f in [(s0,True),(s1,True),(s1,False),(s0,False)]];quad(m,[v[0] for v in vv],[(v[1][0],v[1][1]+(v[3]-.0035)/(.394*4.)) for v in vv],(0,k,0))
 for s,k in [(ss[0],-1.),(ss[-1],1.)]:
  for ya,yb in zip(yy,yy[1:]):
   vv=[ev[s,y,f] for y,f in [(ya,True),(yb,True),(yb,False),(ya,False)]];quad(m,[x[0] for x in vv],[(v[1][0]+(v[3]-.0035)/(.394*4.),v[1][1]) for v in vv],tang(s,k))
 return dict(row=row,column=col,ID=seq,bounds_m=[a,b,y0,y1],formed_corner=a<S and b>B,cell=ix,source_offset_uv=[fu,fv],nominal_face=datum,front_face_span_m=[min(v[3] for (s,y,f),v in ev.items() if f),max(v[3] for (s,y,f),v in ev.items() if f)],front_samples_s_y=[len(ss),len(yy)])
def build_tiles(far):
 m=io.Mesh();rows=[];idx=0
 for row in range(8):
  a=S-(.042 if row%2==0 else .021);b=B+(.022 if row%2==0 else .045)
  # One staggered first and last course cutoff, all others whole regularly set hand stock.
  front=[0.]+(([a*.5/16]+[a*(k+.5)/16 for k in range(1,16)]+[a]) if row%2 else [a*k/16 for k in range(1,17)])
  assert front==sorted(set(front))
  length=END-b
  back=[b,b+length*(.39 if row%2 else .30),b+length*(.78 if row%2 else .68),END];cuts=front+back
  ya=.145+.8817*row/8;yb=.145+.8817*(row+1)/8
  for col,(s0,s1) in enumerate(zip(cuts,cuts[1:])):rows.append(field(m,s0,s1,ya,yb,row,col,idx,far));idx+=1
 assert sum(1 for r in rows if r['formed_corner'])==8
 return save(m,'GlazedField',far),rows
def length_profile(base,low,hi,ss,yy,proj,back_metric,far):
 m=io.Mesh();tex=2.;faces={}
 for ss0 in ss:
  for y in yy:
   t=(y-low)/(hi-low);front=proj(ss0,y);back=back_metric if isinstance(back_metric,float) else back_metric(ss0,y)
   for fc,q in [(True,front),(False,back)]:faces[ss0,y,fc]=pos(ss0,y,q)
 for a,b in zip(ss,ss[1:]):
  for l,t in zip(yy,yy[1:]):
   ix=[(a,l),(b,l),(b,t),(a,t)]
   for fc in (True,False):quad(m,[faces[s,y,fc] for s,y in ix],[(s/tex,y/tex) for s,y in ix],n((a+b)/2,1 if fc else -1))
  for y,k in [(yy[0],-1.),(yy[-1],1.)]:
   ix=[(a,True),(b,True),(b,False),(a,False)];outp=[faces[s,y,fc] for s,fc in ix];quad(m,outp,[(s/tex,(float(proj(s,y)) if fc else back_metric)/tex) for s,fc in ix],(0,k,0))
 for s,k in [(ss[0],-1.),(ss[-1],1.)]:
  for l,t in zip(yy,yy[1:]):
   ix=[(l,True),(t,True),(t,False),(l,False)];quad(m,[faces[s,y,f] for y,f in ix],[((proj(s,y) if f else back_metric)/tex,y/tex) for y,f in ix],tang(s,k))
 return save(m,base,far)
def body(far):
 # Explicit triangulation of the concave L in four actual simple strips/fans; no overlapping corner boxes.
 m=io.Mesh();qs=panelstations(0,END,far,10);qs=[v for v in qs if v<=B+.00000001]
 rim=[(0.,0.)]+[(frame(s)[0],frame(s)[1]) for s in qs]+[(4.,-.5),(3.75,-.5),(3.75,0.)]
 # Deterministic ear-clip of a clockwise simple concave footprint. No convex hull bridging the reentrant corner.
 poly=list(range(len(rim)));areas=[]
 def cr(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 sign=1 if sum(rim[i][0]*rim[(i+1)%len(rim)][1]-rim[(i+1)%len(rim)][0]*rim[i][1] for i in range(len(rim)))>0 else -1
 while len(poly)>3:
  for j,cur in enumerate(poly):
   pre=poly[j-1];nxt=poly[(j+1)%len(poly)];A,C,D=[rim[v] for v in [pre,cur,nxt]]
   if sign*cr(A,C,D)<=1e-12:continue
   if any(all(sign*cr(x,y,rim[q])>=-1e-12 for x,y in [(A,C),(C,D),(D,A)]) for q in poly if q not in (pre,cur,nxt)):continue
   areas.append((pre,cur,nxt));del poly[j];break
  else:raise AssertionError('simple L triangulation')
 areas.append(tuple(poly))
 for yi,sg in [(0.,-1.),(3.,1.)]:
  for co in areas:
   pp=[(rim[i][0],yi,rim[i][1]) for i in co];tri(m,pp,[(x/2,z/2) for x,y,z in pp],(0,sg,0))
 for j,(x,z) in enumerate(rim):
  u,v=rim[(j+1)%len(rim)];d=math.hypot(u-x,v-z)
  pp=[(x,0,z),(u,0,v),(u,3,v),(x,3,z)];quad(m,pp,[(0,0),(d/2,0),(d/2,1.5),(0,1.5)],(sign*(v-z),0,-sign*(u-x)))
 return save(m,'WallGround',far)
def substrate(far):
 ss=panelstations(0,END,far,.145 if not far else .37);q0=.0035
 bed=length_profile('SettingBed',.143,1.145,ss,[.143,1.145],lambda s,y:q0,0.,far)
 ss=panelstations(0,END,far,.060 if not far else .19)
 upperY=[1.1455+(3-1.1455)*j/(31 if not far else 10) for j in range((31 if not far else 10)+1)]
 pmed=float(np.median(ph))
 def plaster(s,y):
  u=s/2.;v=y/2.;edge=min(1.,max(0.,min(s,END-s,y-1.1455,3.-y)/.04))
  return .0205+max(-.00095,min(.00095,(bil(ph,u,v,True)-pmed)*.00000017))*edge
 upper=length_profile('UpperPlaster',1.1455,3.,ss,upperY,plaster,0.,far)
 # cast base supported by masonry, with real weep roll and eased top, height 143mm
 prof=[(0.,.034),(.0038,.0392),(.011,.0416),(.026,.0404),(.114,.0404),(.128,.0453),(.134,.046),(.140,.0439),(.143,.037)]
 def toe(s,y):return dict(prof)[y]
 toeo=length_profile('CastToe',0.,.143,panelstations(0,END,far,.19 if not far else .35),[p[0] for p in prof],toe,0.,far)
 return [bed,upper,toeo]
res=dict(asset='A-WALL-005',revision='R4 source recovery/new design',registered_half_open_run=False,wall_brief='4m front, .75m total return from outer street face to back cut, 3m tall. Functional opaque static architecture only. No frame, door or opening.',roles={},materials={'green_physical':'independently art-directed original enamel over real named optical stock','donor_height_sha256':hashlib.sha256((material/'TEX_URB_Sablewick_RegisteredHeight16_005.png').read_bytes()).hexdigest(),'upper_plaster_height_sha256':hashlib.sha256(plaster_h.read_bytes()).hexdigest()})
for far in (False,True):
 b,units=build_tiles(far);rest=[body(far)]+substrate(far);res['roles']['Far' if far else 'Near']=dict(field=b,units=units,other=rest)
rec.write_text(json.dumps(res,indent=1)+'\n');print([(k,v['field']['triangles'],v['field']['bytes'],len(v['units']),[d['triangles'] for d in v['other']]) for k,v in res['roles'].items()])
