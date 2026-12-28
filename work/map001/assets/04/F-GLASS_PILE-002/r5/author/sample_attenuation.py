"""Blender CPU geometric calibration of a small near-glass attenuation lookup. No display/GPU/engine pixels. Read R4's shipped OBJ and linear maps, trace actual interfaces, and save deterministic camera-separated data. Rebuild from the immutable R4 source directory; no geometry is invented."""
from pathlib import Path
import bpy,json,math,sys,hashlib,os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
here=Path(__file__).resolve().parents[1]
R4=Path(os.environ.get('COMBER_R4',here.parent/'r4')).resolve()
OUT=Path(os.environ.get('COMBER_SAMPLES',here/'proof'/'work')).resolve();OUT.mkdir(exist_ok=True,parents=True)
targetnames=['AmberHeel','OliveShoulder']
def geo(n):
 v=[];t=[];vn=[];f=[];ft=[];fn=[]
 for l in (R4/f'production/meshes/Near_{n}.obj').read_text().splitlines():
  if l.startswith('v '):v.append(Vector(tuple(map(float,l[2:].split()))))
  elif l.startswith('vt '):t.append(Vector(tuple(map(float,l[3:].split()))))
  elif l.startswith('vn '):vn.append(Vector(tuple(map(float,l[3:].split()))))
  elif l.startswith('f '):
   trip=[[int(z)-1 for z in k.split('/')]for k in l[2:].split()];f.append(tuple(q[0]for q in trip));ft.append(tuple(q[1]for q in trip));fn.append(tuple(q[2]for q in trip))
 return v,t,vn,f,ft,fn,BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0.)
def tex(p,chan):
 im=bpy.data.images.load(str(p));im.colorspace_settings.name='Non-Color';w,h=im.size[:];return tuple(im.pixels)[chan::4],w,h
def bil(map,uv):
 a,w,h=map;x=max(0,min(w-1.,uv.x*w-.5));y=max(0,min(h-1.,uv.y*h-.5));i=int(x);j=int(y);k=min(w-1,i+1);l=min(h-1,j+1);s=x-i;t=y-j
 return (1-t)*((1-s)*a[j*w+i]+s*a[j*w+k])+t*((1-s)*a[l*w+i]+s*a[l*w+k])
def refr(d,n,eta):
 co=-d.dot(n);v=1-eta*eta*(1-co*co)
 return (eta*d+(eta*co-math.sqrt(v))*n).normalized() if v>=0 else None
def reflect(d,n):return (d-2*d.dot(n)*n).normalized()
def bc(p,a,b,c):
 e=b-a;f=c-a;q=p-a;d00=e.dot(e);d01=e.dot(f);d11=f.dot(f);d20=q.dot(e);d21=q.dot(f);den=d00*d11-d01*d01
 if den<1e-20:return [1.,0.,0.]
 b=(d11*d20-d01*d21)/den;c=(d00*d21-d01*d20)/den;return [1-b-c,b,c]
def transport(p,d,n,bvh):
 inside=refr(d,n,1/1.51);total=0.;bounces=0
 for i in range(14):
  z,n2,idx,dd=bvh.ray_cast(p+inside*4e-7,inside)
  if z is None:return 0.,bounces,'miss'
  total+=(z-p).length;outward=n2 if inside.dot(n2)>0 else -n2;out=refr(inside,-outward,1.51)
  if out is not None:return total,bounces,'exit'
  bounces+=1;p=z;inside=reflect(inside,outward)
 return 0.,bounces,'trapped'
def camvis(k,g,group,camera_id,eye,T,W,H,fw,edge,cal):
 v,t,n,f,ft,fn,bvh=g;fw=math.tan(math.radians(fw)/2);F=(T-eye).normalized();R=F.cross(Vector((0.,1.,0.))).normalized();U=R.cross(F).normalized();rows=[];ct={'miss':0,'trapped':0,'backface':0,'hit':0}
 for y in range(H):
  for x in range(W):
   view=(F+R*((x+.5-W/2)*2*fw/W)+U*((H/2-y-.5)*2*fw/W)).normalized();p,gn,idx,dd=bvh.ray_cast(eye,view)
   if p is None:continue
   ct['hit']+=1
   if gn.dot(view)>0.:ct['backface']+=1;continue
   w=bc(p,*[v[i]for i in f[idx]]);uv=sum((t[i]*a for i,a in zip(ft[idx],w)),Vector((0.,0.)));nn=sum((n[i]*a for i,a in zip(fn[idx],w)),Vector((0.,0.,0.))).normalized()
   ndv=max(0.,min(1.,nn.dot(-view)));rt=refr(view,nn,1/1.51);th=max(.00065,bil(cal,uv)*.008);e=bil(edge,uv);old=th*(1+.76*e)/max(.48,abs(nn.dot(rt)));physical,bounces,status=transport(p,view,gn,bvh)
   if status!='exit':ct[status]+=1;continue
   rows.append((float(group),float(camera_id),uv.x,uv.y,ndv,old*1000,physical*1000,float(bounces),x,y))
 return rows,ct
def godot(v):return Vector((v[0],v[2],-v[1]))
fixed=[('hero',(.088,-.201,.169),(-.006,.01,.004),51),('alternate',(-.139,.142,.116),(-.006,.01,.004),50),('rim',(.06,.10,.05),(.006,.047,.006),70)]
edge=tex(R4/'production/maps/Comber_Control.png',2)
for k in targetnames:
 g=geo(k);arr=np.array([tuple(p)for p in g[0]]);mins,maxs=arr.min(0),arr.max(0);origin=Vector((mins+maxs)/2);dia=float(np.linalg.norm(maxs-mins));cal=tex(R4/f'production/maps/{k}_WallCaliper.png',0);rows=[];records=[]
 # 20 training orbits; six disjoint orbit directions and 3 existing actual production cameras are never touched by fitting. Target is one fragment to avoid evaluating its neighbor as if it shared optical paths.
 for cid,(az,el) in enumerate([(a+o,e)for o,e in [(0,18),(17,40),(37,65),(48,79)]for a in (0,72,144,216,288)]+[(51,27),(118,56),(189,38),(259,70),(320,24),(342,60)]):
  yaw,pit=math.radians(az),math.radians(el);d=Vector((math.cos(yaw)*math.cos(pit),math.sin(pit),math.sin(yaw)*math.cos(pit)));eye=origin+d*(dia*1.60);group=0 if cid<20 else 1;r,ct=camvis(k,g,group,cid,eye,origin,107,80,39,edge,cal);rows.extend(r);records.append(dict(id=cid,split='train'if group==0 else 'withheld',azimuth=az,elevation=el,accepted=len(r),**ct))
 for i,(label,eye,T,lens)in enumerate(fixed):
  r,ct=camvis(k,g,2,26+i,godot(eye),godot(T),360,244,math.degrees(2*math.atan(18/lens)),edge,cal);rows.extend(r);records.append(dict(id=26+i,split='fixed-unseen',label=label,accepted=len(r),**ct))
 np.savez_compressed(OUT/(k+'-paths.npz'),rows=np.asarray(rows,np.float32))
 (OUT/(k+'-cameras.json')).write_text(json.dumps(records,indent=2)+'\n')
 print(k,len(rows),'unseen',sum(v['accepted']for v in records if v['split']!='train'),flush=True)
