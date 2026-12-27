"""Restrained, original open underslung wire cable cradle. Lives in one existing Elsen desk ID; changes only paint and zinc meshes; the actual top bore stays clear. Not an electrical device or functional engineering spec."""
from meshkit import *
def wire(name,pts,r,far):
    p=Component(name,'paint');pts=np.array(pts,float);rings=[];k=8 if far else 14;axis=np.array([1.,0.,0.]) if abs(pts[-1,0]-pts[0,0])<1 else np.array([0.,1.,0.])
    for j,c in enumerate(pts):
        t=pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)];t/=np.linalg.norm(t);a=axis-t*(axis@t);a/=np.linalg.norm(a);b=np.cross(t,a)
        rings.append([p.vert(c+r*(a*math.cos(i*math.tau/k)+b*math.sin(i*math.tau/k)))for i in range(k)])
    p.rings(rings);return p
def tube_section(x,far):
    # Y/Z path for the transverse U. Rounded corners, two end wires just under/in contact with the side carrier rods.
    R=7.2;z0=-240.4;z1=-178.8;y0=652.58;yc=y0+R;k=3 if far else 7
    pts=[(x,678.52,z0),(x,yc,z0)]
    for a in np.linspace(0,math.pi/2,k+1)[1:]:pts.append((x,yc-R*math.sin(a),z0+R*(1-math.cos(a))))
    pts.append((x,y0,z1-R))
    for a in np.linspace(0,math.pi/2,k+1)[1:]:pts.append((x,y0+R*(1-math.cos(a)),z1-R+R*math.sin(a)))
    pts.append((x,678.52,z1));return pts
def strap(name,x,zrail,inward,far):
    # Geometrically thick bent strip, smoothly wrapped below the carrying rail and capped by thickness bridges at the open ends.
    p=Component(name,'paint');rr=2.95
    # side view local q, y; q points inwards from outside bracket through rail centre.
    path=[(-3.0,708.7),(-3.0,684.0),(-rr,680.2)]
    for t in np.linspace(0,math.pi,5 if far else 11)[1:]:path.append((-rr*math.cos(t),680.2-rr*math.sin(t)))
    path+=[(rr,681.35)]
    P=np.array([[y,zrail+q*inward]for q,y in path]);rows=[];th=.64;half_x=5.8
    for j,yz in enumerate(P):
        tan=P[min(j+1,len(P)-1)]-P[max(j-1,0)];tan/=np.linalg.norm(tan);n=np.array([-tan[1],tan[0]])
        ring=[]
        for xx,t in [(-half_x,-th),(half_x,-th),(half_x,th),(-half_x,th)]:
            yy,zz=yz+n*t;ring.append(p.vert((x+xx,yy,zz)))
        rows.append(ring)
    p.rings(rows);return p
def new_parts(far,perforated,fastener):
    c=[]
    for z in [-233.6,-221.6,-209.6,-197.6,-185.6]:
        c.append(wire(f'Cable_basket_floor_stringer_{z}',[(-284.5,655.58,z),(303.,655.58,z)],1.55,far))
    for z in [-240.4,-178.8]:
        c.append(wire(f'Cable_basket_upper_carrier_{z}',[(-285.0,680.2,z),(303.5,680.2,z)],2.20,far))
    for i,x in enumerate([-280.8,-140.0,0.,142.5,298.6]):c.append(wire('Transverse_formed_cradle_wire_'+str(i+1),tube_section(x,far),1.50,far))
    for ix,x in enumerate([-164.,163.]):
      for iz,(z,d) in enumerate([(-240.4,1.),(-178.8,-1.)]):
        c.append(strap(f'Captured_J_sheet_strap_{ix}_{iz}',x,z,d,far))
        # A real thin through-bored mounting tongue contacts the original desktop underside.
        cz=z+2.5*d;czhole=z+6.9*d;prof=[('rect',(7.3,8.4,3.2),707.55),('rect',(7.8,8.8,3.6),707.95),('rect',(7.8,8.8,3.6),709.64),('rect',(7.40,8.43,3.23),710.),('bore',(3.18,3.18),710.),('bore',(3.18,3.18),707.9),('bore',(3.5,3.5),707.55)]
        # The saddle fastener profile is reused as original hardware but this local head sits on the actual higher tongue.
        c.append(perforated(f'Wire_hanger_anchor_tongue_{ix}_{iz}','paint',(x,cz),(7.8,8.8,3.6),(x,czhole),prof,far))
        fx=fastener(f'Wire_hanger_screwed_clamp_{ix}_{iz}',x,czhole,far);fx.v=[(v[0],v[1]+5.65,v[2])for v in fx.v];c.append(fx)
    return c
