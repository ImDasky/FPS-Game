# Individual chipped masonry faces. Rear bed, return, arris, chamfer and worn front have different profiles.
def block(x,y,z,w,d,h,m):
 v=[];f=[];c=min(w,h)*U(.023,.119);chip=R.random()<.13
 border=[(-.5*w+c,-.5*h),(.5*w-c,-.5*h),(.5*w,-.5*h+c),(.5*w,.5*h-c),(.5*w-c,.5*h),(-.5*w+c,.5*h),(-.5*w,.5*h-c),(-.5*w,-.5*h+c)]
 for row in range(3):
  for j,(u,t) in enumerate(border):
   e=(U(2,8) if row==2 else 0)+(U(9,28) if row and j==3 and chip else 0)
   v.append((x+u-math.copysign(e,u),y+[d,U(3,12),U(-5,3)][row],z+t-math.copysign(e,t)))
   if row:
    a=(row-1)*8+j;b0=(row-1)*8+(j+1)%8
    f.extend([(a,b0,b0+8),(a,b0+8,a+8)])
 v.append((x,y-U(1,7),z))
 for j in range(8):f.append((16+j,16+(j+1)%8,24))
 mesh(m,v,f+[tuple(reversed(range(8)))])
def course(x0,x1,z0,z1,dest,size):
 if x1-x0<55 or z1-z0<58:return
 width,height=size
 rows=max(1,round((z1-z0)/height));ht=(z1-z0)/rows
 for j in range(rows):
  xx=x0
  while x1-xx>41:
   w=min(width*(.5 if j%2 and xx==x0 else U(.84,1.16)),x1-xx)
   if x1-xx-w<width*.39:w=x1-xx
   block(xx+w/2,dest+U(-8,6),z0+ht*(j+.5),w-9,104,ht-10,choose(palette))
   xx+=w
def facade(x0,x1,z0,z1):
 if x1<=x0 or z1<=z0:return
 x=(x0+x1)/2;w=x1-x0;z=(z1+z0)/2;h=z1-z0
 if i in (0,2,3,5,7):course(x0,x1,z0,z1,-107,(val([562,0,741,287,0,246,0,344,0,0]),val([257,0,375,122,0,101,0,149,0,0])))
 elif i in (1,6):
  for k in range(max(1,round(h/193))):
   v=h/max(1,round(h/193))
   box(wood if k%3 or i==1 else post,x,-64,z0+(k+.5)*v,w,121,v-5,8)
   for a in (-1,1):fasten(x+a*(w/2-83),-126,z0+(k+.5)*v,6)
 elif i==4:
  nx=max(1,round(w/1200));ny=max(1,round(h/820))
  for k in range(nx):
   for j in range(ny):
    u=x0+(k+.5)*w/nx;v=z0+(j+.5)*h/ny
    box(choose([cement,cement,palette[2]]),u,-46,v,w/nx-6,131,h/ny-7,5)
    for t in (-1,1):rod(iron,(u+t*.351*w/nx,-107,v),(u+t*.351*w/nx,-114,v),17)
 else:folded(x,-68,z,w,h,paint if i==9 else tin,max(1,round(w/147)))
def glazing(x,z,w,h,nr,nc):
 for a in (-1,1):
  box(paint,x+a*w/2,-69,z,98,376,h+140,6)
  box(steel,x+a*(w/2-57),-60,z,23,177,h,3)
  box(paint,x,-58,z+a*h/2,w+193,391,109,6)
  box(zinc,x,-274,z+a*h/2,w+210,47,39,3)
  for t in range(4):fasten(x+a*w/2,-257,z-h/2+127+t*(h-254)/3)
 for j in range(nc+1):box(steel,x-w/2+j*w/nc,-51,z,34,124,h,3)
 for k in range(nr+1):box(steel,x,-57,z-h/2+k*h/nr,w,114,41,3)
 for j in range(nc):
  for k in range(nr):
   u=x-w/2+j*w/nc;v=z-h/2+k*h/nr
   mesh(window,[(u,-34,v),(u+w/nc,-34,v),(u+w/nc,-34,v+h/nr),(u,-34,v+h/nr)],[(0,1,2,3)])
 if i in (0,6):
  for a in (-1,1):
   u=x+a*(w/2+293)
   box(paint,u,-180,z,399,95,h+76,4)
   for k in range(round(h/97)):box(teal,u,-219,z-h*.48+96*k,352,69,28,3)
   for t in [-1,1]:box(iron,u,-262,z+t*h*.38,406,28,56,1)
span=val([1820,1850,2010,2460,1590,1780,1910,1810,1690,1510]);cx=(A+B)*.5
sill=val([997,1010,1190,853,1450,969,951,1540,1130,700])
wh=val([1880,1970,1630,3950,896,2310,2180,1700,2390,1540])
arch=i in (0,2,3,5,7)
spring=val([2440,3270,2480,3170,2630,2710,3160,2780,4130,2990])
head=spring+(B if arch else 0)
asset('Facade',val(['Limestone arcade','Lap siding','Sandstone arch','Brick generator hall','Tie-hole concrete','Railway bond','Louvered teak','Clinker arch','Folded sheet','Hangar doors']))
def panel(lo,hi,l,h):
 if hi-lo<10 or h-l<10:return
 box(mortar if i not in (6,1) else timber,(lo+hi)/2,81 if arch else 112,(h+l)/2,hi-lo,344 if arch else 272,h-l,2)
 facade(lo,hi,l,h)
for a in [-1,1]:
 x=a*cx;l=x-span/2;r=x+span/2
 panel(x-(A-B)/2,l,0,H);panel(r,x+(A-B)/2,0,H)
 panel(l,r,0,sill);panel(l,r,sill+wh,H);glazing(x,sill+wh/2,span,wh,round(wh/540),round(span/473))
 for u in [a*(B+104),a*(A-112)]:
  box(post if i in (1,6) else paint if i in (9,8) else palette[1],u,-96,spring/2,224,276,spring,4)
  for t in (175,spring-104):box(steel if not arch else palette[3],u,-103,t,329,373,185,5)
  if not arch:
   for t in range(320,spring-219,451):fasten(u,-234,t,16)
 # Wainscot return, metal sill and protected drip.
 box(rock,a*cx,-131,197,A-B-228,69,393,4)
 box(zinc,a*cx,-178,405,A-B-214,54,34,2)
 if i==1:stone(snow,a*cx,-212,435,990,186,133)
panel(-B,B,head,H)
if arch:
 for j in range(32):
  a=j*pi/32;b0=(j+1)*pi/32
  uv=[(B*cos(a),spring+B*sin(a)),(B*cos(a),head),(B*cos(b0),head),(B*cos(b0),spring+B*sin(b0))]
  mesh(choose(palette[1:4]),[(u,y,z) for y in (-92,252) for u,z in uv],[(0,1,2,3),(7,6,5,4),(0,3,7,4)])
 for j in range(25):
  a=j*pi/25+.002;b0=(j+1)*pi/25-.002
  r=B+(363 if j==12 else 266)
  verts=[(u*cos(t),y,spring+u*sin(t)) for y in (-259-U(1,11),277) for u,t in [(B,a),(r,a),(r,b0),(B,b0)]]
  mesh(choose([palette[2],palette[4],cement] if i!=7 else [palette[1],rust]),verts,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],7)
else:
 box(steel,0,-57,head+66,G+365,424,159,6)
 box(accent,0,-299,head+65,G+388,71,88,3)
 if i in (4,9,8):
  for a in [-1,1]:
   box(iron,a*(B+298),-331,head/2,518,176,head,7)
   for k in range(int(head/160)):box(tin,a*(B+298),-425,90+159*k,469,66,47,5)
# Return rail anchored beside entrance and localized canopy fixtures.
for a in [-1,1]:
 x=a*(B+(995 if i in (4,8) else 395))
 box(iron,x,-193,2030,182,203,560,8)
 box(amber,x,-304,2030,128,71,481,9)
 for v in (-207,0,207):box(steel,x,-344,2030+v,176,36,19,1)
 for u in [-49,49]:rod(iron,(x+u,-355,1790),(x+u,-355,2270),7)
 rod(steel,(x,-179,2279),(x,-179,H-67),18)
 for v in range(2400,H-74,530):box(zinc,x,-162,v,79,86,39,3)
# Local hardware at hand height. Mount to framing or the wall face.
if i in (4,8,9,3,7):
 x=B+(995 if i in (4,8) else 395)
 y=-514 if i==9 else -144
 box(iron,x,y+35,1340,296,142,563,9)
 box(paint,x,y-62,1340,274,109,519,11)
 box(zinc,x,y-129,1340,206,35,416,4)
 for a in [-1,1]:
  for v in (-225,225):fasten(x+110*a,y-117,1340+v,8)
 for j,m in enumerate([teal,red]):
  z=1420-157*j
  rod(ink,(x,y-145,z),(x,y-173,z),64,36)
  rod(m,(x,y-173,z),(x,y-204,z),49,36)
  ring(zinc,(x,y-205,z),(x,y-190,z),51,5,15,32)
 title(iron,x,y-148,1515,'LIFT' if i!=7 else 'DRAFT',47)
 title(iron,x,y-148,1169,'STOP',47)
 for z,v in [(1080,418),(1600,1795)]:
  rod(zinc,(x,y-5,z),(x,y-5,v),24)
  for t in [z,v]:rod(iron,(x,y-5,t-24),(x,y-5,t+24),35,8)
 if i==9:box(iron,x,y+32,1830,190,119,117)
elif i==2:
 for a in (-1,1):
  for j in range(16):
   x=a*(B+246+j*267)
   for k in range(2):
    z=564+132*k
    box(azure,x,-145,z,263,99,127,4)
    for t in (-66,66):
     mesh(cream,[(x+t+u,-196,z+v) for u,v in [(0,-52),(54,0),(0,52),(-54,0)]],[(0,1,2,3)])
else:
 x=B+398
 if i==6:x=B+151
 box(iron,x,-146,1360,210,151,273,5)
 box(steel,x,-224,1360,257,91,346,7)
 box(paint,x,-276,1360,232,21,321,5)
 for a in (-1,1):
  for v in (-137,137):fasten(x+93*a,-288,1360+v,7)
 title(bone,x,-289,1433,['PIER','PASS','','','','BAY','DOCK'][i],61)
 title(bone,x,-290,1318,tag,144)
one('Facade')
asset('Shell',val(['Marseille roof','Snow truss','Parapet','Sawtooth','Bunker slab','Station canopy','Raised roof','Kiln truss','Ore shed','Barrel vault']))
box(rock,0,L/2,-270,Wd,L,516,6)
for a in [-1,1]:
 x=a*A
 box(cement if i!=1 else wood,x,L*.5,649,283,L,1298,5)
 box(palette[2],x,L*.5,H-297,290,L,594,6)
 for j in range(5):
  v=L*(j+.5)/5
  for t in [-1,1]:box(paint,x,v+t*(L/10-133),H*.5,331,278,H,5)
  for t in range(3):box(iron,x,v-L/10+282+t*(L/5-564)/2,H*.5,123,49,H,4)
  for t in range(3):box(steel,x,v,1298+(H-1860)*t/2,148,L/5,50,3)
  mesh(window,[(x,y,z) for y,z in [(v-L/10,1298),(v+L/10,1298),(v+L/10,H-575),(v-L/10,H-575)]],[(0,1,2,3)])
 box(paint,x*.524,L,1800,A*.948,306,3600,4)
 box(palette[1],x/2,L,H/2,A,270,H,3)
 box(iron,x,L*.5,H,341,L+560,207,7)
def profile(x):
 if i==9:return H+rise*sqrt(max(0,1-(x/A)**2))
 return H+rise*(1-abs(x)/A)
if i==3:
 for j in (-1,0,1):
  x=j*Wd/3;half=Wd/6
  beam((x-half,L/2,H),(x+half,L/2,H+rise),159,L+948,steel)
  box(azure,x+half,L/2,H+rise*.5,104,L,rise)
  for v in range(0,L,448):box(highlight,x+half-66,v,H+rise*.54,38,386,rise*.74)
  for y in (-167,L):
   mesh(palette[2],[(x-half,y,H),(x+half,y,H),(x+half,y,H+rise)],[(0,1,2)])
   beam((x-half,y,H),(x+half,y,H+rise),173,249,iron)
elif rise:
 count=36 if i==9 else 2
 for j in range(count):
  x=-A+Wd*j/count;u=-A+Wd*(j+1)/count
  mat=val([tile,steel,tin,steel,steel,tin,teal,rust,tin,zinc])
  beam((x,L/2,profile(x)),(u,L/2,profile(u)),174,L+1270,mat)
  for y in (-49,L):
   if i==9 and profile(x)>H+1700 and profile(u)>H+1700:
    box(steel,(x+u)/2,y,(profile(x)+H)/2,54,150,profile(x)-H,3)
    box(window,(x+u)/2,y,H+704,u-x,39,1408)
    box(navy,(x+u)/2,y,H+1408+(profile(x)-H-1408)/2,u-x,55,profile(x)-H-1408)
   else:mesh(post if i==1 else palette[2],[(x,y,H),(u,y,H),(u,y,profile(u)),(x,y,profile(x))],[(0,1,2,3)])
  for y in range(-590,L+621,311):
   beam((x,y,profile(x)+103),(u,y,profile(u)+103),52,61,mat)
   if i==1:beam((x,y,profile(x)+179),(u,y,profile(u)+179),169,318,snow)
  for t in [-620,L+532]:beam((x,t,profile(x)),(u,t,profile(u)),253,161,paint)
 if i!=9:
  for x in range(-int(A)+95,int(A),192):
   h=profile(x)-H
   box(wood if i in (1,6) else paint,x,-97,H+h*.5,181,105,max(1,h),3)
  if i==1:
   for a in (-1,1):
    for j in range(60):
     x=a*U(3481,A);z=profile(x)
     strip(highlight,V((x,-704,z)),V((x,-704,z-U(66,392))),U(9,26),2)
else:
 box(cement,0,L/2,H,Wd+765,L+1200,339,12)
 for j in range(-6,7):
  box(palette[2],j*Wd/13,-23,H+383,Wd/13-10,504,589 if i==4 or j%2 else 961,6)
  box(rock,j*Wd/13,-56,H+(721 if i==4 or j%2 else 883),Wd/13,575,89,3)
for j in range(5):
 y=394+j*(L-881)/4
 box(post if i==1 else steel,0,y,H-166,Wd,193,211,6)
 for a in [-1,1]:
  x=a*(A-315)
  box(post if i in (1,6) else paint,x,y,H/2,223,236,H,6)
  box(steel,x,y,180,290,292,360,7)
  beam((x,y,H-1190),(x*.68,y,H-166),138,142,steel)
  if rise>120 and i!=3:beam((x,y,H-171),(0,y,H+rise-117),168,179,steel)
# Fascia is mounted clear of the opening.
nameZ=H+425 if i in (1,9,4,0) else H-403
if i==2:nameZ=H+279
width=min(4290,290*len(sign)+698)
box(steel,0,-336,nameZ,width,147,550,8)
box(paint,0,-420,nameZ,width-45,28,498,5)
title(bone,0,-439,nameZ,sign,349,0,.96)
for a in [-1,1]:
 box(zinc,0,-441,nameZ+a*225,width-91,14,15)
 for z in (-170,170):fasten(a*(width*.5-78),-435,nameZ+z)
 box(iron,a*.35*width,-178,nameZ,99,293,210)
if i in (0,5,6):
 for a in (-1,1):
  x=a*(A-331)
  for v in (-2690,-309):
   box(paint,x,v,1580,216,247,3160,5)
   box(steel,x,v,263,277,284,531,7)
   beam((x,v,2290),(x*.79,v,3090),119,117,paint)
 for j in range(25):
  box(tile if i==0 else tin,(j-12)*Wd/25,-1370,3190,Wd/25-7,3440,110,7)
 box(paint,0,-3020,3130,Wd+315,194,199,6)
 if i==5:
  x=-A*.67
  box(iron,x,-3080,2790,73,118,693)
  dial(x,-3111,2281,431,bone)
  rod(iron,(x,-3201,2281),(x+161,-3201,2601),13)
  rod(iron,(x,-3201,2281),(x-245,-3201,2210),18)
  for t in range(12):
   a=t*pi/6;rod(iron,(x+301*cos(a),-3201,2281+301*sin(a)),(x+384*cos(a),-3201,2281+384*sin(a)),12)
one('Shell')
