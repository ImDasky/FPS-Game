"""Original Ridgemere 4m residential window family: two separate liner/casing rebates, four independent
overlapping double-hung sash profiles, gasket lips and four genuine finite-thickness glass leaves. Profiles
sweep a rounded rectangle without four intersecting bars. Real front/back offsets at the meeting rails.
No opening/destruction gameplay is implied by a closed static original module."""
from pathlib import Path
import sys,math,json,hashlib
src,out,receipt=map(Path,sys.argv[1:4]);assert hashlib.sha256((src/'part_io.py').read_bytes()).hexdigest()=='2125a0bdd1795a34313462f636f598878891cacaaf44980323ef27a4f3bad240'
sys.path.insert(0,str(src));import part_io as io
io.OUT=out; windows=[(1.02,1.78),(2.13,2.89)]
def tri(m,p,u,h):
 a,b,c=p;d=[b[i]-a[i] for i in range(3)];e=[c[i]-a[i] for i in range(3)];cr=[d[1]*e[2]-d[2]*e[1],d[2]*e[0]-d[0]*e[2],d[0]*e[1]-d[1]*e[0]]
 if sum(s*t for s,t in zip(h,cr))<0:p=[a,c,b];u=[u[0],u[2],u[1]]
 m.tri(*p,uv=u)
def quad(m,p,u,h):tri(m,p[:3],u[:3],h);tri(m,[p[0],p[2],p[3]],[u[0],u[2],u[3]],h)
def contour(b,ins,r,seg):
 a,c,l,t=b;r=max(.001,r-ins*.14)
 return [(x+r*math.cos(ang+math.pi*.5*j/seg),y+r*math.sin(ang+math.pi*.5*j/seg)) for x,y,ang in [(c-ins-r,l+ins+r,-math.pi/2),(c-ins-r,t-ins-r,0),(a+ins+r,t-ins-r,math.pi/2),(a+ins+r,l+ins+r,math.pi)] for j in range(seg+1)]
def ring(m,b,profile,r,seg,tex=.8):
 # Sweep compact manufactured profile on true outside-to-inside plan. All rings share a metric perimeter coordinate.
 signed=sum(a[0]*p[1]-a[1]*p[0] for a,p in zip(profile,profile[1:]+profile[:1]));sg=1 if signed>0 else -1
 loops=[contour(b,s,r,seg) for s,z in profile];U=[0.]
 for a,dd in zip(loops[0],loops[0][1:]+loops[0][:1]):U.append(U[-1]+math.dist(a,dd))
 V=[0.]
 for a,dd in zip(profile,profile[1:]+profile[:1]):V.append(V[-1]+math.dist(a,dd))
 for i,(ds,z) in enumerate(profile):
  it=(i+1)%len(profile);de,zt=profile[it]
  for j,(x,y) in enumerate(loops[i]):
   jt=(j+1)%len(loops[i]);v=loops[i][jt];pts=[(*loops[i][j],z),(*v,z),(*loops[it][jt],zt),(*loops[it][j],zt)]
   dl=math.dist((x,y),v);nx=-(v[1]-y)/dl;ny=(v[0]-x)/dl  # toward aperture
   normal=(sg*(zt-z)*nx,sg*(zt-z)*ny,-sg*(de-ds));uv=[(U[j]/tex,V[i]/tex),(U[j+1]/tex,V[i]/tex),(U[j+1]/tex,V[i+1]/tex),(U[j]/tex,V[i+1]/tex)]
   quad(m,pts,uv,normal)
def pane(m,b,z,far):
 lo,hi=z-.0058,z;outer=contour(b,0,.006,2 if far else 5);c=((b[0]+b[1])/2,(b[2]+b[3])/2)
 for iz,sg in [(lo,-1),(hi,1)]:
  for i,p in enumerate(outer):
   v=outer[(i+1)%len(outer)];pp=[(*c,iz),(*p,iz),(*v,iz)];tri(m,pp,[(a[0],a[1]) for a in pp],(0,0,sg))
 for i,p in enumerate(outer):
  n=outer[(i+1)%len(outer)];dx,dy=n[0]-p[0],n[1]-p[1];pp=[(*p,lo),(*n,lo),(*n,hi),(*p,hi)];d=math.hypot(dx,dy);quad(m,pp,[(0,lo),(d,lo),(d,hi),(0,hi)],(dy,-dx,0))
def emit(far):
 groups={k:io.Mesh() for k in ['TwinRebatedLiners','SetbackSashLeaves','FourRebatedWeathergaskets','FourRealPaneLights']};units=[]
 # Native clear profile in (inside from jamb, Godot +street depth); one return lip, two slide guides and planted outer stop.
 frame=[(0,.102),(.002,.100),(.047,.100),(.047,.108),(.041,.108),(.041,.116),(.047,.116),(.047,.126),(.035,.126),(.035,.143),(.041,.143),(.041,.151),(.038,.155),(.008,.155),(.005,.151),(0,.151)]
 # Every sash has its own open rectangular rebate, not a copied single quad on the wall.
 leaf=[(0,-.022),(.0025,-.026),(.039,-.026),(.042,-.023),(.042,-.017),(.037,-.017),(.037,-.010),(.045,-.010),(.045,-.0045),(.042,-.001),(.018,0),(.013,-.003),(.004,-.003),(.001,-.005),(0,-.007)]
 seal=[(.040,-.0124),(.047,-.0124),(.051,-.009),(.051,-.0062),(.048,-.0062),(.046,-.0082),(.040,-.0082)]
 seg=2 if far else 6
 for i,(a,d) in enumerate(windows):
  bounds=(a+.027,d-.027,.938,2.426);ring(groups['TwinRebatedLiners'],bounds,frame,.012,seg)
  reg=[]
  for tag,bottom,top,z in [('lower',.9725,1.719,.160),('upper',1.683,2.390,.123)]:
   outer=(a+.069,d-.069,bottom,top);pane_bounds=(outer[0]+.0435,outer[1]-.0435,bottom+.0435,top-.0435)
   ring(groups['SetbackSashLeaves'],outer,[(u,z+q) for u,q in leaf],.011,seg);ring(groups['FourRebatedWeathergaskets'],outer,[(u,z+q) for u,q in seal],.011,seg)
   pane(groups['FourRealPaneLights'],pane_bounds,z-.0102,far);reg.append({'leaf':tag,'outer_xy':outer,'glass_xy':pane_bounds,'glass_front_z':z-.0102,'glass_thickness_m':.0058,'sash_front_z':z,'through_seal_clear_xy':[outer[0]+.051,outer[1]-.051,bottom+.051,top-.051]})
  units.append({'street_hole_x':[a,d],'liner_outer_xy':bounds,'sashes':reg,'actual_track_separation_m':.037,'actual_meeting_overlap_m':.036})
 outs={}
 for k,m in groups.items():
  fn='SM_URB_Ridgemere'+k+('_LOD1' if far else '')+'_007.obj';r=m.save(fn);p=out/fn;p.write_text(p.read_text().replace('# Original Map001 sanitary tile and mirror bay construction, genuine metric Godot coordinates','# Original Map001 Ridgemere manufactured sash family; physical metric editable source'))
  outs[k]={**r,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 return {'windows':units,'original_parts':outs}
r={n:emit(f) for n,f in [('Near',False),('Far',True)]};receipt.write_text(json.dumps(r,indent=2)+'\n');print([(k,[(n,a['triangles']) for n,a in d['original_parts'].items()]) for k,d in r.items()])
