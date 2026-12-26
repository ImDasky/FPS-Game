"""Dovebank: a real set of ceramic units for a 4 m occupied wall. Genuine original scan
voxels drive editable signed Z relief. Photograph phase follows each actual donor tile.
Usage Python3 form_tile_courses.py NEW_NATIVE_DIR EXACT_HEIGHT_PNG receipt.json.
XY construction is in metres, room facing +Z. No runtime geometry generation."""
from pathlib import Path
import math,sys,json,hashlib
import numpy as np
from PIL import Image
from part_io import Mesh
import part_io
X=.05;Y=.05;P=.30;BASE=.237;L=1.25;R=2.75;B=.95;T=1.85
SX=[8,417,826,1239,1648,2056];SY=[5,414,825,1235,1644,2053] # centres of original five scanned layout joints
ST=[0,.004,.012,.08,.215,.35,.50,.65,.79,.925,.988,.996,1.];LO=[0,.012,.988,1.]
def ij(c,r):return (c+2*r+r//2)%5,(r+2*(c//3)+c)%5
def original_uv(c,r,u,v,grout=False):
 k,j=ij(c,r);pad=9.
 if grout:
  # Narrow physical seam sample cut directly along the donor grout, not dark painted lines on tile faces.
  x=(SX[k]+.35+(u-.5)*1.6);y=SY[j]+7.+(1-v)*(SY[j+1]-SY[j]-14.)
 else:x=SX[k]+pad+u*(SX[k+1]-SX[k]-2*pad);y=SY[j]+pad+(1-v)*(SY[j+1]-SY[j]-2*pad)
 return (x/2048.,1-y/2048.)
def H(uv):
 x=(uv[0]*2048.)%2048;y=((1-uv[1])*2048.)%2048;a=int(x);b=int(y);tx=x-a;ty=y-b
 return ((1-tx)*(1-ty)*Z[b,a]+tx*(1-ty)*Z[b,(a+1)%2048]+(1-tx)*ty*Z[(b+1)%2048,a]+tx*ty*Z[(b+1)%2048,(a+1)%2048])/65535.
def xy(x,y,u,v,pad,rad):
 w=P-2*pad;xx=(u-.5)*w;yy=(v-.5)*w;c=w*.5-rad;dx=max(abs(xx)-c,0.);dy=max(abs(yy)-c,0.);length=math.hypot(dx,dy)
 if dx>0 and dy>0 and length>rad:
  xx=math.copysign(c+dx*rad/length,xx);yy=math.copysign(c+dy*rad/length,yy)
 return (x+P/2+xx,y+P/2+yy)
def perimeter(ss):
 return [(q,ss[0]) for q in ss[:-1]]+[(ss[-1],q) for q in ss[:-1]]+[(q,ss[-1]) for q in ss[:0:-1]]+[(ss[0],q) for q in ss[:0:-1]]
def loops(m,a,b,uv=None,grout=False):
 for i in range(len(a)):
  j=(i+1)%len(a)
  m.quad(a[i],a[j],b[j],b[i],1.5 if not grout else .15)
def rectunit(m,c,r,far=False):
 st=LO if far else ST;x,y=X+c*P,Y+r*P;per=perimeter(st)
 # 13x13/7x7 face; deterministic donor-specific slight crown. No synthetic random noise, normals-only displacement or invented cracks.
 # 9mm per normalized source unit is the legacy authored interpretation, not a metrology claim about the real building.
 def top(u,v):return .2500+ .009*(H(original_uv(c,r,u,v))-.6341039)
 def co(u,v,k):
  pads=[.00225,.00205,.00222,.00260,.00325];rr=[.0011,.0017,.0019,.00215,.0026]
  x0,y0=xy(x,y,u,v,pads[k],rr[k]);return (x0,y0, [BASE,.2452,top(u,v)-.00120,top(u,v)-.00050,top(u,v)][k])
 def looppars(ss):return [side+t for side in range(4) for t in ss[:-1]]
 def stitch(a,ta,b,tb):
  ia=ib=0;na,nb=len(a),len(b);tol=1e-8
  while ia<na or ib<nb:
   pa=ta[ia+1] if ia+1<na else (4. if ia<na else 10.);pb=tb[ib+1] if ib+1<nb else (4. if ib<nb else 10.)
   i=ia%na;j=ib%nb
   if abs(pa-pb)<tol:m.quad(a[i],a[(ia+1)%na],b[(ib+1)%nb],b[j],1.5);ia+=1;ib+=1
   elif pa<pb:m.tri(a[i],a[(ia+1)%na],b[j],1.5);ia+=1
   else:m.tri(a[i],b[(ib+1)%nb],b[j],1.5);ib+=1
 coarse=[0,.006,.994,1.] if not far else [0,.012,.988,1.]
 a=[co(u,v,0) for u,v in perimeter(coarse)];told=looppars(coarse);center=(x+P/2,y+P/2,BASE)
 for i in range(len(a)):m.tri(a[(i+1)%len(a)],a[i],center,1.5)
 for k,steps in ([(2,coarse),(4,st)] if far else [(1,coarse),(2,coarse),(3,st),(4,st)]):
  b=[co(u,v,k) for u,v in perimeter(steps)];tn=looppars(steps);stitch(a,told,b,tn);a,told=b,tn
 if far:
  for i,(u,v) in enumerate(per):
   j=(i+1)%len(per);qs=[(u,v),per[j],(.5,.5)];m.tri(*(co(*q,4) for q in qs),1.5,[original_uv(c,r,*q) for q in qs])
  return [top(u,v) for u,v in per+[(.5,.5)]]
 for i in range(len(st)-1):
  for j in range(len(st)-1):
   Q=[(st[i],st[j]),(st[i+1],st[j]),(st[i+1],st[j+1]),(st[i],st[j+1])]
   ijx=((0,1,3),(1,2,3)) if (c+r+i+j)%2 else ((0,1,2),(0,2,3))
   for tri in ijx:m.tri(*(co(*Q[k],4) for k in tri),1.5,[original_uv(c,r,*Q[k]) for k in tri])
 return [top(i,j) for i in st for j in st]
def ring_grout(m,c,r,far=False):
 # Separate closed grout around each actual ceramic. It fills ONLY the physical bed-to-side joint;
 # never displaces a fake grout shape through a solid underlay. All adjoining outer planes are intentional hidden contacts.
 st=[0,.014,.986,1.] if far else [0,.006,.50,.994,1.];per=perimeter(st);x,y=X+c*P,Y+r*P
 def h(q):return .2464+.00075*(H(original_uv(c,r,*q,True))-.45)
 outer0=[(x+u*P,y+v*P,BASE) for u,v in per];outer=[(x+u*P,y+v*P,.24644) for u,v in per]
 inner=[];inner0=[]
 for u,v in per:
  # Deliberately narrow authentic hairline caulk joint at tile side: 0.2-0.4 mm shoulder;
  # tile bottom touches the same structural face, but never interpenetrates actual grout.
  xx,yy=xy(x,y,u,v,.00180,.00055);inner.append((xx,yy,h((u,v))));inner0.append((xx,yy,BASE))
 for i in range(len(per)):
  j=(i+1)%len(per);side=i//(len(st)-1);dc,dr=[(0,-1),(1,0),(0,1),(-1,0)][side]
  if not accepted(c+dc,r+dr):m.quad(outer0[i],outer0[j],outer[j],outer[i],1.5)
  m.quad(inner0[j],inner0[i],inner[i],inner[j],1.5)
  # Genuine UVs on the crown. Use a short cross section of measured dark grout with its real roughness and normals.
  # All prism sides hidden except the 0.2–0.4 mm break at tile edges.
  phase=(c+r)*.116;u0,v0=original_uv(c,r,.0,.0,True);u1,v1=original_uv(c,r,1.,1.,True)
  aa=u0+(i/len(per))*(v1-v0)+phase;bb=u0+((i+1)/len(per))*(v1-v0)+phase
  uvs=[(u0,aa),(u0,bb),(u1,bb),(u1,aa)]
  for tri in ((0,1,2),(0,2,3)):
   pts=[outer[i],outer[j],inner[j],inner[i]];m.tri(*(pts[k] for k in tri),1.5,[uvs[k] for k in tri])
  m.quad(inner0[i],inner0[j],outer0[j],outer0[i],1.5)
def accepted(c,r):return 0<=c<13 and 0<=r<7 and not (4<=c<=8 and 3<=r<=5)
if __name__=='__main__':
 out,donor,log=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True);part_io.OUT=out
 data=donor.read_bytes();assert hashlib.sha256(data).hexdigest()=='a5e49db415d0f9b7ef048e8fed14bf922dc23e8f6054b0f4267ae36d4e2e03c8';Z=np.asarray(Image.open(donor));assert Z.shape==(2048,2048) and Z.dtype==np.uint16
 allr={};outputs=[];cell=[]
 for far in (False,True):
  group=Mesh();values=[]
  for r in range(7):
   m=Mesh();ct=0
   for c in range(13):
    if accepted(c,r):
     ct+=1;values+=rectunit(m,c,r,far);ring_grout(group,c,r,far)
     if not far:cell.append({'column':c,'row':r,'scan_cell':ij(c,r),'pitch_m':P,'opening_is_not_tiled':True})
   outputs.append(m.save('SM_URB_DovebankCourse'+str(r+1)+('_LOD1' if far else '')+'_006.obj'))
  outputs.append(group.save('SM_URB_RecessedCeramicBeds'+('_LOD1' if far else '')+'_006.obj'))
  allr['far' if far else 'near']={'height_samples':len(values),'min_z_mm':min(values)*1000,'max_z_mm':max(values)*1000,'s2_99pct_minus_1pct_mm':float(1000*(np.quantile(values,.99)-np.quantile(values,.01)))}
 z={'asset':'A-INT-006 Dovebank sanitary partition, course component only','units':'metres; incoming diffuse, GL normal, roughness, AO, underlying photographic height are five unchanged 2048 maps pinned separately.','original_baked_top_height_sha256':hashlib.sha256(data).hexdigest(),'donor_uv_phase_pixels_x':SX,'donor_uv_phase_pixels_y':SY,'distinct_source_crop_cells':len(set(tuple(p['scan_cell']) for p in cell)),'number_closed_ceramic_units':len(cell),'regular_empty_mirror_bay_cells':15,'true_geometry':allr,'cells':cell,'mesh_files':outputs}
 log.write_text(json.dumps(z,indent=2)+'\n');print('CERAMIC_COURSES',len(cell),'units /',z['distinct_source_crop_cells'],'original donor crop cells',allr)
