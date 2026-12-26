"""A-INT-005 4m service partition of the Ashcombe workshop. The wall includes a real blind metal-lined bay
and an original side-hung folded access leaf; decorative game environment only, no wiring or real equipment.
Component 1: metric, continuous return coat on a closed structural service partition. Build in a NEW folder.
"""
from pathlib import Path
from math import sin,cos,pi
import sys,json
from part_io import Mesh,contour
import part_io
L,R=1.23,2.337
B,T=.983,2.388
def rectangle(x0,x1,y0,y1,z,n):
 """Four perfectly square corners with correct node count and unique endpoints."""
 out=[]
 for a,b,c in [((x1-.012,y0),(x1,y0),(x1,y0+.012)),((x1,y1-.012),(x1,y1),(x1-.012,y1)),((x0+.012,y1),(x0,y1),(x0,y1-.012)),((x0,y0+.012),(x0,y0),(x0+.012,y0))]:
  for j in range(n+1):
   q=j/n;p=((a,b,q*2) if q<.5 else (b,c,q*2-1));out.append((p[0][0]+(p[1][0]-p[0][0])*p[2],p[0][1]+(p[1][1]-p[0][1])*p[2],z))
 return out
def shell(far):
 n=2 if far else 8;M=Mesh()
 outer=rectangle(0,4,0,4,.25,n);rear=rectangle(0,4,0,4,0,n)
 # Real thin troweled roll before the physically deep plaster return. The void is shut by a flat rear wall.
 profiles=[(0,.250,.019),(.0022,.2493,.0186),(.0046,.2472,.0179),(.006,.244,.017),(.011,.229,.0145),(.013,.223,.012),(.013,.061,.012),(.014,.055,.010),(.017,.0515,.008),(.021,.050,.006)]
 if far:profiles=[profiles[j] for j in (0,2,3,5,6,8,9)]
 rings=[outer]+[contour(L+d,R-d,B+d,T-d,rad,z,n) for d,z,rad in profiles];N=len(outer)
 def faceuv(p):return (.5*p[0]+.287,.5*p[1]-.173)
 def qpl(a,b,c,d,flat):
  for aa,bb,cc in [(a,b,c),(a,c,d)]:M.tri(aa,bb,cc,2.,[faceuv(i) for i in (aa,bb,cc)] if flat else None)
 for k,(a,b) in enumerate(zip(rings[:-1],rings[1:])):
  for j in range(N):
   h=(j+1)%N;qpl(a[j],a[h],b[h],b[j],k==0)
 q=rings[-1]
 for j in range(N):
  k=(j+1)%N
  M.tri(q[j],q[k],((L+R)/2,(B+T)/2,.05),2.);M.tri(rear[k],rear[j],(2,2,0),2.)
  qpl(outer[j],rear[j],rear[k],outer[k],False)
 return M
def tray(far):
 # Steel-backed inner box. Exposed front lip and physical folded back thickness. It is independently
 # identifiable at all angles when the decorative leaf is opened, but not another unrelated asset.
 n=2 if far else 6;m=Mesh()
 # Eight successive rings define closed rear outside skin, face flange, lip, deep internal corners, bed.
 # Broad flange is 1.9mm forward of plaster. Front 4.4mm framing slot belongs to the door seat.
 # Outer and inner ring profiles model a folded sheet rather than casting the
 # full 190 mm pocket as metal. The rear is 2 mm; only the wrapped front flange
 # rests on the plaster face at z=.250, avoiding hidden liner/wall interpenetration.
 dzr=[(.050,.064,.004),(.039,.066,.006),(.0335,.072,.0075),(.030,.080,.008),(.026,.232,.0095),(.024,.236,.010),(.0175,.242,.0105),(.0112,.249,.011),(.0090,.250,.0115),(-.005,.250,.014),(-.004,.2522,.013),(.0108,.2522,.0115),(.0143,.2507,.0108),(.0190,.244,.0103),(.0257,.237,.010),(.028,.233,.0095),(.032,.0815,.008),(.035,.074,.0075),(.040,.069,.006),(.050,.066,.004)]
 if far:dzr=[dzr[i] for i in (0,2,3,4,6,8,9,10,11,13,15,16,18,19)]
 P=[(L+d,R-d,B+d,T-d,rad,z) for d,z,rad in dzr]
 rs=[contour(*s,n) for s in P];N=len(rs[0])
 # The continuous box is a folded shell. Original back and interior faces are separate and 2 mm apart.
 for k in range(len(rs)-1):
  a,b=rs[k:k+2]
  for j in range(N):
   h=(j+1)%N;m.quad(a[j],a[h],b[h],b[j],.32)
 for j in range(N):
  h=(j+1)%N;m.tri(rs[0][h],rs[0][j],((L+R)/2,(B+T)/2,P[0][-1]),.32);m.tri(rs[-1][j],rs[-1][h],((L+R)/2,(B+T)/2,P[-1][-1]),.32)
 return m
if __name__=='__main__':
 part_io.OUT=Path(sys.argv[1]);part_io.OUT.mkdir(exist_ok=True,parents=True);stats=[]
 for far in (False,True):
  for name,fn in [('BlindServicePartition',shell),('LinedServiceCabinet',tray)]:stats.append(fn(far).save('SM_URB_'+name+('_LOD1' if far else '')+'_005.obj'))
 print(json.dumps(stats,indent=2))
