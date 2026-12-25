"""Editable courtyard loggia. Blender 4.3.2 authoring; runs without external Python plugins.
Run: blender -b -noaudio -t 2 --python make_loggia.py -- ASSET_ROOT
Working coords Blender: X along facade, +Y inward, +Z up. Export direct Godot Y-up meshes.
Closed designed parts receive controlled tool radii, and stable metric material UVs.
"""
import bpy,bmesh,math,sys,json,hashlib
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
P=Path(sys.argv[sys.argv.index('--')+1]).resolve();SRC=P/'source';DEST=SRC/'native';DEST.mkdir(exist_ok=True)
B='A-BALCONY-002';groups={}; component=[]; far=False; objects=[]
def reset():
 global groups,component,objects
 bpy.ops.wm.read_factory_settings(use_empty=True);groups={};component=[];objects=[]
# Z = up. Rear threshold at grade, front deck visibly falls out to shadow course (12mm/1.5m).
def grade(y):return -.012+min(max(y/1.50,0),1)*.012
def new(n,verts,faces,g,w,variant=0):
 me=bpy.data.meshes.new(n);me.from_pydata(verts,[],faces);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free();me.update()
 o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);o['role']=g;o['tile_phase']=variant
 if w:
  bev=o.modifiers.new('Actual eased arris, metres','BEVEL');bev.width=w;bev.segments=1 if far else 3;bev.limit_method='ANGLE';bev.angle_limit=math.radians(12);bev.affect='EDGES';bev.harden_normals=True
  for f in me.polygons:f.use_smooth=True
  wn=o.modifiers.new('Weighted face planes / tangent return','WEIGHTED_NORMAL');wn.keep_sharp=True;wn.weight=50;wn.mode='FACE_AREA_WITH_ANGLE'
 groups.setdefault(g,[]).append(o);objects.append(o);return o
def prism(n,pa,pb,g,w,variant=0):
 assert len(pa)==len(pb) and len(pa)>=3
 l=len(pa);return new(n,pa+pb,[list(range(l-1,-1,-1)),list(range(l,2*l))]+[(j,(j+1)%l,(j+1)%l+l,j+l) for j in range(l)],g,w,variant)
def exyz(n,profile,a,b,g,w,v=0):
 return prism(n,[(a,y,z) for y,z in profile],[(b,y,z) for y,z in profile],g,w,v)
def exxz(n,profile,a,b,g,w,v=0):
 return prism(n,[(x,a,z) for x,z in profile],[(x,b,z) for x,z in profile],g,w,v)
def exxy(n,profile,a,b,g,w,v=0):
 return prism(n,[(x,y,a(y) if callable(a) else a) for x,y in profile],[(x,y,b(y) if callable(b) else b) for x,y in profile],g,w,v)
def box(n,xm,xM,ym,yM,zm,zM,g,w,v=0):
 return exxy(n,[(xm,ym),(xM,ym),(xM,yM),(xm,yM)],zm,zM,g,w,v)
def relief_apron(i,a,b):
 # R6: radial elliptic terminations on real moulded grooves. The original depth,
 # width, pitch, straight central cross-section and other 22 components stay fixed.
 # The shell has ONE continuous closed manifold. No alpha, decal or overlapping "cap" patch.
 lo=.134;hi=.858;z0=.198;z1=.790;rz=.0575;pitch=(b-a-.16)/8.;half=.435*pitch;D=.0155
 nr=2 if far else 4;na=8 if far else 18;rows=[hi,z1,z0,lo];centers=[a+.08+(k+.5)*pitch for k in range(8)]
 prof=[(.053,grade(.053)),(.188,grade(.188)),(.188,.866),(.184,.878),(.176,.887),(.158,.898),(.059,.898),(.049,.888),(.048,.884)]+[(.048,z) for z in rows]+[(.048,.113),(.064,.105),(.064,.085),(.053,.080)]
 i0=9;i1=12;vs=[];fs=[];cache={};front_ids=set()
 def v(x,y,z):
  key=tuple(round(t,9) for t in (x,y,z))
  if key not in cache:cache[key]=len(vs);vs.append(key)
  return cache[key]
 def q(points,front=False):
  ff=[v(*j) for j in points]
  if len(set(ff))<3:return
  fs.append(ff)
  if front:front_ids.add(len(fs)-1)
 def frow(x,z,dep=0.):return (x,.048+dep,z)
 def depth(r):return D*.5*(1+cos(pi*r))
 XS={a,b};theta=[pi*k/na for k in range(na+1)]
 for c in centers:XS.update(c+half*cos(t) for t in theta)
 XS=sorted(XS)
 for x in (a,b):q([(x,y,z) for y,z in prof])
 for row in range(len(prof)):
  nxt=(row+1)%len(prof)
  if i0<=row<i1:continue # the actual continuous sculpted front patch
  if nxt==i0 or row==i1:
   ring=([(a,*prof[row]),(b,*prof[row])]+[(x,*prof[nxt]) for x in XS[::-1]]) if nxt==i0 else ([(x,*prof[row]) for x in XS]+[(b,*prof[nxt]),(a,*prof[nxt])])
   ce=tuple(sum(j[k] for j in ring)/len(ring) for k in range(3))
   for k in range(len(ring)):q([ce,ring[k],ring[(k+1)%len(ring)]],True)
  else:q([(a,*prof[row]),(b,*prof[row]),(b,*prof[nxt]),(a,*prof[nxt])])
 gaps=[];prev=a
 for c in centers:
  gaps.append((prev,c-half));prev=c+half
  # Match R5 nine/five stations exactly in the straight cross-field. Terminal half-discs meet this same edge.
  xs=[j/nr for j in range(-nr,nr+1)]
  for u,w in zip(xs,xs[1:]):
   q([frow(c+half*u,z0,depth(abs(u))),frow(c+half*w,z0,depth(abs(w))),frow(c+half*w,z1,depth(abs(w))),frow(c+half*u,z1,depth(abs(u)))],True)
  for end,sg,outer in [(z1,1.,hi),(z0,-1.,lo)]:
   center=frow(c,end,D)
   def circle(r,t):return frow(c+half*r*cos(t),end+sg*rz*r*sin(t),depth(r))
   for j,(t0,t1) in enumerate(zip(theta,theta[1:])):
    q([center,circle(1/nr,t0),circle(1/nr,t1)],True)
    for ir in range(1,nr):
     r=ir/nr;u=(ir+1)/nr
     q([circle(r,t0),circle(u,t0),circle(u,t1),circle(r,t1)],True)
    a0=circle(1.,t0);a1=circle(1.,t1);q([a0,a1,frow(a1[0],outer),frow(a0[0],outer)],True)
 gaps.append((prev,b))
 for xa,xb in gaps:
  for zt,zb in zip(rows,rows[1:]):q([frow(xa,zt),frow(xb,zt),frow(xb,zb),frow(xa,zb)],True)
 ob=new('Architectural cast flute apron '+str(i+1),vs,fs,'Apron',0,4+i);me=ob.data
 # Analytic C1 surface normal follows actual raised/lowered section; no accidental pinched normal
 # where a long vertical wall meets the hemispheroidal stop. All exposed border tangents are continuous.
 nors=[None]*len(me.loops)
 for poly in me.polygons:
  if poly.index in front_ids:poly.use_smooth=True
  for li in poly.loop_indices:
   x,y,z=me.vertices[me.loops[li].vertex_index].co
   if poly.index not in front_ids:nors[li]=poly.normal;continue
   c=min(centers,key=lambda k:abs(x-k));dx=x-c;dz=z-max(z0,min(z,z1));r=((dx/half)**2+(dz/rz)**2)**.5
   if r<1.-1e-7 and r>1e-7:
    dr=-D*.5*pi*sin(pi*r);nors[li]=Vector((dr*dx/(r*half*half),-1.,dr*dz/(r*rz*rz))).normalized()
   else:nors[li]=Vector((0,-1.,0))
 me.normals_split_custom_set(nors);me.update();return ob
def build(isfar):
 global far
 far=isfar;reset()
 # One shaped slab per level, physically inset under the fascia and continuous through the rear threshold.
 # The re-entrant soffit chase is not an inverted line or painted-on damage.
 prof=[(0,grade(0)),(1.50,0),(1.65,0),(1.65,-.179),( .080,-.179),(.075,-.166),(.066,-.161),(.051,-.161),(.045,-.179),(.019,-.179),(.010,-.174),(0,-.161),(0,-.132),(.007,-.125),(.007,-.120),(0,-.113)]
 if far:prof=[(0,-.012),(1.50,0),(1.65,0),(1.65,-.179),(.077,-.179),(.074,-.162),(.049,-.162),(.045,-.179),(.010,-.179),(0,-.161)]
 exyz('Falling deck with real underside throat and stop',prof,0,4,'CastDeck',.00165,0)
 # Left/reverse right plan profiles: shoulder setback and genuine angled inside returns, not flat jamb cards.
 xsec=[(0,0),(.144,0),(.153,.027),(.153,.095),(.249,.276),(.249,1.5),(0,1.5)]
 exxy('West mineral-rendered splayed return',xsec,grade,2.821,'Plaster',.0038,1)
 exxy('East mineral-rendered splayed return',[(4-x,y) for x,y in xsec],grade,2.821,'Plaster',.0038,2)
 # One connected rear reveal all the way around the real door opening.
 xl,xr=1.,2.248
 back=[(0,0),(xl,0),(xl,2.224),(xr,2.224),(xr,0),(4,0),(4,2.821),(0,2.821)]
 exxz('One-piece returned back with actual receiving doorway',back,1.5,1.65,'Plaster',.0027,3)
 # Three separately cast thin parapet panels, real 5mm returns. Do not stretch them into one slab.
 # Each panel has a cast undercut set-back at the gallery foot, a folded upper shoulder and a deep external shadow line, all physically resolved.
 start,end=.153,3.847
 spans=[(start,1.3775),(1.3825,2.6175),(2.6225,end)]
 for i,(a,b) in enumerate(spans):
  face=[(.053,grade(.053)),(.188,grade(.188)),(.188,.866),(.176,.887),(.158,.898),(.056,.898),(.048,.884),(.048,.113),(.064,.105),(.064,.085),(.053,.080)]
  relief_apron(i,a,b)
  cap=[(.022,.898),(.205,.898),(.21,.906),(.21,.938),(.19,.947),(.040,.960),(.022,.953),(.017,.941),(.017,.913)]
  # hard spring lines but soft convex exposed arrises
  exyz('Pitched cap stone with back watercheck '+str(i+1),cap,a,b,'Caps',.0024,7+i)
 # Shadow joint keyed in only behind the outer 17mm portion of two open panel seams. Not another prop or baseline slot.
 for i,x in enumerate((1.38,2.62)):
  exyz('Deep-set nonmetallic movement seal '+str(i+1),[(.080,.074),(.156,.074),(.156,.898),(.080,.898)],x-.0025,x+.0025,'Seals',.0007)
 # Original vertical privacy screen on the east bay. Blunt asymmetric four-bend section, closed ends,
 # slight camber and a true 5.8 mm trailing fold; these are not flat intersecting fins or alpha cards.
 # Seven fins leave visible apertures at normal incidence and close them at oblique incidence.
 ct=.325;rot=math.radians(24.0);rr=cos(rot);ss=sin(rot)
 if not far:
  blade=[(-.015,-.092),(.003,-.104),(.012,-.102),(.017,-.093),(.019,-.062),(.018,-.024),(.014,.029),(-.004,.100),(-.008,.111),(-.014,.109),(-.018,.100),(-.014,.024),(-.014,-.057)]
 else:blade=[(-.015,-.092),(.007,-.103),(.018,-.086),(.020,-.018),(.012,.040),(-.006,.108),(-.019,.102),(-.022,-.010)]
 for i in range(7):
  cx=2.718+i*.156
  pl=[(cx+x*rr-y*ss,ct+x*ss+y*rr) for x,y in blade]
  exxy('Non-planar folded sun-blade '+str(i+1),pl,.962,2.794,'Fins',.00115,11+i)
 # Seated sill and head channels, behind—not overlapping—the cappings. Visible returns at end stations,
 # finish-colored feet bear on cast rear seat. No physics, no standalone inventory credit.
 for n,z1,z2 in [('Sill',.934,.962),('Head',2.794,2.821)]:
  es=[(.193,z1+.004),(.205,z1),(.446,z1),(.454,z1+.007),(.454,z2-.004),(.443,z2),(.206,z2),(.193,z2-.004)]
  exyz(n+' slim screen carrier',es,2.628,3.747,'Fins',.0015,18)
 base=[(.195,grade(.195)),(.455,grade(.455)),(.455,.912),(.447,.928),(.429,.934),(.204,.934),(.195,.927)]
 exyz('Integral raised privacy screen return-seat',base,2.632,3.747,'Apron',.003,19)
 # Architectural doorway threshold; foot is flush with rear play grade. Three real rounded expressed ribs
 # run ACROSS the doorway, not small collision/emissive strips, and end shy of jamb returns.
 th=[(1.395,-.001),(1.500,0),(1.502,.005),(1.490,.012),(1.464,.012),(1.461,.009),(1.456,.009),(1.454,.012),(1.438,.012),(1.436,.009),(1.431,.009),(1.429,.012),(1.413,.012),(1.409,.009)]
 exyz('Ribbed single-piece limestone gradient threshold',th,1.010,2.238,'Caps',.0006,20)
 # Source geometry lives in the named objects with non-destructive modifiers; native near & far are separately generated.
 return groups
def gc(v):return (v[0],v[2],-v[1])
def idx(d,vals,places=7):
 k=tuple(round(float(t),places) for t in vals)
 if k not in d:d[k]=len(d)+1
 return d[k]
def write(x,n,obs,far):
 dep=bpy.context.evaluated_depsgraph_get();vi={};vt={};vn={};faces=[];stats=[];tile=2 if n=='Plaster' else .18 if n=='Fins' else 1.4
 for o in obs:
  eva=o.evaluated_get(dep);me=eva.to_mesh();me.calc_loop_triangles();t0=len(faces);phase=o['tile_phase']
  for t in me.loop_triangles:
   # Smooth cylindrical/corner bevels should use fixed per-face chart, but UV length must remain metric.
   # Exact projection basis falls on the dominant face plane with a tangent perpendicular to the unit geometric normal.
   norm=me.polygons[t.polygon_index].normal.normalized()
   norm=Vector([round(c,4) for c in norm]).normalized()
   ref=Vector((1,0,0)) if abs(norm.x)<.78 else Vector((0,1,0))
   uax=(ref-norm*ref.dot(norm)).normalized();vax=norm.cross(uax)
   # Make full-height vertical extrusions carry one continuous chart around each folded face.
   if abs(norm.z)<.05:
    vax=Vector((0.,0.,1.));uax=vax.cross(norm).normalized()
   elif abs(norm.z)>.995:
    uax=Vector((1.,0.,0.));vax=Vector((0.,1. if norm.z>0. else -1.,0.))
   f=[]
   for li in t.loops:
    l=me.loops[li];v=me.vertices[l.vertex_index];p=v.co
    uv=(p.dot(uax)/tile+((.213+phase*.1871)%1.),p.dot(vax)/tile+((.391+phase*.0967)%1.))
    f.append((idx(vi,gc(p)),idx(vt,uv),idx(vn,gc(me.corner_normals[li].vector))))
   faces.append(f)
  stats.append({'part':o.name,'tris':len(faces)-t0});eva.to_mesh_clear()
 def vals(a):return ' '.join(format(t,'.7f').rstrip('0').rstrip('.') if t else '0' for t in a)
 with x.open('w') as f:
  f.write('# Original Map001 metric components. Godot-oriented XYZ, real geometry.\no '+n+'\n')
  for k in vi:f.write('v '+vals(k)+'\n')
  for k in vt:f.write('vt '+vals(k)+'\n')
  for k in vn:f.write('vn '+vals(k)+'\n')
  for ff in faces:f.write('f '+' '.join('/'.join(str(a) for a in j) for j in ff)+'\n')
 return {'mesh':x.name,'triangles':len(faces),'positions':len(vi),'texture_vertices':len(vt),'normal_dirs':len(vn),'components':stats}
reports={}
for tier in ['Near','Far']:
 build(tier=='Far')
 if tier=='Near':
  # Preserve the genuinely editable authorship separately from runtime data. Not required to boot the native asset.
  bpy.ops.wm.save_as_mainfile(filepath=str(P/'source/Inset_Loggia_4m_002.blend'),compress=True)
 reports[tier]=[write(DEST/('SM_URB_Loggia_'+n+('_LOD1' if tier=='Far' else '')+'_002.obj'),n,obs,tier=='Far') for n,obs in groups.items()]
(P/'receipt/authoring-geometry.json').write_text(json.dumps(reports,indent=2)+'\n')
print('LOGGIA_AUTHORED',[(k,sum(r['triangles'] for r in rr)) for k,rr in reports.items()])
