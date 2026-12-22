# Root-relative shoots. Midrib, folded blade, seed head and woody parent have independent profiles.
def blade(p,a,l,w,h,bend,m):
 q=polar(a,l,h);v=polar(a+pi/2,w)
 if w>13 and l>48:
  # Tapered folded margins and swept tip. Preserve the seeded placement of the parent shoot.
  verts=[p];faces=[]
  for k,(t,f) in enumerate(((.21,.72),(.47,1),(.76,.62))):
   mid=p+t*q+Z*(bend*4*t*(1-t));b=1+3*k
   verts.extend([mid+v*f,mid+Z*(w*f*.36),mid-v*f*.91-Z*(.13*w)])
   if k:
    for j in [b,b+1]:faces.append((j-3,j,j+1,j-2))
   else:faces.extend([(0,1,2),(0,2,3)])
  verts.append(p+q+v*.19);faces.extend([(7,10,8),(8,10,9)])
  mesh(m,verts,faces)
  if w>16 and l>80 and fam in ('Shrub','Accent'):
   for a,b in [(0,2),(2,5),(5,8),(8,10)]:strip(dryvein,verts[a],verts[b],1.15,.77,3)
  return
 mesh(m,[p,p+.38*q+v+Z*bend,p+.47*q+Z*(bend+w*.43),p+.38*q-v+Z*bend,p+q],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)])
def shoot(p,a,r,h,n,width,frost=False):
 q=polar(a,r,h)
 strip(bark,p,p+q,max(width*.14,4),2,5)
 for j in range(n):
  t=(j+1)/n
  blade(p+q*t,a+(-1)**j*U(.31,1.61),width*U(2.5,4.3),width*U(.59,1.2),width*U(-1,2.4),width*U(.25,1.4),choose(greenleaf))
 if frost:blade(p+Z*21,a,r,width*2,h,19,snow)
def fork(p,dr,r,n):
 q=p+dr
 strip(bark,p,q,r,r*.61)
 if n:
  for j in range(3):
   a=(atan2(dr.y,dr.x)+U(-.5,.5)+2.11*j)
   v=dr*.36+polar(a,dr.length*U(.32,.67),dr.length*U(-.24,.46))
   if i==5:v.x*=.52;v.y*=.52;v.z+=170
   fork(q,v,r*.58,n-1)
 else:
  for k in range(5):shoot(q,k*1.26+U(-1,1),U(120,405),U(-118,292),12,54 if i!=5 else 41)
def crown(p,span,count):
 for k in range(count):
  a=k*2.399;d=U(.57,1.1)*span;v=U(-.66,.76)
  def curve(t):return p+polar(a,d*t,d*(v*t+1.6*t*(1-t)))
  for j in range(12):
   t=j/12;pt=curve(t);to=curve(t+1/12)
   strip(greenleaf[1],pt,to,18-14*t,17-14*t,5)
   for sign_ in [-1,1]:
    for ss in [0,.5]:
     blade(curve(t+ss/12),a+sign_*U(.52,1.24),d*(.09+.21*sin(t*pi)),32+18*sin(t*pi),d*(.05-.28*t),d*.045,choose(greenleaf))
def palm(x,y,h,r):
 prev=V((x,y,-133))
 for k in range(26):
  t=(k+1)/26;p=V((x+444*t*t,y+135*sin(5*t),h*t))
  strip(bark,prev,p,r*(1.43-t*.66),r*(1.25-t*.63),11)
  prev=p
 for j in range(10):blade(p-Z*77,j*2.399,290,76,U(-780,-470),70,bark)
 crown(p,2470,27)
dryvein=foliage(tag+' Midrib',multicolor(leaf,1.63))
treeName=val(['Harbor olive','Snow spruce','Date palm','Alder','Mountain fir','Autumn poplar','River palm','Pioneer birch','Desert yucca','Field oak'])
asset('Tree',treeName)
if i in (2,6):
 palm(0,0,6760 if i==2 else 7910,176)
 if i==6:palm(-467,266,3970,100)
elif i in (1,4):
 height=9270 if i==1 else 7090
 strip(bark,V((0,0,-160)),Z*height,203,22,13)
 for k in range(77):
  t=k/77;z=height*(.12+.88*t);a=2.399*k;sp=U(1320,2120)*(1-t)**.74
  p=Z*z;q=polar(a,sp,-sp*.23)
  strip(bark,p,p+q,29,5)
  for j in range(10):
   t1=j*.1
   for sg in (-1,1):
    shoot(p+q*t1,a+sg*U(.51,1.37),sp*(.34-.19*t1),U(-145,98),7,34,i==1 and R.random()<.55)
elif i==8:
 for k in range(7):
  p=polar(k*2.4,U(172,774),U(2110,4450))
  strip(bark,-Z*120,p,123,67)
  for j in range(128):blade(p,j*2.4,U(169,563),23,U(-400,753),U(21,84),choose(greenleaf))
else:
 for j in range(8):strip(bark,Z*U(435,835),polar(j*.785,U(390,880),-51),151,42)
 h=val([4900,0,0,2430,0,2610,0,2170,0,2840])
 strip(bark,-Z*126,Z*h,282,143,12)
 for j in range(8):
  a=j*2.399
  fork(Z*h*U(.67,1),polar(a,U(723,1570)*(.49 if i==5 else 1),U(850,2110) if i!=5 else U(1950,3680)),104,3)
end()
asset('Shrub',val(['Myrtle','Snow brush','Oasis thicket','Bramble','Heather','Hedge','Understorey','Lime scrub','Chaparral','Blackthorn']))
for j in range(14):
 d=polar(j*2.4,U(127,472),U(183,740))
 strip(bark,-Z*43,d,15,7)
 for k in range(8):shoot(d*(.46+.068*k),k*2.4,U(74,254),U(35,174),10,19 if i!=6 else 41,i==1 and k>5)
end()
dry=foliage(tag+' Straw',(.377,.251,.081) if i!=1 else (.37,.308,.194))
grasscol=[dry,dry,greenleaf[1],greenleaf[3]] if i in (1,2,5,7,8,9) else greenleaf
if i==5:grasscol=[dry,dry,greenleaf[0],foliage('Stubble',(.146,.145,.044))]
if i==6:grasscol=greenleaf[:3]
asset('Groundcover',val(['Marram','Winter sedge','Needlegrass','Ferns','Moor tussock','Track verge','Rushes','Ash weeds','Bunchgrass','Meadow']))
for k in range(15):
 p=polar(k*2.4,U(0,302),-44)
 for j in range(32):
  a=U(0,tau);h=U(101,371)*(1.7 if i==6 else 1)
  blade(p+polar(a,U(0,71)),a,U(31,169),U(3,10),h,U(5,88),choose(grasscol))
end()
asset('Accent',val(['Sea daisies','Rose hips','Agave','Lady fern','Violet spikes','Yarrow','Ginger','Fireweed','Aloe','Poppies']))
bloom=foliage(tag+' Petals',val([(.91,.83,.57),(.69,.05,.021),(.47,.5,.21),(.41,.6,.085),(.57,.13,.48),(.93,.79,.41),(.85,.16,.027),(.65,.071,.18),(.86,.32,.03),(.89,.033,.013)]))
for k in range(19):
 a=k*2.4;p=polar(a,U(64,255),U(176,538))
 if i in (2,8,6):
  for j in range(4):blade(-Z*46,a+j*.28,U(270,579),U(21,62),U(103,578),U(15,96),choose(greenleaf))
 elif i==3:
  last=-Z*42
  for j in range(13):
   f=j/13
   q=polar(a,f*579,1090*f-728*f*f)
   strip(greenleaf[1],last,q,5,3,5);last=q
   for sg in [-1,1]:blade(q,a+sg*.91,153-104*f,22,36,14,choose(greenleaf))
 else:
  strip(greenleaf[0],-Z*43,p,3.3,2,4)
  for j in range(5):blade(p*(.12+j*.135),a+j*2.4,68,16,57,11,choose(greenleaf))
  for j in range(6):blade(p,a+j*1.047,27,17,U(5,27),3,bloom)
  stone(ochre,p.x,p.y,p.z+5,9,9,15,5)
end()
asset('Rock','Fractured '+val(['limestone','granite','sandstone','fieldstone','slate','ballast','river rock','clinker','breccia','flint']))
for j in range(8):
 a=polar(j*2.4,72*j,35)
 stone(rock if j%3==0 else choose(palette),*a,583/(j+1)**.63,460/(j+1)**.69,744/(j+1)**.87)
 if i==1:stone(snow,a.x,a.y,60+257/(j+1)**.87,471/(j+1)**.63,356/(j+1)**.68,300/(j+1)**.87)
end()
