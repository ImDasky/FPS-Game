def axial(x,y,z,variant,paint,mark):
 # A 720 mm square removable cassette. The folded collar joins a square deck with a circular throat.
 def r(m,u,v,t,h,d,N=24):rod(m,(x+u,y+v,z+t),(x+u,y+v,z+t+h),d,N)
 def rim(m,a,b,c,d):ring(m,(x,y,z+a),(x,y,z+a+1),b,c,d,80)
 def at(rad,a,h):return (x+rad*cos(a),y+rad*sin(a),z+h)
 N=96;verts=[];faces=[]
 for i in range(N):
  a=tau*i/N;outer=359/max(abs(cos(a)),abs(sin(a)))
  verts.extend([at(d,a,t) for d,t in [(271,0),(outer,0),(outer,-18),(271,-18)]])
  for j in range(4):
   A=i*4;B=(i+1)%N*4
   faces.append((A+j,A+(j+1)%4,B+(j+1)%4,B+j))
 mesh(paint,verts,faces)
 turn(steel,(x,y,z),(x,y,z+1),[(-317,283),(-180,283),(-92,275),(8,275),(24,285),(28,284),(30,275),(13,263),(-112,263),(-190,273),(-317,273)],96)
 rim(ink,0,311,33,4);rim(zinc,4,306,28,6);rim(paint,10,300,19,9)
 rim(nickel,27,284,9,4);rim(rust,-133,267,7,11)
 # Distinct heat exchanger deep beneath the rotor.
 r(iron,0,0,-329,10,297,72)
 for k in range(-17,18):
  u=k*15;v=math.sqrt(271**2-u*u)
  box(zinc if k%5 else steel,x+u,y,z-311,3.5,2*v,19)
 for h in (-161,-72,72,161):
  w=math.sqrt(260**2-h*h);rod(rust,(x-w,y+h,z-296),(x+w,y+h,z-296),8)
 for i in range(4):
  a=tau*i/4+pi/4
  rod(steel,at(49,a,-127),at(274,a,-165),14,8)
  rod(zinc,at(66,a,-116),at(269,a,-154),4)
 line(ink,[at(48,.8,-160),at(142,.9,-175),at(241,.87,-191),at(277,.82,-170)],7)
 r(steel,0,0,-195,121,65,40)
 for k in range(6):rim(zinc,-176+k*13,71,7,4)
 count=[6,8,5,7,9,6,5,8,7,9][variant]
 # Swept blade with a curved chord, pitched leading edge, root taper and actual thickness.
 for k in range(count):
  vs=[];fs=[];a0=k*tau/count+variant*.626
  for j in range(14):
   t=j/13
   for i in range(6):
    u=i/5-.5;rad=56+t*(197-17*(u+.3)**2)
    a=a0+(.23+.06*(variant%3))*t*t+u*tau/count*(.63-.19*t)
    lift=-47+(1-t*.53)*u*57+(1-4*u*u)*9+3*t
    for h in (lift,lift-3.5):vs.append(at(rad,a,h))
  for j in range(13):
   for i in range(5):
    q=12*j+2*i
    fs.extend([(q,q+12,q+14,q+2),(q+1,q+3,q+15,q+13)])
    if i==0:fs.append((q,q+1,q+13,q+12))
    if i==4:fs.append((q+2,q+14,q+15,q+3))
    if j==0:fs.append((q,q+2,q+3,q+1))
    if j==12:fs.append((q+12,q+13,q+15,q+14))
  mesh(nickel if variant%2 else zinc,vs,fs)
 r(steel,0,0,-92,80,69,48);r(paint,0,0,-14,10,64,48);r(zinc,0,0,-5,12,29);r(steel,0,0,6,11,18,6)
 for k in range(6):r(nickel,46*cos(k*tau/6),46*sin(k*tau/6),-4,8,5,6)
 # Finger guard, clips, retaining nuts and corrosion rings.
 spokes=(6,8,12,8,10)[variant%5]
 for i in range(spokes):
  a=i*tau/spokes;u=293*cos(a);v=293*sin(a)
  r(rust,u,v,17,3,13);r(steel,u,v,20,18,9);r(nickel,u,v,38,8,8,6)
  if variant%3!=1:
   line(steel,[at(293,a,31),at(254,a,61),at(55,a,81)],5)
 if variant%3==1:
  for k in range(-8,9):
   u=k*31;h=math.sqrt(278**2-u*u)
   rod(steel,(x+u,y-h,z+43),(x+u,y+h,z+43),4)
   rod(iron,(x-h,y+u,z+49),(x+h,y+u,z+49),3)
  rim(paint,32,292,18,20)
 else:
  for rad in range(53,269,22 if variant%2 else 26):rim(iron if variant%4 else zinc,79-(rad-55)*.10,rad,5,5)
  rim(steel,76,62,8,10);r(paint,0,0,83,6,59,40);r(nickel,0,0,89,4,21,6)
 for a in (-314,314):
  for b in (-317,317):
   r(rust,a,b,0,2,14);r(nickel,a,b,2,3,11);r(steel,a,b,5,9,8,6)
 box(iron,x,y-327,z+1,178,41,3,1)
 for j in range(16):box(bone if j%4 else ochre,x-69+j*8,y-329,z+3,3+((j*variant)%4),21,1)
 for j in (-1,1):r(nickel,j*79,-327,3,2,3,6)
 # Paired lifting ears, corner fixings and radial water traps.
 for sign in (-1,1):
  for side in (-1,1):
   u,v=314*sign,317*side
   box(ink,x+u,y+v,z+14.3,12,2,.8,0,(variant*.7+side*sign))
   for k in range(23):
    a=R.random()*tau;d=R.uniform(12,23)
    r(rust if k%4 else nickel,u+cos(a)*d,v+sin(a)*d,.05,.22,R.uniform(.3,2.1),6)
  box(steel,x+sign*328,y,z+2,38,179,6,2)
  line(nickel,[(x+sign*328,y+u,z+h) for u,h in [(-63,2),(-61,26),(-50,33),(50,33),(61,26),(63,2)]],6)
  for l in (-78,78):r(zinc,sign*328,l,4,6,6,6)
  for v in (-350,350):box(zinc,x+sign*180,y+v,z+1,353,4,3,1)
  for v in (-178,178):
   box(iron,x+sign*350,y+v,z+1,7,337,3,1)
 for i in range(85):
  a=R.uniform(0,tau);dr=R.uniform(-1,6)
  rod(rust if i%4 else nickel,at(311+dr,a,.3),at(311+dr,a+R.uniform(.008,.035),.3),R.uniform(.4,1.5),5)
 for k in range(4):
  for j in range(2):
   a=tau*k/4+pi/4+j*.04
   rod(steel,at(328,a,1),at(370,a+.03,1),1.6,6)
 # Recessed fasteners around the shaft cover.
 for j in range(4):
  a=j*tau/4+.27
  r(iron,41*cos(a),41*sin(a),89 if variant%3!=1 else -4,3,5,8)
