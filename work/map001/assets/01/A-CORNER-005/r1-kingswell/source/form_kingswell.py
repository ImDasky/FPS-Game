"""Kingswell A-CORNER-005. A 1m+1m genuine convex L socket, separately modeled alternating header/stretcher brick bond and
projecting vertical-soldier stringcourse. Bricks use actual fired-clay rectangles from Bricks085, placed with physical relief;
seams are real recessed mortar channels charted to actual neutral mortar pixels, not fake AO or noise.
Usage: python form_kingswell.py <verified brick source dir> <verified plaster source dir> <native dir>
"""
import sys,math,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,label,binary_erosion,find_objects,uniform_filter
import surface_kernel as K
B,P,O=map(Path,sys.argv[1:]);K.configure(B,P,O);H=K.H
rgb=K.read(B/'TEX_URB_Brick_Aged_001_BaseColor.png','a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836').astype(float)
# Reuse original photograph mortar segmentation, then inscribed real fired-clay source crops with no synthetic color.
neutral=gaussian_filter(rgb[:,:,0]-rgb[:,:,1],1.,mode='wrap')<23.5;labs,_=label(neutral);ids=np.unique(labs[neutral.mean(axis=1)>.82]);m=np.isin(labs,ids[ids>0])
L,_=label(binary_erosion(~m,iterations=2))
crops={'header':[],'stretch':[]}
for i,box in enumerate(find_objects(L),1):
 if box is None:continue
 Y,X=box;w=X.stop-X.start;h=Y.stop-Y.start
 if not(48<h<71 and (82<w<122 or 182<w<245)):continue
 x0,x1=X.start+6,X.stop-6;y0,y1=Y.start+5,Y.stop-5
 if x0<2 or x1>2046 or y0<2 or y1>1022:continue
 frac=float((~m[y0:y1,x0:x1]).mean())
 if frac<.97:continue
 hh=H[y0:y1,x0:x1]
 c=dict(id=i,rect=[x0,x1,y0,y1],fired_clay_fraction=frac,height_median=float(np.median(hh)),height_std=float(np.std(hh)))
 crops['header' if w<130 else 'stretch'].append(c)
assert len(crops['header'])>=25 and len(crops['stretch'])>=15,(len(crops['header']),len(crops['stretch']))
# Genuine neutral strip for beds and a real tall photographed mortar joint for heads.
mh=[650,1050,1019,1023];assert float(m[mh[2]:mh[3],mh[0]:mh[1]].mean())>.98
f=uniform_filter(m.astype('f4'),size=(52,7),mode='constant')
mask=(f>.995);mask[:32]=False;mask[-32:]=False;mask[:,:12]=False;mask[:,-12:]=False
yy,xx=np.nonzero(mask);assert len(yy)>0
j=len(yy)//2;mv=[int(xx[j]-3),int(xx[j]+4),int(yy[j]-26),int(yy[j]+26)]
assert float(m[mv[2]:mv[3],mv[0]:mv[1]].mean())>.98
def chart(rect,a,b,rot=False):
 x0,x1,y0,y1=rect;a=np.asarray(a);b=np.asarray(b)
 if rot:a,b=b,1-a
 return np.column_stack(((x0+(x1-x0)*a)/2048,1-(y1-(y1-y0)*b)/1024))
def crop(width,soldier,serial,face):
 typ='stretch' if soldier or width>.155 else 'header';arr=crops[typ]
 return arr[(serial*17+face*13+7)%len(arr)]
# True convex structural socket. Stepped primary recess physically goes to z=-.10 / x=.90.
core=K.Mesh('StructuralCore')
plan=[(0,-.018),(.535,-.018),(.535,-.100),(.900,-.100),(.900,-.465),(.982,-.465),(.982,-1),(.75,-1),(.75,-.25),(0,-.25)]
K.extrude(core,'Recessed full-height L structural core',plan,0,3,lambda y,x,z:(x,y,z))
roles={'Core':core.write()}
# Closed plaster surfaces retain 2m shared UV scale and exact source edge datum; no source noise.
for tier,step in [('Near',.038),('Far',.105)]:
 pl=K.Mesh('Plaster'+tier)
 for name,s0,s1,q,dep,xf,u in [('FrontWing',0,.535,0,.022,lambda s,y,q:(s,y,q),0),('SideWing',.465,1,1.,.022,lambda s,y,q:(q,y,-s),-.5),('RearFront',0,.75,-.25,-.016,lambda s,y,q:(s,y,q),0),('RearSide',.25,1,.75,-.016,lambda s,y,q:(q,y,-s),-.5)]:
  K.patch(pl,name,s0,s1,0,3,q,dep,xf,np.array([u,0.]),K.pl,2,2,step,.004,False,True)
 roles['Plaster'+tier]=pl.write()
# Real small cast crown closes top above standard bond; exact 3m height and shoulder.
trim=K.Mesh('CastTopTermination')
K.extrude(trim,'Continuous cast top termination',[ (.535,-.077),(1.022,-.077),(1.022,-.465),(.908,-.465),(.908,-.105),(.535,-.105)],2.953,3,lambda y,x,z:(x,y,z))
# The front horizontal wing is separate but joins the side inside the physical cast profile.
# Previous side plan includes z=-.077 (behind facade): add outward cast front from z=-.077 to .022, touching at z=-.077.
K.extrude(trim,'Front cast crown lip',[(.535,-.077),(1.022,-.077),(1.022,.022),(.535,.022)],2.953,3,lambda y,x,z:(x,y,z))
roles['TopTrim']=trim.write()
# Actual brick layout: one REAL rectangular corner brick, alternating long face / short return.
layout=[];beds=[];heads=[];runs=[];rowdata=[]
def split(start,end,shortfirst=False,soldier=False):
 span=end-start
 if soldier:
  n=max(1,round((span+.009)/.074));width=(span-(n-1)*.009)/n
  return [(start+i*(width+.009),start+i*(width+.009)+width) for i in range(n)]
 if span>.285:
  a=.228 if not shortfirst else span-.009-.228
  return [(start,start+a),(start+a+.009,end)]
 return [(start,end)]
def addrow(row,y0,y1,soldier=False):
 q=.032 if soldier else .018; xmax=1+q;zmax=q
 a,b=(.065,.065) if soldier else ((.228,.106) if row%2==0 else (.106,.228))
 xmin=xmax-a;zmin=zmax-b
 layout.append(dict(row=row,name=f'Corner_{row:02}',lo=[xmin,y0,zmin],hi=[xmax,y1,zmax],front=True,side=True,soldier=soldier))
 fs=split(.540,xmin-.009,shortfirst=(row%2==1),soldier=soldier)
 ss=split(-.440,zmin-.009,shortfirst=(row%2==0),soldier=soldier)
 d=.105 if not soldier else .100
 for i,(l,h) in enumerate(fs):
  layout.append(dict(row=row,name=f'Front_{row:02}_{i}',lo=[l,y0,q-d],hi=[h,y1,q],front=True,side=False,soldier=soldier))
  end=fs[i+1][0] if i<len(fs)-1 else xmin
  heads.append(('front',h,end,y0,y1,.018 if soldier else .008,row))
 for i,(l,h) in enumerate(ss):
  layout.append(dict(row=row,name=f'Side_{row:02}_{i}',lo=[xmax-d,y0,l],hi=[xmax,y1,h],front=False,side=True,soldier=soldier))
  end=ss[i+1][0] if i<len(ss)-1 else zmin
  heads.append(('side',h,end,y0,y1,.018 if soldier else .008,row))
 rowdata.append(dict(row=row,y0=y0,y1=y1,front_corner_length_m=a,side_corner_length_m=b,front_segments=fs,side_segments=ss,soldier=soldier,outer_projection_m=q))
for i in range(33):addrow(i,.015+.075*i,.080+.075*i)
addrow(33,2.490,2.718,True)
for i in range(3):addrow(34+i,2.728+.075*i,2.793+.075*i)
last=0
for r in rowdata:
 if r['y0']>last+1e-7:beds.append((last,r['y0'],.012 if r['soldier'] or last==2.718 else .008))
 last=r['y1']
beds.append((last,2.953,.008))
# Closed recessed mortar backing + individual physically charted bed and head joints. Same shared BRICK original PBR maps;
# only actual real neutral source rectangles used for mortar charts.
mortar=K.Mesh('RealMortarJoints')
def box(mes,name,lo,hi,rect):
 x,y,z=lo;X,Y,Z=hi;v=np.array([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)])
 faces=[(0,3,2),(0,2,1),(4,5,6),(4,6,7),(0,4,7),(0,7,3),(1,2,6),(1,6,5),(0,1,5),(0,5,4),(3,7,6),(3,6,2)]
 uv=[]
 for f in faces:
  p=v[list(f)];n=np.cross(p[1]-p[0],p[2]-p[0]);ax=int(np.argmax(abs(n)));ij=[i for i in range(3) if i!=ax];a=(p[:,ij[0]]-lo[ij[0]])/(hi[ij[0]]-lo[ij[0]]);b=(p[:,ij[1]]-lo[ij[1]])/(hi[ij[1]]-lo[ij[1]])
  if ax==0:a,b=1-b,a # side +X uses -Z horizontal, Y vertical
  uv.append(chart(rect,a,b))
 mes.add(v,faces,uv,[0]*len(faces),name)
box(mortar,'Original neutral front mortar backing',[.535,0,-.100],[1.004,2.953,.004],mh)
box(mortar,'Original neutral side mortar backing',[.900,0,-.465],[1.004,2.953,-.100],mh)
for i,(lo,hi,q) in enumerate(beds):
 box(mortar,f'ActualBedFront{i}',[.535,lo,.004],[1+q,hi,q],mh)
 box(mortar,f'ActualBedSide{i}',[1.004,lo,-.465],[1+q,hi,.004],mh)
for i,(axis,l,h,y0,y1,q,row) in enumerate(heads):
 if axis=='front':box(mortar,f'ActualHeadFront{i}',[l,y0,.004],[h,y1,q],mv)
 else:box(mortar,f'ActualHeadSide{i}',[1.004,y0,l],[1+q,y1,h],mv)
# Setback side reveals use actual neutral original mortar crop, not colored core.
for i,side in enumerate(['Front','Side']):
 if i==0:box(mortar,'FrontSetbackShoulder',[.535,0,-.017],[.540,2.953,.004],mv)
 else:box(mortar,'SideSetbackShoulder',[.983,0,-.465],[1.004,2.953,-.440],mv)
roles['Mortar']=mortar.write()
def brickshape(mes,brick,tier,index):
 lo=np.array(brick['lo']);hi=np.array(brick['hi']);dim=hi-lo;isSoldier=brick['soldier'];cF=crop(dim[0],isSoldier,index,0);cS=crop(dim[2],isSoldier,index,1)
 # Radius derived from the measured photographed height standard deviation, not random procedural noise.
 r=float(np.clip(.0016+.008*(cF['height_std']+cS['height_std']),.0017,.00325))
 step=.038 if tier=='Near' else .115
 axes=[]
 for l,h in zip(lo,hi):
  inner=np.linspace(l+r,h-r,max(2,math.ceil((h-l-2*r)/step)+1))
  extra=[l,l+r*.46,h-r*.46,h] if tier=='Near' else [l,h]
  axes.append(np.unique(np.round(np.r_[extra,inner],8)))
 # One real closed rounded cube; shared indexed boundary vertices. Physical front/side scan displacement only inside bevel edge.
 verts=[];raw=[];lookup={};fs=[];uvs=[];smooth=[]
 def frac(pt,axis):
  if axis==2:return (pt[0]-lo[0])/dim[0],(pt[1]-lo[1])/dim[1]
  if axis==0:return (hi[2]-pt[2])/dim[2],(pt[1]-lo[1])/dim[1]
  return (pt[0]-lo[0])/dim[0],(hi[2]-pt[2])/dim[2]
 def get(key):
  if key in lookup:return lookup[key]
  p=np.array([axes[k][key[k]] for k in range(3)]);cl=np.clip(p,lo+r,hi-r);d=p-cl
  v=cl+d*r/np.linalg.norm(d)
  for ax,c,shown in [(2,cF,brick['front']),(0,cS,brick['side'])]:
   if not shown or key[ax]!=len(axes[ax])-1:continue
   others=[k for k in range(3) if k!=ax];edge=min(min(p[k]-lo[k],hi[k]-p[k]) for k in others);fade=np.clip((edge-r)/(.004+r),0,1);fade=fade*fade*(3-2*fade)
   u,w=frac(p,ax);u2=chart(c['rect'],[u],[w],isSoldier);source=K.sample(H,u2)[0]
   v[ax]+=(source-c['height_median'])*.008*fade
  q=len(verts);lookup[key]=q;verts.append(v);raw.append(p);return q
 for ax in range(3):
  a,b=[k for k in range(3) if k!=ax];c=cS if ax==0 else cF
  for high in (False,True):
   z=len(axes[ax])-1 if high else 0
   for i in range(len(axes[a])-1):
    for j in range(len(axes[b])-1):
     def key(x,y):
      k=[0]*3;k[ax]=z;k[a]=x;k[b]=y;return tuple(k)
     ids=[get(key(i,j)),get(key(i+1,j)),get(key(i+1,j+1)),get(key(i,j+1))]
     for f in ([ids[0],ids[1],ids[2]],[ids[0],ids[2],ids[3]]):
      p=np.array([raw[k] for k in f]);n=np.cross(p[1]-p[0],p[2]-p[0])
      if n[ax]*(1 if high else -1)<0:f=[f[0],f[2],f[1]];p=p[[0,2,1]]
      a1,b1=zip(*(frac(q,ax) for q in p));fs.append(f);uvs.append(chart(c['rect'],a1,b1,isSoldier and ax!=1));smooth.append(1 if tier=='Near' else 0)
 mes.add(verts,fs,uvs,smooth,brick['name'])
 return dict(name=brick['name'],source_front_crop=cF['id'],source_side_crop=cS['id'],bevel_radius_m=r,bounds_m=[np.min(verts,axis=0).tolist(),np.max(verts,axis=0).tolist()])
for tier in ['Near','Far']:
 br=K.Mesh('IndividualBrick'+tier);details=[]
 for i,brick in enumerate(layout):details.append(brickshape(br,brick,tier,i))
 roles['Brick'+tier]=br.write();roles['Brick'+tier]['brick_sources']=details
report=dict(asset='A-CORNER-005 Kingswell',nominal_grid_m=[1,3,1],nominal_wall_depth_m=.25,recessed_structural_core_front_z_m=-.10,recessed_structural_core_side_x_m=.90,visible_brick_regular_projection_m=.018,visible_soldier_projection_m=.032,mortar_regular_projection_m=.008,mortar_soldier_projection_m=.018,actual_brick_count=len(layout),soldier_count=sum(x['soldier'] for x in layout),registered_photographic_crops=crops,mortar_crop_horizontal=mh,mortar_crop_vertical=mv,source_brick_photo_sha256='a2b7b831f3e64e2882d315e6ea490027a1bee185aae60536ff59826a3d196836',source_brick_height_sha256='beaa3e41feeaafbf7e0b9fc757a0ad56f0ff550c9beddab3448f5f4ce12779cf',layout=layout,rows=rowdata,bed_joints=beds,head_joints=heads,roles=roles,scope='Real individually modeled bricks with rounded physical edges and registered real source relief, physical alternating corner header/stretcher and upright soldier band. Original brick and plaster shared PBR assets unchanged; no donor duplicates. No map or gameplay changes.')
(O/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print('Kingswell',len(layout),[(k,v['triangles']) for k,v in roles.items()],len(crops['header']),len(crops['stretch']),mh,mv)
