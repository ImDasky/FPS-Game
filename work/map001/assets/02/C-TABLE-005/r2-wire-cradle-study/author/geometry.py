"""Elsen actual editable metric prop geometry. Retain the real through-aperture in both tiers and finishes, independent trestles, four feet, formed edge lipping and underside fittings. Millimetres locally; export actual ordinary native-compatible OBJ in metres Y-up."""
from meshkit import *
H=np.array([345.,-207.])
def guide_angles(cx,cz,hx,hz,r,n,hole,k):
    c=np.array([cx,cz]);h=np.array(hole)
    out=list(np.linspace(0.,math.tau,k,endpoint=False))
    for xy in rr(hx,hz,r,n)+c:
        p=xy-h;out.append(math.atan2(p[1],p[0])%math.tau)
    s=sorted(out);v=[s[0]]
    for z in s[1:]:
        if z-v[-1]>.00070:v.append(z)
    if math.tau-v[-1]+v[0]<.00070:v.pop()
    return v
def rounded_hit(h,c,hx,hz,rad,angle):
    d=np.array([math.cos(angle),math.sin(angle)]);h=np.array(h);c=np.array(c)
    def sdf(t):
        q=abs(h+d*t-c)-[hx-rad,hz-rad]
        return np.linalg.norm(np.maximum(q,0))+min(max(q[0],q[1]),0)-rad
    a=0.;b=2000.
    for _ in range(38):
        d0=(a+b)*.5
        if sdf(d0)>0:b=d0
        else:a=d0
    return h+d*(a+b)/2
def ellipse(h,rx,rz,t):
    d=np.array([math.cos(t),math.sin(t)])
    return np.array(h)+d/(math.hypot(d[0]/rx,d[1]/rz))
def perforated(name,role,c,base,hole,profile,far):
    """Top/bottom rings are part of one closed multiply connected physical solid; no alpha trick."""
    p=Component(name,role)
    hx,hz,rc=base;hanger=name.startswith('Wire_hanger_anchor_')
    if hanger and far:profile=[profile[i] for i in (0,3,4,6)]
    angles=guide_angles(*c,hx,hz,rc,(1 if far else 3) if hanger else (3 if far else 9),hole,(12 if far else 24) if hanger else (32 if far else 80));rows=[]
    for op,v,y in profile:
        if op=='rect':
            xx,zz,rrr=v;xy=[rounded_hit(hole,c,xx,zz,rrr,t)for t in angles]
        elif op=='bore':rx,rz=v;xy=[ellipse(hole,rx,rz,t)for t in angles]
        else:raise ValueError(op)
        rows.append([p.vert((x,y,z))for x,z in xy])
    for i,a in enumerate(rows):p.bridge(a,rows[(i+1)%len(rows)])
    return p
def lipping(far):
    p=Component('Bent_birch_lipping_returns_below_countertop','edge')
    rows=[];n=5 if far else 11
    for hx,hz,rad,y in [(555.4,315.4,15.4,710.),(555.4,315.4,15.4,733.4),(558.9,318.9,18.9,733.4),(559.75,319.75,19.75,733.1),(560,320,20,732.4),(560,320,20,713.2),(559.6,319.6,19.6,712.35),(557.4,317.4,17.4,710.4),(556.5,316.5,16.5,710.)]:
        rows.append([p.vert((x,y,z))for x,z in rr(hx,hz,rad,n)])
    for i,a in enumerate(rows):p.bridge(a,rows[(i+1)%len(rows)])
    return p
def ovalring(name,role,where,prof,radn):
    p=Component(name,role);h=np.array(where);rows=[]
    for rx,rz,y in prof:
        if rx==0:rows.append([p.vert((h[0],y,h[1]))]);continue
        rows.append([p.vert((h[0]+rx*math.cos(j*math.tau/radn),y,h[1]+rz*math.sin(j*math.tau/radn)))for j in range(radn)])
    for i in range(len(rows)-1):p.bridge(rows[i],rows[i+1])
    if len(rows[0])!=1 or len(rows[-1])!=1:p.bridge(rows[-1],rows[0])
    return p
def fastener(name,x,z,far):
    # Recessed six-flat blind cup formed into an independently seated dark zinc head, externally visible from below.
    k=12 if far else 30;p=Component(name,'zinc');rows=[]
    for op,r,y in [('cap',0,715.5),('circle',2.85,715.5),('circle',2.85,703.1),('circle',5.65,702.18),('circle',5.70,701.23),('circle',5.18,700.48),('hex',2.52,700.48),('hex',2.37,702.35),('cap',0,702.35)]:
        if op=='cap':rows.append([p.vert((x,y,z))]);continue
        row=[]
        for j in range(k):
            t=j*math.tau/k
            rr0=r if op=='circle' else r*math.cos(math.pi/6)/math.cos((t+math.pi/6)%(math.pi/3)-math.pi/6)
            row.append(p.vert((x+rr0*math.cos(t),y,z+rr0*math.sin(t))))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):p.bridge(a,b)
    return p
def centre(sg,z,y):
    return np.array([sg*(406.+13.*(1.-(y-7.)/682.)),y,z])
def trestle(sg,far):
    p=Component(('Right'if sg>0 else 'Left')+'_continuous_bent_oval_box_section','paint')
    # Bend from the front leg up through a constant-radius rounded crown and into the rear leg.
    end=(230.,7.);p0=np.array([202.,637.]);p1=np.array([199.,689.]);p2=np.array([151.,689.]);curve=[]
    def bezier(a,b,c,n):
        return [(1-t)**2*a+2*(1-t)*t*b+t*t*c for t in np.linspace(0,1,n)]
    curve=[end]+bezier(p0,p1,p2,5 if far else 11);curve+=[(-z,y)for z,y in reversed(curve)]
    # Horizontal top goes from +151 to -151 without folded-over faces. Actual hollow 1.55mm wall.
    centers=np.array([centre(sg,z,y)for z,y in curve]);basis=[]
    for j,v in enumerate(centers):
        t=centers[min(len(centers)-1,j+1)]-centers[max(0,j-1)];t/=np.linalg.norm(t);a=np.array([1.,0,0]);a-=t*(t@a);a/=np.linalg.norm(a);b=np.cross(t,a);basis.append((a,b))
    def ring(j,A,B,R):
        a,b=basis[j];return [p.vert(centers[j]+u*a+v*b)for u,v in rr(A,B,R,2 if far else 6)]
    rows=[ring(j,17,13,6.4)for j in range(len(centers))]+[ring(j,15.45,11.45,4.85)for j in reversed(range(len(centers)))]
    for j,a in enumerate(rows):p.bridge(a,rows[(j+1)%len(rows)])
    return p
def glide(sg,second,far):
    target=centre(sg,230*second,7.);x,y,z=target;p=Component('Captive_glide_'+str(sg)+'_'+str(second),'polymer');rows=[]
    for xx,zz,rrr,yy in [(15.75,12.35,5.6,0.),(17.05,13.20,6.2,1.0),(17.52,13.50,6.5,3.1),(17.25,13.3,6.4,5.2),(16.8,13.,6.1,6.85),(15.05,11.05,4.55,6.85),(14.9,10.9,4.4,15.)]:
        rows.append([p.vert((x+dx,yy,z+dz-(yy*.022*second if yy>6.9 else 0)))for dx,dz in rr(xx,zz,rrr,2 if far else 6)])
    p.rings(rows);return p
def build(far):
    core=perforated('Through_bored_counter_core','wood',(0,0),(555.4,315.4,15.4),H,[('rect',(555.4,315.4,15.4),710.),('rect',(555.4,315.4,15.4),733.4),('bore',(32.15,19.65),733.4),('bore',(32.15,19.65),711.),('bore',(32.6,20.1),710.)],far)
    top=perforated('Bonded_linoleum_writing_face_with_real_cable_opening','top',(0,0),(559.4,319.4,19.4),H,[('rect',(558.93,318.93,18.93),733.4),('rect',(559.38,319.38,19.38),733.85),('rect',(559.38,319.38,19.38),734.64),('rect',(559.02,319.02,19.02),735.),('bore',(32.4,19.9),735.),('bore',(32.15,19.65),734.6),('bore',(32.15,19.65),733.4)],far)
    lip=ovalring('Pressed_racetrack_cable_bushing_open_on_both_ends','polymer',H,[(30.82,18.36,713.4),(31.75,19.21,714.4),(31.75,19.21,734.98),(37.9,25.1,734.98),(38.2,25.4,735.54),(37.55,24.77,736.43),(35.7,23.05,736.92),(29.56,17.09,736.92),(28.35,15.95,736.44),(27.72,15.45,735.62),(27.6,15.28,734.8),(27.6,15.28,713.4)],32 if far else 88)
    all=[core,top,lipping(far),lip]
    for sg in (-1,1):
        all.append(trestle(sg,far))
        for sz in (-1,1):all.append(glide(sg,sz,far))
        for side in (-1,1):
         for zp in (-107,107):
          x=sg*406+side*25.2
          all.append(perforated(f'Frame_saddle_lug_{sg}_{side}_{zp}','paint',(x,zp),(14.6,20.2,4.8),(x+side*1.75,zp),[('rect',(14.4,20.0,4.6),701.9),('rect',(14.6,20.2,4.8),702.3),('rect',(14.6,20.2,4.8),709.5),('rect',(14.15,19.85,4.4),710),('bore',(3.2,3.2),710.),('bore',(3.2,3.2),702.4),('bore',(3.65,3.65),701.9)],far))
          all.append(fastener(f'Shoulder_fixing_{sg}_{side}_{zp}',x+side*1.75,zp,far))
    from wire_cradle import new_parts
    return all+new_parts(far,perforated,fastener)
if __name__=='__main__':
    (ROOT/'proof').mkdir(exist_ok=True);rec=[dump('Far'if f else 'Near',build(f))for f in (False,True)]
    (ROOT/'proof/source-geometry.json').write_text(json.dumps({'asset':'C-TABLE-005','metric_origin':'original compact office furnishing, metres, Y-up; four physical feet on y=0; viewing/front side +Z','independent_parts':'two continuous hollow trestles and four actual fitted glides; 8 physical mounting lugs and seated recessed fixing heads; separate solid writing face/core/wood band plus an open cable grommet','tiers':rec},indent=2)+'\n')
    print([(q['tier'],q['triangles'],len(q['components']))for q in rec],flush=True)
