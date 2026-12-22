"""Parametric manufacturing list. Lengths in mm. Section coordinates are cross-axis and world depth offset."""
import math
parts=[]
def stock(key,kind,length,pts,rate,bolts=(),wear=1.0):
    d=[0]
    for a,b in zip(pts,pts[1:]+pts[:1]):d.append(d[-1]+math.dist(a,b))
    parts.append(dict(key=key,kind=kind,length=length,profile=pts,dist=d,rate=rate,bolts=bolts,wear=wear))
def rect(w,front,back):return [(-w/2,front),(w/2,front),(w/2,back),(-w/2,back)]
def post(w,front=2):
    # Pressed edge with a narrow raised table, bedding recess, web and a flange behind the glass.
    a=w/2;b=min(12,a)
    return [(-a,front+3),(-a+2,front),(-a+4,front),(-a+5.2,front+1),(a-5.2,front+1),(a-4,front),(a-2,front),(a,front+3),(a,front+6),(4,front+6),(4,46),(b,46),(b,51),(-b,51),(-b,46),(-4,46),(-4,front+6),(-a,front+6)]
def band(w):
    return [(-w/2,-29),(-w/2+3,-32),(-w/2+8,-32),(-w/2+10,-28),(w/2-12,-28),(w/2-10,-33),(w/2-4,-33),(w/2,-29),(w/2,10),(w/2-6,10),(w/2-6,-22),(-w/2+6,-22),(-w/2+6,7),(-w/2,7)]
def width(i):return (30,21,28,21,46,21,28,21,30)[i]
for i in range(2):
    stock('jamb'+str(i),'jamb',1420,band(98),2.5,[(t,49) for t in (109,497,917,1311)],1.17)
stock('head','beam',2390,band(90),1.6,[(t,45) for t in (50,523,1195,1867,2340)],.68)
stock('shoe','beam',2390,[(-21,-53),(-17,-57),(-9,-57),(-7,-53),(7,-53),(9,-56),(16,-56),(21,-48),(21,32),(13,32),(13,-45),(-14,-45),(-14,25),(-21,25)],2,(),1.22)
stock('arch','iron',2702,[(-45,-71),(-42,-74),(-34,-74),(-33,-64),(34,-64),(36,-73),(43,-73),(45,-70),(45,9),(-45,9)],1.45,[(t,46) for t in (62,243,1306,1396,2459,2640)],1.0)
stock('canopy','zinc',2480,[(-16,-99),(-16,-103),(5,-103),(23,6),(19,6),(2,-99)],1.55,(),.83)
stock('sill','stone',2532,[(0,-159),(5,-166),(49,-166),(55,-160),(66,-25),(66,80),(0,80),(0,-125),(5,-128),(6,-135),(0,-138)],1.7)
stock('nameplate','navy',2140,rect(350,-77,-62),1.65,[(t,h) for t in (60,2080) for h in (56,294)],.88)
for i in range(9):
    stock('post'+str(i),'jamb',1400,post(width(i),-12 if i==4 else (-4 if not i%2 else 1)),2,[(t,width(i)/2) for t in [70,419,987,1330]] if i in (0,4,8) else [],1.12)
for i in range(5):
    stock('rail'+str(i),'beam',2220,post(31 if i in [0,2,4] else 23,-6 if i==2 else 0),2,(),[1.52,1.12,1.04,.84,.65][i])
for i in range(4):
    stock('tower'+str(i),'jamb',788,post(32,-5),1.25,[(50,16),(738,16)],1.05)
    stock('high'+str(i),'beam',2570,post(28,-4),1.2,(),.91)
    stock('skirt'+str(i),'beam',2780,band(97),1.08,(),1.1)
    stock('edge'+str(i),'zinc',2980,band(96),1.05,(),.94)
stock('mat','putty',1790,rect(30,0,4),2)
for i in range(6):stock('pane'+str(i),'film',270,rect(350,0,1),1.85)
catalog={d['key']:d for d in parts}
