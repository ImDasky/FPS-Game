"""Mere single: original domestic furnishing. Independent designed part shapes, real rounded rails, elastic lip seams and hanging blanket outside the mattress edge, exported as editable real mesh."""
from meshkit import *
def dense(x,z,rad,n,step):
 base=rr(x,z,rad,n);result=[]
 for i,a in enumerate(base):
  b=base[(i+1)%len(base)];count=max(1,math.ceil(np.linalg.norm(b-a)/step))
  result.extend(a+(b-a)*(j/count) for j in range(count))
 return np.array(result)
def stave(nm,x,z,high,head,low):
 c=Component(nm,'wood',1);rings=[];base=rr(1,1,.19,2 if low else 4)
 # Handled through small bottom and upper arrises, not a raw box; front legs taper more strongly.
 defs=[(5.1,15.2,15.2),(5.9,16.1,16.1),(205,22,21),(293,23,22),(high-3.,20.6 if head else 22.5,20.5 if head else 21.7),(high-.7,20.1 if head else 22,19.8 if head else 21.3),(high,18.9 if head else 20.8,18.7 if head else 20.1)]
 for y,w,d in defs:
  taper=(1-min(y/230,1))*.8
  rings.append([c.vert((x+u*w+math.copysign(taper,x),y,z+v*d+math.copysign(taper,z)))for u,v in base])
 c.rings(rings);return c
def pad(i,x,z,low):
 c=Component('replaceable_dark_felt_floor_pad_'+str(i),'felt',1);loops=[];base=rr(1,1,.23,1 if low else 3)
 for w,y in [(13.7,0),(14.6,.65),(15.0,3.9),(14.2,5.1)]:
  loops.append([c.vert((x+u*w+math.copysign(.80,x),y,z+v*w+math.copysign(.80,z)))for u,v in base])
 c.rings(loops);return c
def crest(i,low):
 c=Component('fitted_sprung_ash_crest_'+str(i),'wood',0);xs=np.linspace(-463,463,17 if low else 43);rows=[]
 for x in xs:
  s=(x/465.)**2;top=(671.5-37*s) if i==0 else(807-61*s);height=70 if i==0 else 107;yc=top-height/2
  # Steam-formed board bows back in plan and pitches very slightly above the pillow. At the ends it seats 11 mm into the actual head stiles.
  zc=-981.-20.*(1-s)-(yc-620)*.047;base=rr(9.2,height/2,3.7,2 if low else 4);rows.append([c.vert((x,yc+v,zc+u-(v*.047))) for u,v in base])
 c.rings(rows);return c
def mattress_y(x,z):
 # Actual top skin as a gently crowned rectangular mattress. Six small sewn dimples are intentional tuft stations, not isotropic noise.
 q=max(abs(x)/447.,abs(z)/941.);base=448.0+5.2*max(0.,1-q*q)
 for xx in [-180.,180.]:
  for zz in [-585.,-70.,460.]:
   dx=(x-xx)/74.;dz=(z-zz)/94.;base-=2.5*math.exp(-1.7*dx*dx-1.7*dz*dz)
 return base
def mattress(low):
 c=Component('single_ticking_resilient_mattress_body','ticking');base=dense(447,941,40.,3 if low else 6,155 if low else 76);ring=[]
 ring.append([c.vert((0,mattress_y(0,0),0))])
 for f in ([.25,.49,.565,.63,.69,.75,.847,.93,.978] if low else [.12,.23,.34,.45,.56,.67,.78,.865,.925,.972,.992]):
  ring.append([c.vert((x*f,mattress_y(x*f,z*f),z*f))for x,z in base])
 for a,b,y in [(446.5,940.4,446.8),(447.9,942.0,444.1),(447.4,941.6,440.4),(445.3,939.8,437.1),(446.1,940.4,434.6),(449.0,944.2,419.7),(450.5,945.3,394.2),(450.0,945.,364.6),(448.,943.,317.2),(445.,940.4,289.7),(446.,941.2,285.3),(444.8,940.,279.6),(441.1,936.6,277.)]:
  ring.append([c.vert((x*(a/447.),y,z*(b/941.)))for x,z in base])
 ring.append([c.vert((0,277.,0))])
 for a,b in zip(ring,ring[1:]):c.bridge(a,b)
 return c
def mattress_seam(name,y,slop,low):
 form=dense(446.8 if y>400 else 445.1,941.7 if y>400 else 940.55,40,3 if low else 6,130 if low else 46)
 c=Component(name,'welt')
 return skin_loop(c,[(x,y+slop*math.sin(x*.005)*.55+slop*math.sin(z*.0024),z)for x,z in form],2.05 if y>400 else 1.75,5 if low else 8)
def map_pillow(u,v):
 # Rounded envelope boundary with separate actual top/bottom. Compress where pillow settles; two end tucks pinch its height without making a rigid pill shape.
 x=307*u*(1-.085*abs(v)**6)+4.5*v*np.exp(-((u+.77)/.23)**2);z=-640+185*v*(1-.115*abs(u)**6)+12*u+4.8*u*v
 lift=max(0.,(1-u*u)*(1-v*v))**.63;corner=math.exp(-((abs(u)-.80)/.17)**2-((abs(v)-.77)/.18)**2);lo=mattress_y(x,z)+2.4*max(0.,.67-lift)
 hi=lo+7.7+111*lift-7.4*corner+5.8*lift*(1-u*u)*math.sin(4*v+u)
 # Two local drawn-in envelope creases near the side seams; use the frame centre, not a repeating pattern. A lighter centre indentation leaves an asymmetric real pillow.
 hi-=18.*math.exp(-((u+.16)/.42)**2-((v+.17)/.42)**2)
 hi-=6.5*math.exp(-((u-.77)/.20)**2-((v-.22-.9*(u-.77))/.09)**2)
 hi-=5.6*math.exp(-((u+.82)/.17)**2-((v+.23+.85*(u+.82))/.102)**2)
 # A localized hand-pressed feather crease along the near right edge, away from the geometric seam.
 hi-=5.0*math.exp(-((u-.73)/.20)**2-((v-.17)/.36)**2)
 return x,z,hi,lo
def pillow(low):
 s=np.linspace(-1,1,19 if low else 39);t=np.linspace(-1,1,13 if low else 29);c=mass('linen_pillow_real_soft_envelope','linen',s,t,map_pillow,chart=lambda u,v:(u*307./120.,v*185./120.))
 uv=[(float(u),-1)for u in s[:-1]]+[(1,float(v))for v in t[:-1]]+[(float(u),1)for u in s[:0:-1]]+[(-1,float(v))for v in t[:0:-1]]
 ring=[]
 for u,v in uv:
  x,z,hi,lo=map_pillow(u,v);ring.append((x,(hi+lo)*.50,z))
 return [c,skin_loop(Component('envelope_pillow_side_cord','welt'),ring,1.7,5 if low else 7)]
def blanket_sample(u,v):
 # Signed cloth lengths map continuously over a real rounded mattress corner. A soft turn at positive Z drops over the footboard; the right fall is intentionally deeper than the left.
 xflat=-487+u*1041.+14.*(v-.35)+4.2*math.sin(math.pi*v);leader=178+13.*math.sin(.0005*xflat)+11.*math.sin(xflat*.010+1)+34*math.exp(-((xflat-244)/112)**2)
 zflat=leader+(1041.+14.*math.sin((xflat+260.)/212.)+11.*math.exp(-((xflat+210.)/148.)**2)-leader)*v+5.*math.sin(u*7.5)*v
 def turn(p,limit):
  excess=max(0.,abs(p)-limit);sign=-1 if p<0 else 1;rad=20.;ang=min(math.pi/2,excess/rad);tail=max(0.,excess-rad*math.pi/2);return sign*(min(abs(p),limit)+rad*math.sin(ang)),rad*(1-math.cos(ang))+tail
 xx,dx=turn(xflat,443.5);zz,dz=turn(zflat,938.)
 if dx>0:xx+=math.copysign(3.8*math.sin((zflat-140)*.011+1.1)*min(1,dx/65),xflat)
 if dz>0:zz+=3.1*math.sin(xflat*.016+.6)*min(1,dz/66)
 ybase=mattress_y(max(-440.,min(440.,xx)),max(-936.,min(936.,zz)))
 t=math.sin(min(math.pi/2,(max(0.,min(1,v))+.015)*8))
 # Two authored diagonal shaped fold ridges at foot and one compressed leading edge with no uniform sine ridges.
 k1=math.exp(-((xflat-148.-.39*(zflat-615.))/41.)**2-((zflat-750.)/236.)**2)
 k2=math.exp(-((xflat+150.+.48*(zflat-690.))/55.)**2-((zflat-780.)/230.)**2)
 edge=6.4*math.exp(-((v-.065)/.041)**2)*(0.55+.45*math.exp(-((xflat-42.)/220.)**2));pinch=1.0+2.0*math.exp(-((xflat-94.)/180.)**2)
 thick=2.65+.40*math.exp(-((v-.031)/.025)**2)-.78*math.exp(-((v-.009)/.019)**2)*math.exp(-((xflat-94.)/180.)**2)
 lo=ybase+edge+t*(26.0*k1+15.7*k2)-math.hypot(dx,dz);hi=lo+thick
 # Vertical unwrinkled tails of zero width cannot be represented if (x,z) is fixed. The infinitesimal outwards drape of three percent makes the fold genuinely two-sided out to its exposed edge.
 xx+=math.copysign(dx*.036,xflat);zz+=math.copysign(dz*.032,zflat)
 # A single diagonal gathered fall near the foot-left makes a genuine underfold; faces over the rail remain outward of the upper mattress/outer cord.
 gathering=math.exp(-((xflat+406.)/106.)**2-((zflat-970.)/117.)**2)
 down=min(1.,max(dx/18.,dz/22.));edge_support=gathering*(6.7*(1.-down)-1.75*down)
 xx+=math.copysign(3.6*min(1.,dx/20.)*gathering,xflat);zz+=5.4*min(1.,dz/25.)*gathering;hi+=edge_support;lo+=edge_support
 # A slack tail on one side, not periodic pleats. Its displaced fall begins only on the hanging fabric, not through the upholstered core.
 if xflat<0:
  side_fold=min(1.,dx/20.)*math.exp(-((zflat-738.)/94.)**2);xx-=11.4*side_fold
  hi-=5.2*side_fold;lo-=5.2*side_fold
 foot_fold=min(1.,dz/30.)*(9.*math.exp(-((xflat+228.)/82.)**2)-2.5*math.exp(-((xflat+107.)/72.)**2))
 zz+=foot_fold;hi-=.38*foot_fold;lo-=.38*foot_fold
 return xx,zz,hi,lo
def blanket(low):
 n=29 if low else 71;m=25 if low else 61;us=np.linspace(0,1,n)
 if low:
  # Resolve the true mattress edge turn even in LOD, not large straight chords through the mattress side. Sparse, deliberately flat core retains budget.
  flats=np.r_[[-480.,-470.,-459.,-449.,-439.,-430.,-417.],np.linspace(-400.,402.,20),[417.,430.,439.,449.,459.,470.,485.,511.,544.]]
  us=np.clip((flats+487.)/1041.,0.,1.);us=np.unique(np.r_[0,us,1])
 vs=np.unique(np.concatenate((np.linspace(0,1,m),[.012,.026,.055,.083,.96], [.857,.869,.88,.891,.902,.914] if low else [])))
 def textile_uv(u,v):
  x=-487.+u*1041.+14.*(v-.35)+4.2*math.sin(math.pi*v)
  lead=178+13.*math.sin(.0005*x)+11.*math.sin(x*.010+1)+34*math.exp(-((x-244)/112)**2)
  zz=lead+(1041.+14.*math.sin((x+260.)/212.)+11.*math.exp(-((x+210.)/148.)**2)-lead)*v+5.*math.sin(u*7.5)*v
  return x/180.,zz/180.
 body=mass('halfturned_woven_cover_with_foot_drop','blanket',us,vs,blanket_sample,chart=textile_uv)
 # Folded back edge on the exposed leading seam. The outer stitch lane anchors it; the free inner return lifts locally towards one side but drops back into contact elsewhere. It is a 2-sided ribbon with its own genuine, bias-cut herringbone coordinates.
 def mapped(u,h):
  seamp=.0045+(.038+.011*math.cos(u*math.pi*1.24)+.014*math.exp(-((u-.22)/.18)**2))*h
  x,z,top,btm=blanket_sample(u,seamp);weight=math.exp(-((u-.23)/.19)**2)
  bottom=top-.10+.29*h+2.3*weight*h**2.2;th=1.02+.45*(1-h)**1.8+.19*weight
  return x,z,bottom+th,bottom
 def bias_uv(u,h):
  w=u*1041./180.;v=h*.052*846./180.;t=.52;return math.cos(t)*w-math.sin(t)*v,math.sin(t)*w+math.cos(t)*v
 hem=mass('double_turned_bound_leading_edge','blanket',us,np.linspace(0,1,5 if low else 10),mapped,chart=bias_uv)
 return [body,hem]
def make(low):
 arr=[];k=1 if low else 3
 for i,(x,z) in enumerate([(x,z)for z in [-970.,970.] for x in [-472.,472.]],1):
  arr+=[stave(('head'if z<0 else'foot')+'_stile_'+str(i),x,z,757. if z<0 else 296.,z<0,low),pad(i,x,z,low)]
 for j,x in enumerate([-472.,472.]):arr+=[beam('long_side_rail_'+str(j),(x,237,-956),(x,237,956),32.,111.,3.,k,axis=2),beam('inner_slat_cleat_'+str(j),(math.copysign(447.,x),251.,-945),(math.copysign(447.,x),251.,945),19.,22.,2.,k,axis=2)]
 for j,z in enumerate([-970.,970.]):arr.append(beam('broad_end_rail_'+str(j),(-461,237,z),(461,237,z),31,111,3.,k,axis=0))
 for j,z in enumerate(np.linspace(-891.,891.,13)):arr.append(beam('inset_birch_slat_'+str(j+1),(-452,269.5,z),(452,269.5,z),64,15.,2.4,k,axis=0))
 arr.extend([crest(0,low),crest(1,low),mattress(low),mattress_seam('upper_sewn_mattress_piping',442.,.21,low),mattress_seam('lower_sewn_mattress_piping',284.3,.13,low)]);arr.extend(pillow(low));arr.extend(blanket(low));return arr
if __name__=='__main__':
 (ROOT/'proof').mkdir(exist_ok=True);r=[dump('Near',make(False)),dump('Far',make(True))];(ROOT/'proof/editable-source-geometry.json').write_text(json.dumps({'brief':'C-BED_MATTRESS-001 Mere R1, new original source-first; one slot only','axis':'metres Y-up, head -Z, central grade pivot','tiers':r},indent=2)+'\n');print([(x['tier'],x['triangles'],len(x['components'])) for x in r])
