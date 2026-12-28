"""Halden: a nonfunctional discarded blue enamel sign-letter panel. Original editable sheet-and-hem construction in metres, +Y up. --flat produces only a diagnostic control."""
from pathlib import Path
import json,sys,math,collections,hashlib
import numpy as np
P=Path(__file__).resolve().parents[1];ONLYFLAT='--flat' in sys.argv
T=.00086;R=.00285;W=.112;END=.129;TURNS=np.pi*R;EPS=1e-5
def offset_edges(s):
 left=np.interp(s,[0,.007,.012,.018,.025,.034,.041,.051,.063,.081,.101,.112,.129],[-.142,-.145,-.140,-.145,-.150,-.1515,-.148,-.155,-.156,-.1585,-.159,-.1585,-.158])
 right=np.interp(s,[0,.014,.028,.037,.045,.054,.058,.062,.069,.077,.084,.094,.105,.112,.129],[.149,.151,.149,.147,.139,.142,.134,.140,.143,.135,.134,.127,.129,.117,.112]);return left,right
def station(xx,s):
 l,rt=offset_edges(s);x=xx
 if xx<-.105:x=l+((xx+.160)/.055)*(-.105-l)
 if xx>.076:x=.076+(xx-.076)/(.153-.076)*(rt-.076)
 if -.040<xx<.073:
  k=np.interp(xx,[-.040,-.013,.015,.049,.061,.073],[0,.52,1,1,.43,0]);x+=k*.25*(min(s,.112)-.056)
 return x
def mapshape(x,s,flat=False):
 # Flat negative retains design outline/slot but removes return, twist, and dent.
 if flat:return np.array([x,0,s-.056])
 if s<=W:z=s-.056;h=0.
 elif s<W+TURNS:
  a=(s-W)/R;z=W-.056+R*math.sin(a);h=R*(1-math.cos(a))
 else:z=W-.056-(s-W-TURNS);h=2*R+.055*(s-W-TURNS)
 # Both angular hinges have radiused footprints; no globally undulating sign surface.
 f=lambda q,rr:.5*(q+np.sqrt(q*q+rr*rr))
 axis=.026+.25*z;dx=x-axis;hinge=.345*f(dx,.0028)
 late=f(x-(.095-.13*z),.004);twist=late*(.08+2.15*z)
 dent=-.0035*np.exp(-((x-(.008+.325*z))/.011)**2-((z+.004)/.031)**2)
 deflect=-.017*late/.065*z
 # Real stamped shoulder around the oval former sign attachment, not an overlaid dark spot.
 e=math.sqrt(((x+.085)/.0071)**2+((s-.047)/.0047)**2)
 draw=.00060*np.exp(-((e-1.24)/.32)**2)
 y=h+hinge+twist+dent+draw-.060*f(x-.127,.002)
 return np.array([x-.082*f(dx,.0028),y,z+deflect])
def frm(x,s,flat=False):
 p=mapshape(x,s,flat);ds=(mapshape(x,s+EPS,flat)-mapshape(x,s-EPS,flat))/(2*EPS);dx=(mapshape(x+EPS,s,flat)-mapshape(x-EPS,s,flat))/(2*EPS);normal=np.cross(ds,dx);normal/=np.linalg.norm(normal);return p,normal
def uv(x,s,side):
 # Physical 544x216-pixel photograph spans 332.0 x 131.84 mm; two nonoverlapping registered face stocks.
 u=12+(x+.165)/(2.5/4096);y=8+s/(2.5/4096)+(238 if side else 0);return (u/576,1-y/512)
def data(tier,flat=False):
 near=tier=='Near'
 XX=sorted(set([-.160,-.141,-.120,-.105,-.100,-.0925,-.085,-.0775,-.070,-.052,-.036,-.014,-.003,.006,.014,.019,.022,.0245,.026,.0275,.030,.034,.043,.060,.076,.088,.095,.103,.120,.139,.153]+([-.151,-.13,-.112,-.060,-.043,-.023,-.008,.010,.016,.038,.051,.069,.082,.091,.098,.111,.129,.145] if near else [])))
 SS=sorted(set([0,.012,.025,.032,.0395,.047,.0545,.062,.073,.086,.101,.1095,W]+[W+TURNS*i/(12 if near else 5) for i in range(1,(12 if near else 5)+1)]+[.124,.129]+([.006,.017,.021,.028,.065,.069,.077,.081,.092,.097,.105,.111] if near else [])))
 if not near:
  # Near's available sampling knots, independently retained for the actually damaged cut contours.
  source_x=sorted(set(XX+[-.151,-.13,-.112,-.060,-.043,-.023,-.008,.010,.016,.038,.051,.069,.082,.091,.098,.111,.129,.145]))
  source_s=sorted(set([0,.012,.025,.032,.0395,.047,.0545,.062,.073,.086,.101,.1095,W]+[W+TURNS*i/12 for i in range(1,13)]+[.124,.129]+[.006,.017,.021,.028,.065,.069,.077,.081,.092,.097,.105,.111]))
  XX=[-.160,-.105,-.100,-.0925,-.085,-.0775,-.070,-.036,-.003,.014,.0245,.030,.043,.076,.095,.120,.153]
  SS=sorted([0,.012,.025,.032,.0395,.047,.0545,.062,.077,.094,.105,W,*[W+TURNS*i/4 for i in (1,2,3,4)],END])
 allxy=[];nodes={};faces=[]
 def node(rawx,s):
  key=(round(rawx,9),round(s,9))
  if key not in nodes:nodes[key]=len(allxy);allxy.append((station(rawx,s),s))
  return nodes[key]
 def add(a,b,c):faces.append((a,b,c))
 for i in range(len(XX)-1):
  for j in range(len(SS)-1):
   x,nx=XX[i:i+2];s,ns=SS[j:j+2]
   if -.100-1e-8<x and nx<-.070+1e-8 and .032-1e-8<s and ns<.062+1e-8:continue
   a,b,c,d=[node(t,p) for t,p in ((x,s),(x,ns),(nx,ns),(nx,s))]
   if (i+2*j)%3==0:add(a,b,d);add(b,c,d)
   else:add(a,b,c);add(a,c,d)
 # Rectangular patch with a truly open elliptical pierced center, not an opacity hole.
 sx=[v for v in XX if -.100-1e-8<=v<=-.070+1e-8];sy=[v for v in SS if .032-1e-8<=v<=.062+1e-8]
 ring=[(sx[0],q)for q in sy[:-1]]+[(q,sy[-1])for q in sx[:-1]]+[(sx[-1],q)for q in sy[:0:-1]]+[(q,sy[0])for q in sx[:0:-1]];outer=[node(x,y)for x,y in ring];loops=[outer]
 for rx,ry in [(0.0105,.0083),(.0085,.0061),(.0071,.0047)]:
  loop=[]
  for x,s in ring:
   a=math.atan2((s-.047)/.015,(x+.085)/.015);q=node(-.085+rx*math.cos(a),.047+ry*math.sin(a));loop.append(q)
  loops.append(loop)
 for out,inn in zip(loops,loops[1:]):
  for j in range(len(out)):
   k=(j+1)%len(out);add(out[j],out[k],inn[k]);add(out[j],inn[k],inn[j])
 if not near:
  # Refine only a boundary triangle, not entire transverse rows. Greedily introduce
  # eighteen of the actual original Near outline knots with highest 3-D chord error.
  # In particular, the visible torn side is not replaced by a broad straight edge.
  # Use the same knot selection for flat/actual pairs: the sole difference in the
  # negative control remains the depth, not parameter-space topology.
  groups=[('left',SS[:],source_s),('right',SS[:],source_s),('start',XX[:],source_x),('tip',XX[:],source_x)]
  def pair(edge,t):return ((-.160 if edge=='left'else .153),t) if edge in ('left','right') else (t,(0 if edge=='start'else END))
  def geom(e,t):
   xx,ss=pair(e,t);return mapshape(station(xx,ss),ss,False)
  for step in range(18):
   best=None
   for edge,knots,options in groups:
    for lo,hi in zip(knots[:-1],knots[1:]):
     p0=geom(edge,lo);p1=geom(edge,hi);d=p1-p0
     for t in options:
      if not lo+1e-8<t<hi-1e-8:continue
      p=geom(edge,t);fac=max(0,min(1,float(np.dot(p-p0,d)/np.dot(d,d))))
      score=float(np.linalg.norm(p-p0-fac*d))
      if best is None or score>best[0]:best=(score,edge,lo,hi,t,knots)
   if best is None or best[0]<.00012:break
   _,edge,lo,hi,t,knots=best; aa=node(*pair(edge,lo));bb=node(*pair(edge,hi));cc=node(*pair(edge,t))
   found=[]
   for idx,tri in enumerate(faces):
    if aa not in tri or bb not in tri:continue
    for k in range(3):
     x,y,z=tri[k],tri[(k+1)%3],tri[(k+2)%3]
     if {x,y}=={aa,bb}:found.append((idx,(x,cc,z),(cc,y,z)))
   assert len(found)==1,(edge,lo,hi,t,found)
   idx,one,two=found[0];faces[idx]=one;faces.append(two);knots.append(t);knots.sort()
 nn=len(allxy);pos=[];norm=[];uvs=[];F=[]
 for x,s in allxy:
  pt,no=frm(x,s,flat);pos.append((pt+T/2*no).tolist());norm.append(no.tolist());uvs.append(uv(x,s,0))
 for x,s in allxy:
  pt,no=frm(x,s,flat);pos.append((pt-T/2*no).tolist());norm.append((-no).tolist());uvs.append(uv(x,s,1))
 for f in faces:
  F.append([(i,i,i)for i in f]);F.append([(i+nn,i+nn,i+nn)for i in f[::-1]])
 direct=collections.Counter((a,b)for f in faces for a,b in zip(f,f[1:]+f[:1]));outline=[(a,b) for a,b in direct if (b,a)not in direct]
 for a,b in outline:
  ids=[b,a,a+nn,b+nn];w=np.array([pos[z]for z in ids]);no=np.cross(w[1]-w[0],w[2]-w[0]);no/=np.linalg.norm(no);ni=len(norm);norm.append(no.tolist());ln=np.linalg.norm(w[1]-w[0]);ui=len(uvs);u0=.15+(.31*(allxy[a][0]+.167)/.334);u1=u0+ln/.32
  uvs.extend(((u0,.061),(u1,.061),(u1,.044),(u0,.044)))
  for seg in ((0,1,2),(0,2,3)):F.append([(ids[k],ui+k,ni)for k in seg])
 return np.array(pos),np.array(norm),np.array(uvs),F,nn,len(outline),allxy
def write(p,V,N,U,F):
 with p.open('w') as f:
  f.write('# Original Halden enamel letter panel; closed real gauge/returned hem/open eye. Godot +Y metres.\no Halden\n')
  for v in V:f.write('v %.8f %.8f %.8f\n'%tuple(v))
  for v in U:f.write('vt %.8f %.8f\n'%tuple(v))
  for v in N:f.write('vn %.8f %.8f %.8f\n'%tuple(v))
  for tri in F:f.write('f '+' '.join('%d/%d/%d'%(a+1,b+1,c+1)for a,b,c in tri)+'\n')
def stable_frame(V,tri,flat):
 from scipy.spatial import ConvexHull
 if flat:return np.eye(3),float(V[:,1].min()),{'method':'analytic flat negative plane'}
 fc=V[tri];sixv=np.einsum('ij,ij->i',fc[:,0],np.cross(fc[:,1],fc[:,2]));com=(fc.sum(axis=1)*sixv[:,None]).sum(axis=0)/(4*sixv.sum())
 hull=ConvexHull(V);candidates=[]
 for face,plane in zip(hull.simplices,hull.equations):
  if plane[1]>-.90:continue
  a,b,c=V[face][:,[0,2]]; M=np.array([b-a,c-a]).T
  if abs(np.linalg.det(M))<1e-11:continue
  w=np.linalg.solve(M,com[[0,2]]-a);w=np.array([1-w.sum(),*w])
  if w.min()>1e-5:candidates.append((w.min(),face,plane,w))
 if not candidates:raise ValueError('no stable support facet under real volume centroid')
 candidates.sort(key=lambda r:-r[0]);m,f,pl,w=candidates[0];n=-pl[:3]/np.linalg.norm(pl[:3]);target=np.array([0.,1.,0.]);cross=np.cross(n,target);si=np.linalg.norm(cross);co=np.dot(n,target)
 k=np.array([[0.,-cross[2],cross[1]],[cross[2],0,-cross[0]],[-cross[1],cross[0],0.]])
 rot=np.eye(3)+k+(k@k)/(1+co);V2=V@rot.T;floor=float(V2[:,1].min())
 xyz=V2[f].copy();xyz[:,1]-=floor
 return rot,floor,{'method':'Downward convex-hull support facet whose three contacts actually bracket the signed-solid center of mass. Rigid placement only; no flattening of dents or hem.','pre_rotate_center_of_mass_m':com.tolist(),'receiving_XYZ_m':xyz.tolist(),'barycentric_center_weights':w.tolist(),'tilt_deg':float(np.rad2deg(np.arccos(co))),'unseated_lowest_m':float(V[:,1].min())}
def main():
 prefix=P/'proof/flat-control' if ONLYFLAT else P/'production/mesh';prefix.mkdir(parents=True,exist_ok=True);stats={};height=None
 for tier in ('Near','Far'):
  v,n,uvs,faces,nn,ne,param=data(tier,ONLYFLAT);tri=np.asarray([[x[0]for x in f]for f in faces]);u=np.asarray([[x[1]for x in f]for f in faces]);fc=v[tri];fcuv=uvs[u];du=fcuv[:,1]-fcuv[:,0];dv=fcuv[:,2]-fcuv[:,0];ua=du[:,0]*dv[:,1]-du[:,1]*dv[:,0];ar=np.linalg.norm(np.cross(fc[:,1]-fc[:,0],fc[:,2]-fc[:,0]),axis=1);ed=collections.Counter(tuple(sorted((int(a),int(b))))for f in tri for a,b in zip(f,np.roll(f,-1)));svol=np.einsum('ij,ij->i',fc[:,0],np.cross(fc[:,1],fc[:,2])).sum()/6
  if height is None:rot,height,support=stable_frame(v,tri,ONLYFLAT)
  v=v@rot.T;n=n@rot.T
  v[:,1]-=height;f=prefix/f'SM_Halden_{tier}.obj';write(f,v,n,uvs,faces);stats[tier]={'triangles':len(faces),'vertices':len(v),'edges':len(ed),'boundary_issue_edges':sum(c!=2 for c in ed.values()),'uv_zero_area':int((abs(ua)<1e-13).sum()),'zero_area_faces':int((ar<1e-13).sum()),'signed_volume_cm3':round(svol*1e6,6),'bbox_m':[np.min(v,axis=0).tolist(),np.max(v,axis=0).tolist()],'world_pivot_grade_shift_m':height,'placement':support,'rotation_basis':rot.tolist(),'sheet_midpoint_vertices':nn,'boundary_segments_including_true_hole':ne,'minimum_paired_gauge_mm':float(np.linalg.norm(v[:nn]-v[nn:2*nn],axis=1).min()*1000),'maximum_paired_gauge_mm':float(np.linalg.norm(v[:nn]-v[nn:2*nn],axis=1).max()*1000),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
  assert all(c==2 for c in ed.values()) and (ar>1e-13).all() and (abs(ua)>1e-13).all() and svol>0,stats[tier]
 print(stats);(P/'proof'/('flat-topology.json'if ONLYFLAT else 'topology.json')).write_text(json.dumps(stats,indent=2)+'\n')
if __name__=='__main__':main()
