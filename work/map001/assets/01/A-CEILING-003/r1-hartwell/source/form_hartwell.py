"""Hartwell A-CEILING-003 original 4m square static service ceiling. Real 6×6 T grid, 30 solid gypsum and six perforated backed factory-coated steel cassettes. True small square holes, 1.4mm metal sheet, folded seats, physical plenum, closed structural and decorative non-enterable collision. Metric room -Y, plenum +Y. Shared material stock is externally pinned, no generated texture noise. Editable numerical construction source; engine mesh OBJ with physical UV charts."""
from pathlib import Path
import sys,math,json,hashlib
import numpy as np
from collections import Counter
D=Path(__file__).resolve().parents[1];out=D/'native';out.mkdir(exist_ok=True)
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.uv=[];self.parts=[];self.vid={}
 def vertex(self,p):
  q=tuple(round(float(k),8) for k in p)
  if q not in self.vid:self.vid[q]=len(self.v);self.v.append(q)
  return self.vid[q]
 def tri(self,pts,uv):
  self.f.append(tuple(self.vertex(p) for p in pts));self.uv.append(tuple(tuple(float(x) for x in v) for v in uv))
 def quad(self,pts,uv):
  for ids in [(0,1,2),(0,2,3)]:self.tri([pts[i] for i in ids],[uv[i] for i in ids])
 def start(self):return len(self.f)
 def finish(self,s,name):
  fs=np.array(self.f[s:]);v=np.array(self.v);p=v[fs];vol=float(np.einsum('ij,ij->i',p[:,0],np.cross(p[:,1],p[:,2])).sum()/6)
  if vol<0:
   for i in range(s,len(self.f)):
    a,b,c=self.f[i];u,vv,w=self.uv[i];self.f[i]=(a,c,b);self.uv[i]=(u,w,vv)
   fs=np.array(self.f[s:]);vol=-vol
  assert vol>1e-11,(name,vol);v=np.array(self.v);t=v[fs];assert np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1).min()>1e-12
  e=Counter(tuple(sorted((int(a),int(b)))) for f in fs for a,b in zip(f,np.roll(f,-1)));assert all(n==2 for n in e.values()),(name,[(x,n) for x,n in e.items() if n!=2][:10]);direct=Counter((int(a),int(b)) for f in fs for a,b in zip(f,np.roll(f,-1)));assert all(direct[a,b]==direct[b,a] for a,b in direct),name
  uv=np.asarray(self.uv[s:]);a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0];assert np.min(np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]))>1e-13,name
  self.parts.append({'name':name,'triangles':len(fs),'vertices':int(len(set(fs.ravel()))),'volume_m3':vol,'bounds_m':[t.reshape(-1,3).min(0).tolist(),t.reshape(-1,3).max(0).tolist()]})
 def write(self):
  fn=out/f'SM_URB_Hartwell{self.name}_003.obj';u,ix=np.unique(np.round(np.array(self.uv).reshape(-1,2),8),axis=0,return_inverse=True)
  with fn.open('w') as w:
   w.write('# Hartwell original editable static ceiling, metres, true mesh relief\n');w.write('s off\n')
   for p in self.v:w.write('v %.8f %.8f %.8f\n'%p)
   for p in u:w.write('vt %.8f %.8f\n'%tuple(p))
   for f,g in zip(self.f,ix.reshape(-1,3)):w.write('f '+' '.join(f'{a+1}/{b+1}' for a,b in zip(f,g))+'\n')
  return {'file':fn.name,'sha256':hashlib.sha256(fn.read_bytes()).hexdigest(),'triangles':len(self.f),'vertices':len(self.v),'components':self.parts}
def planepts(p,y):return [(x,y,z) for x,z in p]
def rect(x0,x1,z0,z1):return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def xyuv(p,tile,phase=(0,0)):return [(x/tile+phase[0],z/tile+phase[1]) for x,y,z in p]
def face(m,p,y,reverse,tile,phase=(0,0)):
 pts=planepts(p,y);uv=xyuv(pts,tile,phase)
 if reverse:pts=pts[::-1];uv=uv[::-1]
 m.quad(pts,uv)
def ring_face(m,outer,inner,y,reverse,tile,phase=(0,0)):
 for i in range(4):
  j=(i+1)%4;face(m,[outer[i],outer[j],inner[j],inner[i]],y,reverse,tile,phase)
def join(m,A,B,tile,reverse=False):
 # Two closed profile rings with metric accumulated tangent + physical slant distance UV coordinates.
 N=len(A);ar=0.
 for i in range(N):
  j=(i+1)%N;dl=float(np.linalg.norm(np.array(A[j])-A[i]));s=float(np.linalg.norm(np.array(B[i])-A[i]));q=float(np.linalg.norm(np.array(B[j])-A[j]));p=[A[i],A[j],B[j],B[i]];u=[(ar/tile,0),((ar+dl)/tile,0),((ar+dl)/tile,q/tile),(ar/tile,s/tile)];ar+=dl
  if reverse:p=p[::-1];u=u[::-1]
  m.quad(p,u)
def tile(perf,far,phase=(0,0),name=''):
 m=Mesh(name);s=m.start();t=.064 if perf else 2.;a=.014;b=.586;bottom=.011;top=.0124 if perf else .028
 xs=[a]+list(np.linspace(.08,.52,11))+[b] if perf else [a,b];zs=xs[:];holes=[]
 for i in range(len(xs)-1):
  for j in range(len(zs)-1):
   x0,x1=xs[i:i+2];z0,z1=zs[j:j+2];q=rect(x0,x1,z0,z1)
   if perf and 1<=i<=10 and 1<=j<=10:
    cx=(x0+x1)/2;cz=(z0+z1)/2;ri=.006;ro=ri if far else .007;h=rect(cx-ro,cx+ro,cz-ro,cz+ro);k=rect(cx-ri,cx+ri,cz-ri,cz+ri);ring_face(m,q,h,bottom,False,t,phase);ring_face(m,q,k,top,True,t,phase)
    if not far:join(m,planepts(h,bottom),planepts(k,bottom+.00055),t); join(m,planepts(k,bottom+.00055),planepts(k,top),t)
    else:join(m,planepts(k,bottom),planepts(k,top),t)
    holes.append([cx,cz])
   else:face(m,q,bottom,False,t,phase);face(m,q,top,True,t,phase)
 # Actual face boundary mesh vertices match exact tessellated side ring; no T-junctions. Inner to exterior fold and back.
 rim=[(x,a) for x in xs[:-1]]+[(b,z) for z in zs[:-1]]+[(x,b) for x in xs[:0:-1]]+[(a,z) for z in zs[:0:-1]]
 if perf:
  prof=[(.014,bottom),(.012,.009),(.010,.009),(.010,.024),(.0114,.024),(.0114,.0104),(.0126,.0104),(.014,top)]
  if far:prof=[prof[i] for i in (0,1,2,3,4,5,7)]
 else:
  prof=[(.014,bottom),(.012,.009),(.010,.009),(.010,.025),(.012,.027),(.014,top)]
  if far:prof=[prof[i] for i in (0,1,2,3,5)] # retain actual 2mm horizontal underside seat plateau (native test caught 0.5mm gap)
 rings=[planepts([(inset+(x-a)*(0.6-2*inset)/(b-a),inset+(z-a)*(0.6-2*inset)/(b-a)) for x,z in rim],y) for inset,y in prof]
 for A,B in zip(rings,rings[1:]):join(m,A,B,t,True)
 m.finish(s,'perforated_100_holes' if perf else 'solid_gypsum');rr=m.write();rr['actual_holes_local_xz']=holes;rr['phase']=phase;return rr
# Closed rectangular ring profiles, exterior seam is exact 4m nominal.
def ring_profile(name,prof,tile):
 m=Mesh(name);s=m.start();rings=[planepts(rect(i,4-i,i,4-i),y) for i,y in prof]
 for A,B in zip(rings,rings[1:]+rings[:1]):join(m,A,B,tile)
 m.finish(s,name);return m.write()
def extrude(m,name,sec,lo,hi,axis,tile):
 # Simple oriented ear triangulation of the real T cross section and physical metric UVs.
 p=np.asarray(sec,float);n=len(p);area=np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1));
 if area<0:p=p[::-1]
 def area(a,b,c):return np.cross(p[b]-p[a],p[c]-p[a])
 order=list(range(n));tri=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a=order[i-1];c=order[(i+1)%len(order)]
   if area(a,b,c)<=1e-12:continue
   if any(min(area(a,b,j),area(b,c,j),area(c,a,j))>=-1e-12 for j in order if j not in (a,b,c)):continue
   tri.append((a,b,c));order.remove(b);break
  else:raise ValueError(name)
 tri.append(tuple(order));P=lambda q,l:(q[0],q[1],l) if axis=='z' else (l,q[1],q[0]);A=[P(q,lo) for q in p];B=[P(q,hi) for q in p];s=m.start()
 for a,b,c in tri:
  m.tri([A[c],A[b],A[a]],[p[c]/tile,p[b]/tile,p[a]/tile]);m.tri([B[a],B[b],B[c]],[p[a]/tile,p[b]/tile,p[c]/tile])
 join(m,A,B,tile);m.finish(s,name)
def box(m,name,x0,x1,y0,y1,z0,z1,tile):extrude(m,name,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,'z',tile)
T=[(-.012,.004),(.012,.004),(.012,.009),(.002,.009),(.002,.045),(-.002,.045),(-.002,.009),(-.012,.009)]
roles={};phases=[(.07,.12),(.36,.57),(.59,.18),(.13,.71)]
for far in [False,True]:
 s='Far' if far else 'Near';roles['Perforated'+s]=tile(True,far,(0,0),'Perforated'+s)
 for i,ph in enumerate(phases):roles['Solid'+str(i)+s]=tile(False,far,ph,'Solid'+str(i)+s)
roles['PerimeterNear']=ring_profile('PerimeterNear',[(0,0),(.082,0),(.084,.001),(.086,.004),(.188,.004),(.188,.009),(.185,.014),(.082,.019),(0,.019)],2.)
roles['PerimeterFar']=ring_profile('PerimeterFar',[(0,0),(.082,0),(.086,.004),(.188,.004),(.188,.009),(.082,.019),(0,.019)],2.)
roles['StructuralEdge']=ring_profile('StructuralEdge',[(0,.019),(.082,.019),(.082,.115),(0,.115)],1.4)
m=Mesh('BackingSlab');box(m,'closed_real_slab',0,4,.115,.16,0,4,1.4);roles['BackingSlab']=m.write()
m=Mesh('TGrid');c=[.2+.6*i for i in range(7)]
for i,k in enumerate(c):extrude(m,'longitudinal_T_'+str(i),[(x+k,y) for x,y in T],.188,3.812,'z',.064)
for i,z in enumerate(c):
 for j,x in enumerate(c[:-1]):
  extrude(m,'cross_T_'+str(i)+'_'+str(j),[(zz+z,y) for zz,y in T],x+.012,x+.6-.012,'x',.064)
  # Two real small folded clip tabs connect cross Tee webs to long Tee web above the visible flange; exact non-overlapped seat.
  for ix,(lo,hi) in enumerate([(x+.002,x+.012),(x+.588,x+.598)]):box(m,'clip_'+str(i)+'_'+str(j)+'_'+str(ix),lo,hi,.021,.030,z-.002,z+.002,.064)
roles['TGrid']=m.write()
perf={(1,1),(1,4),(2,1),(2,4),(3,1),(3,4)};tiles=[]
for iz in range(6):
 for ix in range(6):
  role='Perforated' if (iz,ix) in perf else 'Solid'+str((ix*3+iz)%4);tiles.append({'name':f'Tile_{iz+1}_{ix+1}','kind':role,'origin_m':[.2+.6*ix,0,.2+.6*iz]})
report={'asset':'A-CEILING-003 Hartwell','grid_m':[4,.160,4],'orientation':'Godot +Y plenum/-Y room, exact nominal seam y=0','material_scope':'existing registered real photographed plaster and concrete; exact original authored factory-style powder for metal, not a photo or metal scan','roles':roles,'tile_placements':tiles,'perforated_tiles':len(perf),'each_tile_holes':100,'all_true_holes':len(perf)*100,'nominal_throat_width_m':.012,'near_beveled_mouth_width_m':.014,'metal_sheet_thickness_m':.0014,'panel_pitch_m':.6,'underside_perimeter_y_m':0,'grid_room_face_y_m':.004,'panel_room_face_y_m':.011,'panel_seat_y_m':.009,'primary_rail_upper_y_m':.045,'backing_slab_bottom_m':.115,'backing_slab_top_m':.160,'plenum_clearance_from_perforated_back_m':.115-.0124,'visible_near_triangles':sum(roles[k+'Near']['triangles'] for k in [d['kind'] for d in tiles])+sum(roles[k]['triangles'] for k in ['PerimeterNear','StructuralEdge','BackingSlab','TGrid']),'visible_far_triangles':sum(roles[k+'Far']['triangles'] for k in [d['kind'] for d in tiles])+sum(roles[k]['triangles'] for k in ['PerimeterFar','StructuralEdge','BackingSlab','TGrid'])};(out/'source-dimensions.json').write_text(json.dumps(report,indent=2)+'\n');print('UNIQUE_ROLES',len(roles),'PLACEMENTS',len(tiles),'TRIS',report['visible_near_triangles'],report['visible_far_triangles'],'actual_holes',report['all_true_holes'])
