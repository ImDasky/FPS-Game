"""D-METAL_FENCE-001 Burnet Court: editable, separate original game-art meshes.
All coordinates metres, Godot Y-up, repeat X+2m. This is decorative fictional scenery."""
from pathlib import Path
import sys,math,json,hashlib,collections
import numpy as np
r=Path(__file__).resolve().parents[1];out=r/'production';E=r/'evidence';out.mkdir(exist_ok=True);E.mkdir(exist_ok=True)
A=np.array
def norm(a):
 a=np.asarray(a,float);return a/(float(np.linalg.norm(a)) or 1.)
def v3(p):return tuple(0. if abs(float(k))<5e-10 else round(float(k),8)for k in p)
class Mesh:
 def __init__(self,n):
  self.name=n;self.p=[];self.n=[];self.t=[];self.id={};self.tris=[];self.tags=[]
 def tri(self,p,q,s,d,tag,ns=None):
  vs=[np.array(x,float)for x in (p,q,s)];cr=np.cross(vs[1]-vs[0],vs[2]-vs[0]);assert np.linalg.norm(cr)>1e-15,(tag,vs);cr=norm(cr);normal=np.asarray(d,float)
  if np.dot(cr,normal)<0:cr=-cr;inds=[0,2,1]
  else:inds=[0,1,2]
  face=[]
  for i in inds:
   pt=vs[i];n1=cr if ns is None else norm(ns[i]);# metric finish direction; subtle finish size unchanged with LOD
   if abs(cr[1])>=max(abs(cr[0]),abs(cr[2])):uv=(pt[0]/.48+1.31,pt[2]/.48+.61)
   elif abs(cr[0])>=abs(cr[2]):uv=(pt[2]/.48+.33,pt[1]/.48)
   else:uv=(pt[0]/.48+.11,pt[1]/.48+.17)
   key=(v3(pt),v3(n1),tuple(round(float(x),7)for x in uv))
   if key not in self.id:
    self.id[key]=len(self.p);self.p.append(key[0]);self.n.append(key[1]);self.t.append(key[2])
   face.append(self.id[key])
  self.tris.append(tuple(face));self.tags.append(tag)
 def quad(self,a,b,c,d,normal,tag):
  self.tri(a,b,c,normal,tag);self.tri(a,c,d,normal,tag)
 def save(self,p):
  with p.open('w')as f:
   f.write('# Original editable Burnet Court game geometry. Y up; metres.\no '+self.name+'\n')
   for a in self.p:f.write('v %.8f %.8f %.8f\n'%a)
   for a in self.t:f.write('vt %.7f %.7f\n'%a)
   for a in self.n:f.write('vn %.8f %.8f %.8f\n'%a)
   old=None
   for t,tag in zip(self.tris,self.tags):
    if tag!=old:f.write('g '+tag+'\n');old=tag
    f.write('f '+' '.join(f'{k+1}/{k+1}/{k+1}'for k in t)+'\n')
  pp=np.array(self.p);f=np.array(self.tris);pos,inx=np.unique(pp,axis=0,return_inverse=True);faces=inx[f];es=np.vstack([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]);keys,inv,ct=np.unique(np.sort(es,axis=1),axis=0,return_inverse=True,return_counts=True);sign=np.bincount(inv,weights=np.where(es[:,0]<es[:,1],1.,-1.));svol=float(np.sum(np.sum(pp[f[:,0]]*np.cross(pp[f[:,1]],pp[f[:,2]]),axis=1))/6.)
  assert min(ct)==2 and max(ct)==2 and np.all(sign==0) and svol>0,(p,np.unique(ct,return_counts=True),np.count_nonzero(sign),svol)
  return {'name':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'triangles':len(f),'source_mesh_vertices':len(pp),'physical_unique_xyz':len(pos),'edges_exactly_twice':len(keys),'winding_failures':int(np.count_nonzero(sign)),'checked_positive_volume_m3':svol,'bounds_m':[pp.min(axis=0).tolist(),pp.max(axis=0).tolist()],'closed_groups':sorted(set(self.tags))}
def rounded(half_x,half_z,radius,sub):
 out=[]
 for cx,cz,base in [(half_x-radius,half_z-radius,0),(-half_x+radius,half_z-radius,np.pi/2),(-half_x+radius,-half_z+radius,np.pi),(half_x-radius,-half_z+radius,3*np.pi/2)]:
  for a in np.linspace(base,base+np.pi/2,sub+1):out.append((cx+radius*np.cos(a),cz+radius*np.sin(a)))
 return out
def ring_solid(m,center,levels,tag,sub,split_top=None):
 x,z=center;layers=[]
 for y,hx,hz,r in levels:layers.append([A([x+dx,y,z+dz])for dx,dz in rounded(hx,hz,r,sub)])
 for j in range(len(layers)-1):
  lo,hi=layers[j:j+2]
  for i in range(len(lo)):
   nxt=(i+1)%len(lo);a,b,c,d=lo[i],lo[nxt],hi[nxt],hi[i];e=(a+b+c+d)*.25;expect=A([e[0]-x,0,e[2]-z]);# Evaluate sloping/flat shoulder direction from cross-section, not unweighted mesh centre.
   if abs(hi[0][1]-lo[0][1])<1e-12:expect=A([0,1. if (levels[j][1]+levels[j][2])>(levels[j+1][1]+levels[j+1][2]) else -1.,0])
   m.quad(a,b,c,d,expect,tag)
 for y0,lay,sy in [(levels[0][0],layers[0],-1.),(levels[-1][0],layers[-1],1.)]:
  for i,a in enumerate(lay):m.tri(a,lay[(i+1)%len(lay)],(x,y0,z),(0,sy,0),tag)
def rounded_peg(m,cx,cz,side,tag):
 rings=[(.014,.0046),(.0148,.0052),(.0193,.0052),(.0202,.0047),(.0210,.0031)] if side else [(.014,.0048),(.0198,.005),(.0208,.0028)]
 n=12 if side else 6;vs=[] 
 for y,rad in rings:vs.append([A([cx+rad*math.cos(k*2*math.pi/n+math.pi/12),y,cz+rad*math.sin(k*2*math.pi/n+math.pi/12)])for k in range(n)])
 for j in range(len(vs)-1):
  for i in range(n):
   a,b,c,d=vs[j][i],vs[j][(i+1)%n],vs[j+1][(i+1)%n],vs[j+1][i];v=(a+b+c+d)/4;m.quad(a,b,c,d,[v[0]-cx,0,v[2]-cz],tag)
 for lay,y,sg in [(vs[0],rings[0][0],-1.),(vs[-1],rings[-1][0],1.)]:
  for i in range(n):m.tri(lay[i],lay[(i+1)%n],(cx,y,cz),(0,sg,0),tag)
CENTRES=np.linspace(.146,1.854,13).tolist(); HW=.01005;HD=.00615; R=0.00115;L=.032;H=1.968
RAILS=[(.260,.0155,.0195),(.817,.0165,.0195)]
def make_rail(m,h,ys,zs,near,filled=False):
 tag=f'Pierced_crossrail_{int(1000*h)}';rr=R if near else 0.;open_x=HW+rr;open_z=HD+rr;stations=sorted([L,H]+[v for cx in CENTRES for v in (cx-open_x,cx+open_x)]);z0=zs-.0022
 rows=[-zs,-z0,-open_z,open_z,z0,zs] if near else [-zs,-open_z,open_z,zs]
 def vert(x,z,top):
  drop=max(0,abs(z)-z0)*.82 if near else 0.
  return A([x,h+(ys-drop)*(1 if top else -1),z])
 # Signed rectangular faces. Omit an actual patch for each of thirteen bores.
 for i,(x0,x1)in enumerate(zip(stations,stations[1:])):
  x=(x0+x1)*.5
  for j,(z1,z2)in enumerate(zip(rows,rows[1:])):
   inside=any(abs(x-c)<open_x*.99 for c in CENTRES)and j==(2 if near else 1)
   if inside and not filled:continue
   for top,sg in [(True,1.),(False,-1.)]:
    m.quad(vert(x0,z1,top),vert(x1,z1,top),vert(x1,z2,top),vert(x0,z2,top),(0,sg,0),tag)
  for z in [-zs,zs]:m.quad(vert(x0,z,False),vert(x1,z,False),vert(x1,z,True),vert(x0,z,True),(0,0,np.sign(z)),tag)
 for x in [L,H]:
  for z1,z2 in zip(rows,rows[1:]):m.quad(vert(x,z1,False),vert(x,z2,False),vert(x,z2,True),vert(x,z1,True),(1 if x==H else -1,0,0),tag)
 if filled:return
 for c in CENTRES:
  aperture=[]
  for y,w,z in ([(h+ys,open_x,open_z),(h+ys-R,HW,HD),(h-ys+R,HW,HD),(h-ys,open_x,open_z)] if near else [(h+ys,HW,HD),(h-ys,HW,HD)]):
   aperture.append([A([c-w,y,-z]),A([c+w,y,-z]),A([c+w,y,z]),A([c-w,y,z])])
  for j in range(len(aperture)-1):
   for i in range(4):
    a,b,cc,d=aperture[j][i],aperture[j][(i+1)%4],aperture[j+1][(i+1)%4],aperture[j+1][i];m0=(a+b+cc+d)/4;m.quad(a,b,cc,d,(c-m0[0],0,-m0[2]),tag)
def build(tier):
 near=tier=='Near';parts={k:Mesh(k+tier)for k in ['Pickets','PiercedRails','IndependentPost','ShoePins']};m=parts['Pickets']
 for idx,x in enumerate(CENTRES):
  top=1.016+.086*(1.-abs((x-1.)/.97)**1.72);w=.00855;z=.0049
  lev=[(.130,w*.85,z*.80,.0013),(.132,w,z,.0017),(top-.047,w,z,.0017),(top-.035,w*.84,z*.94,.0015),(top-.024,w*1.15,z*.98,.0017),(top-.014,w*1.22,z*.87,.0020),(top-.007,w*1.02,z*.67,.0018),(top-.002,w*.70,z*.50,.0013),(top,w*.31,z*.29,.0009)]
  if not near:lev=[lev[i]for i in [1,2,5,8]]
  ring_solid(m,(x,0.),lev,f'Reed_{idx+1:02d}',3 if near else 1)
 for h,ys,z in RAILS:make_rail(parts['PiercedRails'],h,ys,z,near)
 # One unique module post; x=2 terminal is added only for the last section of an assembled run.
 lev=[(0,.055,.047,.007),(.002,.058,.050,.0075),(.011,.058,.050,.0075),(.014,.056,.048,.007),(.014,.037,.036,.005),(.019,.036,.035,.005),(.030,.034,.033,.004),(.051,.032,.032,.0035),(.079,.032,.032,.0035),(1.059,.032,.032,.0035),(1.071,.032,.032,.0035),(1.073,.035,.035,.004),(1.077,.038,.038,.004),(1.082,.038,.038,.004),(1.083,.036,.036,.004),(1.09,.036,.036,.004),(1.109,.024,.024,.004),(1.123,.010,.010,.0025),(1.126,.005,.005,.0019)]
 if not near:lev=[lev[i]for i in [0,3,4,7,9,12,15,16,18]]
 ring_solid(parts['IndependentPost'],(0,0),lev,'Independent_post_and_small_foot',3 if near else 1)
 for i,(x,z) in enumerate([(x,z)for x in [-.045,.045]for z in [-.037,.037]]):rounded_peg(parts['ShoePins'],x,z,near,f'Foot_setting_{i+1}')
 return parts
rec={};controls=r/'tests/controls';controls.mkdir(exist_ok=True)
for tier in ['Near','Far']:
 for name,m in build(tier).items():rec[f'{name}-{tier}']=m.save(out/f'{name}-{tier}.obj')
 control=Mesh('FilledRailGeometryReject'+tier)
 for h,ys,z in RAILS:make_rail(control,h,ys,z,tier=='Near',True)
 rec['NegativeRail-'+tier]=control.save(controls/f'FilledReject-{tier}.obj')
rec['spec']={'picket_centers_x_m':CENTRES,'stock_halfwidth_at_rail':.00855,'stock_halfthickness_at_rail':.0049,'opening_halfsize_m':[HW,HD],'modular_pitch_m':2,'rail_ends_x_m':[L,H],'two_actual_pierced_rails':RAILS,'note':'No cavity behind post or practical structural/operating functionality is inferred. Each rail ends exactly on solid post face, not through it.'};(E/'source-geometry.json').write_text(json.dumps(rec,indent=2)+'\n');print([(tier,sum(v['triangles']for k,v in rec.items() if k.endswith(tier)and not k.startswith('Negative')))for tier in ['Near','Far']])
