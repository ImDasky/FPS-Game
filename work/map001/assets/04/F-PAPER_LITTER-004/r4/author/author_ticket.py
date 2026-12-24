"""Original, human-readable master for a discarded fictional public-transit transfer.
Geometry and print artwork are authored from physical quantities here; the OBJ files
are their first/native editable mesh representation, not a conversion or encoded binary.
No field scan, commercial art, real ticket, route code, bar code or credential.
"""
from pathlib import Path
import math, json, hashlib, random, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
P=Path(__file__).resolve().parents[1]; PROD=P/'production'; TEX=PROD/'textures'; MSH=PROD/'meshes'
W,H=77.0,40.0 # material blank (millimetres); y-up world units are metres
def left_end(u,v):
    # Slightly crushed lower-left corner of punched ticket. Long edge die-clipped ahead.
    return (1-u)**8*(.72*math.exp(-((v-.10)/.10)**2)+.34*(1-v))
def tear(v):
    # A repeated perforation *pitch*, not a regular zigzag: little surviving bridges
    # between shallow shorn contacts, one unmistakably missing corner on lower half.
    spans=[(.04,.020,.92),(.17,.031,.43),(.28,.035,1.12),(.43,.017,.35),(.54,.042,.88),(.68,.025,.71),(.81,.034,.96),(.93,.020,.55)]
    return .47+1.4*(1-v)**5+sum(d*math.exp(-((v-c)/w)**2) for c,w,d in spans)+.23*math.sin(8.5*v+.3)
def rest_x(u,v):
    # Subdivision follows the diagonal fold. Mapping the same rest coordinates to UVs
    # keeps the original print ungouged as the fold passes through it.
    q=W*u
    # Do not drag the punched arc's sample positions when lining up the fold.
    w=max(0.,min(1.,(q-21.8)/5.2)); follow=w*w*(3.-2.*w)
    return q + follow*5.2*(v-.5)*math.exp(-((q-27)/9.0)**2)*math.sin(math.pi*u)**.1 if 0<u<1 else q
def field(u,v):
    x=rest_x(u,v)+left_end(u,v)-u**8*tear(v)
    # Half of a circular punched notch opens onto the upper edge.
    q=(x-19.2)/2.6; notch=2.6*math.sqrt(max(0,1-q*q)) if abs(q)<1 else 0.0
    low=max(0,2.0-x)+.22*(1+math.cos(18*u))*math.exp(-((u-.43)/.14)**2)
    upper=H-max(0,2.7-x)-notch-.41*math.exp(-((u-.74)/.027)**2)
    y=low+(upper-low)*v
    # Curved deformation measured along the remaining paper path, not a single bent plane.
    # The detached end lifts much higher at the near/southern corner than the far corner.
    hinge=51.5+10*v+2.0*math.sin(math.pi*v);curv=13.3+10.8*v
    t=max(x-hinge,0); angle=t/curv
    cx=min(hinge,x)+curv*math.sin(angle)
    crown=curv*(1-math.cos(angle))
    # A shallow crosswise wallet pinch that has relaxed onto the ground at both sides.
    dd=(x-(27+5.2*(v-.5)))/10.5;ridge=1.32*(.68+.32*v)*max(0,1-(math.sqrt(dd*dd+.002)-math.sqrt(.002)))**1.7
    corner=.75*max(0,(9-x)/9)**2*v**2
    # A rain-softened lower corner relaxes against the pavement in two gentle
    # cockles. The bending is confined to that corner, not noise over the print.
    wet_corner=math.exp(-((u-.13)/.17)**2-(v/.24)**2)
    cockle=wet_corner*(.74+.65*math.sin(17*u+3.7*v))
    return np.array([cx-W/2, crown+ridge+corner+cockle+.075, H/2-y])/1000
def material_uv(u,v,side):
    u=rest_x(u,v)/W
    if side==0:return (.009+.982*u,.511+.478*v)
    if side==1:return (.991-.982*u,.011+.478*v)
    return (.5,.501)
def samples(lod):
    # .13-.16mm sheet edges and punch remain geometric in both LODs.
    if lod=='Near':
        ux=np.unique(np.r_[np.linspace(0,W,19),[1.1,2.7,16.6,16.85,17.5,18.3,19.2,20.1,21,21.55,21.8,24.4,27,29.6,38,49,54,58,62,66,70,74.4]])
        v=np.unique(np.r_[np.linspace(0,1,8),[.04,.17,.28,.43,.54,.68,.81,.93]])
    else:
        ux=np.unique(np.r_[np.linspace(0,W,10),[2.7,16.6,17.65,19.2,20.8,21.8,25.4,28.7,53.5,61,68.5,73.4]])
        v=np.array([0,.17,.43,.68,.93,1])
    return ux/W,v
def mesh(lod):
    us,vs=samples(lod); nu,nv=len(us),len(vs); m=np.array([[field(u,v) for u in us] for v in vs]);du=np.gradient(m,us,axis=1); dv=np.gradient(m,vs,axis=0);norm=np.cross(du,dv);norm/=np.linalg.norm(norm,axis=2,keepdims=True)
    thick=(.15+.018*np.array([u**8 for u in us])[None,:]*np.abs(np.sin(np.pi*vs[:,None]*5)))/1000
    V=np.vstack(((m+norm*thick[:,:,None]/2).reshape(-1,3),(m-norm*thick[:,:,None]/2).reshape(-1,3)))
    # Exact grounded pivot at lowest sole; do not offset field by a camera-dependent amount.
    V[:,1]-=V[:,1].min()
    off=nv*nu;uv=[material_uv(float(u),float(v),s) for s in (0,1) for v in vs for u in us]+[(.49,.499),(.50,.499),(.50,.501),(.49,.501)]
    tri=[];pos=lambda i,j:j*nu+i
    for j in range(nv-1):
        for i in range(nu-1):
            a,b,c,d=pos(i,j),pos(i+1,j),pos(i+1,j+1),pos(i,j+1)
            for f in [(a,b,c),(a,c,d)] if (i+j)%2==0 else [(a,b,d),(b,c,d)]:
                tri.append((f,f,'front'));g=tuple(t+off for t in f[::-1]);tri.append((g,g,'back'))
    loop=[pos(i,0) for i in range(nu)]+[pos(nu-1,j) for j in range(1,nv)]+[pos(i,nv-1) for i in range(nu-2,-1,-1)]+[pos(0,j) for j in range(nv-2,0,-1)]
    for jj,a in enumerate(loop):
        b=loop[(jj+1)%len(loop)];uv0=off*2
        tri.extend([((a,a+off,b+off),(uv0,uv0+1,uv0+2),'edge'),((a,b+off,b),(uv0,uv0+2,uv0+3),'edge')])
    edge=collections.Counter(tuple(sorted((f[k],f[(k+1)%3]))) for f,_,_ in tri for k in range(3));assert all(v==2 for v in edge.values())
    cross=np.array([np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]) for f,_,_ in tri]);area=np.linalg.norm(cross,axis=1);assert min(area)>1e-13
    vol=sum(np.dot(V[f[0]],c)/6 for (f,_,_),c in zip(tri,cross));assert vol>0
    # Boundary side normals intentionally split from face; face smooth via authored vertex normals.
    normals=[*norm.reshape(-1,3),*(-norm.reshape(-1,3))]
    out=['# Urban Conflict 001 / transfer stub 004. ORIGINAL editable Wavefront geometry. Units metres; +Y up, -Z forward.','o TransferStub_'+lod]+['v %.8f %.8f %.8f'%tuple(v) for v in V]+['vt %.7f %.7f'%t for t in uv]
    frows=[]
    for (f,v,part),c,a in zip(tri,cross,area):
        if part=='edge': ni=[len(normals)]*3;normals.append(c/a)
        else:ni=f
        frows.append('f '+' '.join('%d/%d/%d'%(iv+1,iu+1,inn+1) for iv,iu,inn in zip(f,v,ni)))
    out+=['vn %.7f %.7f %.7f'%tuple(v) for v in normals]+['s 1']+frows
    fn=MSH/('SM_URB_TransferStub_004_'+lod+'.obj');fn.write_text('\n'.join(out)+'\n')
    return {'tier':lod,'obj':fn.name,'sha256':hashlib.sha256(fn.read_bytes()).hexdigest(),'bytes':fn.stat().st_size,'triangles':len(tri),'vertices':len(V),'bbox_mm':((V.max(0)-V.min(0))*1000).tolist(),'closure_min_edge_incidence':min(edge.values()),'closure_max_edge_incidence':max(edge.values()),'min_solid_volume_mm3':vol*1e9,'minimum_double_area_mm2':float(min(area)*1e6),'thickness_mm':[(thick*1000).min(),(thick*1000).max()],'grounded_vertices_0p15mm':int(np.sum(V[:,1]<.00015)),'raised_over_2mm_vertices':int(np.sum(V[:,1]>.002)),'punch_radius_mm':2.6,'source_halfroll':True}
def textures():
    S=1024;SH=500; rng=random.Random(61404)
    # Grain is made from sparse individually laid long/short cellulose fibrils, biased
    # along the machine direction and varying sizing. No photograph or source-game bitmap.
    fibers=Image.new('L',(S,SH),128);fd=ImageDraw.Draw(fibers)
    for k in range(9200):
        x,y=rng.uniform(-9,S+2),rng.uniform(0,SH);ln=rng.triangular(1.1,16,3.8);ang=rng.gauss(0,.51) if k%4 else rng.uniform(-2,2)
        dx,dy=ln*math.cos(ang),ln*math.sin(ang);g=rng.choice((116,121,124,131,134,139,143))
        fd.line([(x,y),(x+dx*.45,y+dy*.45+rng.uniform(-.85,.85)),(x+dx,y+dy)],fill=g,width=1)
    yy,xx=np.mgrid[:SH,:S];u=xx/(S-1);v=1-yy/(SH-1);F=(np.asarray(fibers).astype(float)-128)
    formation=.8*np.sin(5.9*u+1.9*v)+.55*np.sin(6*v+.4*u)+.6*np.cos(9.3*u-3.6*v)
    # Localized waterline / thumb transfer by the short rubbed tear; no ubiquitous grit layer.
    radius=np.sqrt(((u-.986)/.137)**2+((v-.38)/.53)**2);damp=4.1*np.clip(1-radius,0,1)+2.8*np.exp(-((radius-.88)/.08)**2)*np.clip((u-.84)*9,0,1)
    crease=np.exp(-((77*u-27-5.2*(v-.5))/.47)**2)
    edge=np.minimum.reduce([u*77,(1-u)*77,v*40,(1-v)*40]); handling=.7*np.exp(-edge/.83)*(1+.8*np.sin(v*10+u*6))
    # Capillary stain from a single pavement-wet corner; it cannot appear on the
    # rest of the sheet. A soft tide follows the natural edge and exposed fibres,
    # with a separate narrow ring of transported dirt as it dried.
    outline=.273-.50*u+.018*np.sin(25*u+.5)+.006*np.sin(69*u)+F*.00085
    wet=np.clip((outline-v)/.075+.45,0,1)*np.clip((.54-u)*9,0,1)
    tide=np.exp(-((v-outline)/.013)**2)*np.clip((.49-u)*8,0,1)
    dampgrain=wet*np.clip((-F+2)/12,0,1)
    soiling=10.5*wet+9.5*tide+3.8*dampgrain
    trunc=np.clip((u-.83)*9,0,1)*np.clip((.5-v)*2.8,0,1)
    worn=2.8*np.exp(-edge/.48)*(1+.7*np.sin(15*u-9*v))*trunc
    base=np.stack([219+formation+.53*F-damp-handling-.78*soiling-worn,210+formation+.56*F-1.12*damp-handling-1.14*soiling-worn,183+formation+.63*F-1.38*damp-handling-1.65*soiling-worn],axis=2)
    printmask=Image.new('L',(S,SH),0); teal=Image.new('L',(S,SH),0);red=Image.new('L',(S,SH),0);d=ImageDraw.Draw(printmask);t=ImageDraw.Draw(teal);r=ImageDraw.Draw(red)
    def font(n,f='DejaVuSansCondensed-Bold'):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/'+f+'.ttf',n)
    def word(draw,pos,msg,n,f='DejaVuSansCondensed-Bold',fill=248):draw.text(pos,msg,font=font(n,f),fill=fill,stroke_width=0)
    # Original fictional identity; a visually distinctive two-ink transit coupon.
    t.rounded_rectangle((29,32,105,99),radius=13,outline=237,width=6);t.line((46,83,61,46,77,82,92,46),fill=242,width=7)
    word(t,(123,26),'MERE DISTRICT',36);word(d,(125,72),'TRANSIT SERVICES',15,'DejaVuSansMono')
    word(r,(744,39),'SINGLE CHANGE',23,'DejaVuSansCondensed-Bold');word(d,(751,70),'OUTWARD / SERIES 31',14,'DejaVuSansMono')
    d.line((29,111,988,111),fill=208,width=3)
    word(t,(22,109),'TRANSFER',129);word(t,(738,131),'04',106)
    d.line((705,130,705,250),fill=172,width=2)
    t.rectangle((29,267,990,271),fill=225)
    word(d,(31,285),'ORIGIN',16,'DejaVuSansMono');word(d,(31,306),'DOCK MARKET',37)
    word(d,(402,285),'ISSUED',16,'DejaVuSansMono');word(d,(399,306),'07:46',43,'DejaVuSansMono-Bold')
    word(d,(697,285),'TRIP',16,'DejaVuSansMono');word(d,(694,306),'A  017',42,'DejaVuSansMono-Bold')
    word(t,(30,395),'KEEP FOR INSPECTION',20,'DejaVuSansCondensed-Bold');word(d,(31,430),'LOCAL SERVICE  /  VALID FOR ONE BOARDING',14,'DejaVuSansMono')
    # Printer registration ticks, decorative not a code.
    for k in range(9):t.rectangle((638+k*37,401,653+k*37,405+(k%3)*4),fill=190)
    word(d,(655,428),'31  /  002418',23,'DejaVuSansMono')
    # Real ink contact and wear concentrated on rub-side edge/crease; thin gaps follow pulp.
    masks=[np.asarray(m).astype(float)/255 for m in (printmask,teal,red)]
    inkcover=np.maximum.reduce(masks);rub=(.026+(.20+.24*np.clip(.7+np.sin(16*v-1.1)*.52,0,1))*crease+.11*np.clip((u-.88)*10,0,1)*np.clip((.67-v),0,1)+.23*wet*np.clip((-F+4)/14,0,1)+np.clip(-F*.012,0,.22))
    final=base.copy()
    for m,col in zip(masks,[(62,60,52),(44,78,76),(147,74,54)]):
        alpha=(m*(1-rub))[:,:,None];final=final*(1-alpha)+np.array(col)[None,None,:]*alpha
    back=base-np.array([2,2,1])[None,None,:];ghost=np.fliplr(inkcover)*.025;back=back*(1-ghost[:,:,None])+np.array([66,74,63])*ghost[:,:,None]
    rough=np.uint8(np.clip(208+.41*F-22*inkcover-3*damp+6*crease-8*wet+3*tide,0,255));roughback=np.uint8(np.clip(211+.5*F-2*damp-9*wet+4*tide,0,255))
    # H in micrometres, normal slopes computed against the face's physical metric pitch.
    h=F*(.40+.22*wet)+formation*1.8+np.clip(F-6,0,9)*(.22+.25*wet) # subtle paper fibre micro-height, not macro curl
    hy,hx=np.gradient(h); a=-hx/(77/(S-1)*1000);b=hy/(40/(SH-1)*1000);normal=np.stack((a,b,np.ones_like(a)),axis=2);normal/=np.linalg.norm(normal,axis=2)[:,:,None]
    nimg=Image.fromarray(np.uint8(np.clip((normal*.5+.5)*255,0,255)))
    def im(x):return Image.fromarray(np.uint8(np.clip(x,0,255)))
    def atlas(top,bot,channel,color):
        allim=Image.new(channel,(1024,1024),color)
        # Native UV zones are explicitly padded; color extension prevents edge seams.
        top=top.resize((1006,490),Image.Resampling.LANCZOS);bot=bot.resize((1006,490),Image.Resampling.LANCZOS)
        for part,y in ((top,11),(bot,523)):
            allim.paste(part,(9,y));allim.paste(part.crop((0,0,1,490)).resize((9,490)),(0,y));allim.paste(part.crop((1005,0,1006,490)).resize((9,490)),(1015,y));allim.paste(part.crop((0,0,1006,1)).resize((1006,5)),(9,y-5));allim.paste(part.crop((0,489,1006,490)).resize((1006,5)),(9,y+490))
        return allim
    al=atlas(im(final),im(back),'RGB',(192,177,143));al.quantize(colors=192,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(TEX/'TEX_URB_TransferStub_004_BaseColor.png',optimize=True)
    atlas(Image.fromarray(rough),Image.fromarray(roughback),'L',222).save(TEX/'TEX_URB_TransferStub_004_Roughness.png',optimize=True)
    atlas(nimg,nimg,'RGB',(128,128,255)).save(TEX/'TEX_URB_TransferStub_004_NormalGL.png',optimize=True)
if __name__=='__main__':
    rows=[mesh(k) for k in ['Near','Far']];textures();(P/'proof/source-build.json').write_text(json.dumps({'asset':'F-PAPER_LITTER-004','origin':'original fictional printed art and source-native OBJ in SI units','tiers':rows},indent=2)+'\n');print(rows)
