"""Actual reusable exterior-facing physical paint film generator on verified authored wood polygon source. Thin closed film, intentional peeled notches exposing real underlying stock, no random noise or photo donor fabrication."""
from pathlib import Path
import sys,json,hashlib,math,importlib.util
import numpy as np
D=Path(__file__).resolve().parents[1];N=D/'native';N.mkdir(exist_ok=True)
original,kernel=map(Path,sys.argv[1:3]);sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert sha(kernel)=='ff83c466803ab5a887381cae28b735e4106c9ea0d08f97c7040d9f676ca80fdd'
spec=importlib.util.spec_from_file_location('FilmKernel',kernel);K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
orig=json.loads((original/'geometry.json').read_text());roles={};probes=[];proof={}
# Real film thickness 0.18mm exterior; backside 0.02mm inside source only for no coincident surfaces.
front=.00016;rear=-.00002
# Physically motivated localized edge loss: low rails, exposed stile ends and selected slat lips; asymmetric placements.
peels={'leaf_0_stile0':(.16,.038,.006),'leaf_0_stile1':(.72,.025,.0045),'leaf_1_stile0':(.31,.028,.0047),'leaf_1_stile1':(.84,.021,.0045),'leaf_0_rail0':(.23,.036,.0065),'leaf_1_rail0':(.68,.033,.006),'leaf0_louvre0':(.37,.025,.0037),'leaf0_louvre3':(.69,.019,.0034),'leaf0_louvre6':(.46,.026,.004),'leaf1_louvre2':(.20,.022,.0037),'leaf1_louvre12':(.56,.027,.004),'leaf1_louvre16':(.77,.020,.0034)}
def read(p):
 v=[];uv=[];f=[];ft=[]
 for l in p.read_text().splitlines():
  s=l.split()
  if not s:continue
  if s[0]=='v':v.append([float(x)for x in s[1:]])
  if s[0]=='vt':uv.append([float(x)for x in s[1:]])
  if s[0]=='f':
   a=[list(map(int,x.split('/')))for x in s[1:]];f.append([x[0]-1 for x in a]);ft.append([x[1]-1 for x in a])
 return np.array(v),np.array(f),np.array(uv)[np.array(ft)]
def cr(a,b):return a[0]*b[1]-a[1]*b[0]
def area(p):return np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))/2
def triangulate(p):
 order=list(range(len(p)));out=[]
 while len(order)>3:
  for i,b in enumerate(order):
   a,c=order[i-1],order[(i+1)%len(order)]
   if cr(p[b]-p[a],p[c]-p[a])<=1e-13:continue
   if any(min(cr(p[b]-p[a],p[j]-p[a]),cr(p[c]-p[b],p[j]-p[b]),cr(p[a]-p[c],p[j]-p[c]))>=-1e-13 for j in order if j not in (a,b,c)):continue
   out.append((a,b,c));order.pop(i);break
  else:raise ValueError(('polygon triangulation',p.tolist(),order))
 out.append(tuple(order));return out
def loops(F):
 ed={}
 for a,b,c in F:
  for u,v in [(a,b),(b,c),(c,a)]:
   k=tuple(sorted((u,v)))
   if k in ed:del ed[k]
   else:ed[k]=(u,v)
 e=list(ed.values());out=[]
 while e:
  a,b=e.pop(0);ll=[a,b]
  while ll[-1]!=ll[0]:
   j=next((i for i,(x,y)in enumerate(e)if x==ll[-1]),None)
   if j is None:raise ValueError('non-directed film boundary')
   x,y=e.pop(j);ll.append(y)
  out.append(ll[:-1])
 return out
def chart(v,f,U,rows,normal):
 pos=v[f[rows]];origin=pos[0,0];edge=pos[0,1]-origin;ex=edge/np.linalg.norm(edge);ey=np.cross(normal,ex);coords=np.stack([(pos-origin)@ex,(pos-origin)@ey],axis=2)
 def project(q):return np.column_stack(((q-origin)@ex,(q-origin)@ey))
 def world(p):return origin+p[:,0,None]*ex+p[:,1,None]*ey
 def uv(q):
  a=coords[:,0];e=coords[:,1]-a;h=coords[:,2]-a;w=q-a;det=e[:,0]*h[:,1]-e[:,1]*h[:,0];valid=np.abs(det)>1e-14;l=np.divide(w[:,0]*h[:,1]-w[:,1]*h[:,0],det,out=np.zeros_like(det),where=valid);m=np.divide(e[:,0]*w[:,1]-e[:,1]*w[:,0],det,out=np.zeros_like(det),where=valid);inside=np.flatnonzero(valid&(l>=-1e-5)&(m>=-1e-5)&(l+m<=1.00001))
  if not inside.size:raise ValueError(('UV no original triangle',q.tolist()))
  i=inside[0];return U[rows[i],0]*(1-l[i]-m[i])+U[rows[i],1]*l[i]+U[rows[i],2]*m[i]
 return project,world,uv
def simplify(p):
 p=list(p);changed=True
 while changed and len(p)>3:
  changed=False
  for i,x in enumerate(p):
   a=p[i-1];b=p[(i+1)%len(p)]
   if abs(cr(x-a,b-x))<1e-11 and np.dot(x-a,b-x)>0:p.pop(i);changed=True;break
 return np.array(p)
def film(m,n,poly,xyz,uv,norm,patch):
 p=simplify(poly)
 if area(p)<0:p=p[::-1]
 original_area=area(p);chip=None
 if patch:
  lengths=np.linalg.norm(np.roll(p,-1,axis=0)-p,axis=1);i=int(np.argmax(lengths));a=p[i];b=p[(i+1)%len(p)];L=lengths[i];e=(b-a)/L;inward=np.array([-e[1],e[0]])
  # No artificial noise, a finite individual loss shaped around an actual exposed edge. Scale to actual face edge and depth.
  extent=np.max((p-a)@inward);t,span,dep=patch;span=min(span,L*.38);dep=min(dep,extent*.27)
  if span>.003 and dep>.0009 and L>.012:
   mid=np.clip(t*L,span*.65,L-span*.65);lo=mid-span/2;hi=mid+span/2
   points=[a+e*lo,a+e*(lo+.15*span)+inward*(dep*.42),a+e*(lo+.34*span)+inward*(dep*.78),a+e*(lo+.48*span)+inward*dep,a+e*(lo+.64*span)+inward*(dep*.71),a+e*(lo+.83*span)+inward*(dep*.39),a+e*hi]
   p=np.vstack((p[:i+1],points,p[i+1:]))
   chip=a+e*mid+inward*(dep*.32);on=a+e*mid+inward*(dep*1.55)
   # Both measured sample locations are interior to actual original coated face; peeled point deliberately removed.
   probes.append({'component':n,'actual_underlying_point_world_local_m':xyz(np.array([chip]))[0].tolist(),'coated_point_world_local_m':xyz(np.array([on]))[0].tolist(),'normal':norm.tolist(),'actual_peel_length_mm':span*1000,'actual_peel_depth_mm':dep*1000})
 p=simplify(p);tri=triangulate(p);v0=xyz(p);nverts=len(p);v=np.vstack((v0+norm*rear,v0+norm*front));f=[];us=[];ss=[]
 for a,b,c in tri:
  f.extend([(c,b,a),(a+nverts,b+nverts,c+nverts)]);u=[uv(p[x])for x in [a,b,c]];us.extend([u[::-1],u]);ss.extend([0,0])
 for i in range(nverts):
  j=(i+1)%nverts;f.extend([(i,j,j+nverts),(i,j+nverts,i+nverts)]);L=np.linalg.norm(p[j]-p[i])/.8;h=(front-rear)/.8;us.extend([[(0,0),(L,0),(L,h)],[(0,0),(L,h),(0,h)]]);ss.extend([0,0])
 m.add(v,f,us,ss,n);return original_area,area(p)
for tier in ['Near','Far']:
 near=tier=='Near';M=K.Mesh('Coating'+tier);sum_original=0.;sum_coated=0.;faces=0;faces_skipped=0;eligible_components=0
 for role in ['Timber','Slats']:
  name=role+tier;old=original/orig['roles'][name]['file'];assert sha(old)==orig['roles'][name]['sha256'];v,f,U=read(old)
  k=0
  for c in orig['roles'][name]['components']:
   ids=np.arange(k,k+c['triangles']);k+=c['triangles'];tri=v[f[ids]];nn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);ar=np.linalg.norm(nn,axis=1)/2;nn/=2*ar[:,None];groups={}
   for z,fi in enumerate(ids):
    if nn[z,2]<.45:continue
    # Broad existing exterior-facing surface planes. No film on narrow structural mounting faces.
    key=tuple(np.r_[np.round(nn[z],5),round(float(np.dot(nn[z],tri[z,0])),6)])
    groups.setdefault(key,[]).append(fi)
   large=[]
   for ky,rr in groups.items():
    ff=f[rr];p=v[ff];ar=float(np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()/2)
    if ar<.000024:faces_skipped+=1;continue
    normal=np.cross(p[0,1]-p[0,0],p[0,2]-p[0,0]);normal/=np.linalg.norm(normal);large.append((ar,rr,normal))
   if large:eligible_components+=1
   if not large:continue
   best=max(range(len(large)),key=lambda i:large[i][0])
   for g,(ar,rr,normal)in enumerate(large):
    project,xyz,uv=chart(v,f,U,rr,normal)
    for l,loop in enumerate(loops(f[rr])):
     poly=project(v[loop]);patch=peels.get(c['name'])if near and g==best and l==0 else None
     a,b=film(M,c['name']+'_'+str(g)+'_'+str(l),poly,xyz,uv,normal,patch);sum_original+=a;sum_coated+=b;faces+=1
 p=N/f'SM_URB_AldwychWeatheredPaintFilm{tier}_001.obj';u,ix=np.unique(np.round(np.asarray(M.uv).reshape(-1,2),8),axis=0,return_inverse=True)
 with p.open('w')as f:
  f.write('# Actual separately closed film on exact existing stationary timber source, no new texture donor.\n')
  for q in M.v:f.write('v %.8f %.8f %.8f\n'%tuple(q))
  for q in u:f.write('vt %.8f %.8f\n'%tuple(q))
  f.write('s off\n')
  for a,b in zip(M.f,ix.reshape(-1,3)):f.write('f '+' '.join(f'{x+1}/{y+1}'for x,y in zip(a,b))+'\n')
 roles[tier]={'file':p.name,'sha256':sha(p),'triangles':len(M.f),'vertices':len(M.v),'components':M.c}
 proof[tier]={'closed_film_components':faces,'original_eligible_covered_area_m2':sum_original,'actual_paint_coated_area_m2':sum_coated,'actual_physically_peeled_area_mm2':(sum_original-sum_coated)*1e6,'eligible_old_member_count':eligible_components,'tiny_uncoated_faces':faces_skipped}
j={'scope':'Aldwych existing exact stationary exterior timber source, separate physical authored coat film only. Thin broad-face PBR paint shell with actual notched peel boundaries, original source retained. No functioning hardware, real engineering or material chemistry claim. Family master art held until tested.','roles':roles,'proof':proof,'actual_peel_probes':probes,'original_source_geometry_sha256':sha(original/'geometry.json'),'film_thickness_mm':(front-rear)*1000,'outer_projection_mm':front*1000,'backside_overlap_mm':abs(rear)*1000,'material_source':'Existing authenticated Wood092 CC0 PBR, no new authored scan or duplicate pixels; matte desaturated painted timber inspired finish.'}
(N/'geometry.json').write_text(json.dumps(j,indent=2)+'\n');print('FILM',proof,'peels',len(probes),'tris',[(k,v['triangles'])for k,v in roles.items()])
