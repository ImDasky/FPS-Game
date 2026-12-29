"""CPU source-replay of the native multiply darkening mask on true donor triangles, existing corrected source photons.
No proof of native blend backend, specular/water physics or GPU rendering. Run Blender with original source and street archive.
"""
import bpy,json,sys,runpy,math,hashlib
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
r=Path(__file__).resolve().parents[1];h=r.parent.parent/'M-HAZE-002';inp,street=map(lambda x:Path(x).resolve(),sys.argv[sys.argv.index('--')+1:])
sys.argv=['blender','--',str(inp),str(street),'init-only'];S=runpy.run_path(str(h/'r1/source/optical_replay.py'))
S['wr'].__globals__['out']=r/'previews';wr=S['wr'];read=S['linear'];norm=S['norm'];smooth=S['smooth'];opaque=S['opaquetree'];P=np.array([5.75,.1,-6.7])
verts=[];faces=[];kind=[]
for i,t in enumerate(['wall','paving']):
 f=r.parent/'r1/production'/('Calder-'+t+'.obj');v=[];ix=[]
 for s in f.read_text().splitlines():
  a=s.split()
  if a[:1]==['v']:v.append(list(map(float,a[1:4])))
  elif a[:1]==['f']:ix.append([int(z)-1 for z in a[1:]])
 faces.extend((np.asarray(ix)+len(verts)).tolist());verts.extend((np.array(v)+P).tolist());kind.extend([bool(i)]*len(ix))
tree=BVHTree.FromPolygons(verts,faces,all_triangles=True);kind=np.asarray(kind,bool)
def ribbon(d,w):return 1-smooth(.30,1.,abs(d)/w)
def base_damp(z):return np.maximum(ribbon(z+.035,.142*(1+.07*np.sin(48*z))),.63*ribbon(z-.095,.08))
def mask(q,pave):
 t=np.where(pave,np.clip(-q[:,0],0,.75),np.maximum(0,q[:,1]))
 z=q[:,2]
 side=.036*np.sin(6.6*t)*smooth(0,.15,t);spread=1+.23*np.sin(4*t)*smooth(0,.18,t)
 main=base_damp((z-side)/spread)*(1-smooth(.27,.72,t));fork=.37*ribbon(z-(.115+.052*np.sin(5*t)),.065)*smooth(.07,.22,t)*(1-smooth(.30,.61,t))
 toe=base_damp(z)*(1-smooth(.032,.23,t))
 a=.93*ribbon(z-(-.043+.014*np.sin(11*t)+.007*np.cos(30*t)),.021+.01*np.sin(12*t)**2);a*=smooth(.04,.16,t)*(1-smooth(1.22,1.28,t))*(.75+.25*np.sin(7*t+.2)**2)
 b=.58*ribbon(z-(.058+.010*np.sin(18*t)),.024+.009*np.sin(17*t+.6)**2);b*=smooth(.15,.33,t)*(1-smooth(1.19,1.28,t))*(.68+.32*np.sin(12*t)**2)
 c=.38*ribbon(z-(-.103+.024*np.sin(8*t)),.032)*smooth(.07,.29,t)*(1-smooth(.54,.88,t))
 return np.where(pave,np.maximum(main,fork),np.maximum(toe,np.maximum(a,np.maximum(b,c))))
for name in ['court','cross','sill']:
 f=inp/'raw'/(name+'.exr');m=json.loads((inp/'raw'/(name+'.json')).read_text());assert S['sha'](f.read_bytes())==m['raw_linear_sha256']
 I=read(f);H,W=I.shape[:2];cam=m['camera'];eye=np.asarray(cam['eye']);F=norm(np.asarray(cam['target'])-eye);R=norm(np.cross(F,[0,1,0]));U=norm(np.cross(R,F));lens=cam['lens_mm'];Y,X=np.mgrid[0:H,0:W];V=norm(F+((X+.5)/W-.5)[...,None]*36/lens*R+((Y+.5)/H-.5)[...,None]*36*H/W/lens*U).reshape(-1,3);o=Vector(eye)
 active=[];coords=[];pave=[];nearest=[];index=[];false_hits=0
 for j,vec in enumerate(V):
  hit,n,ix,dist=tree.ray_cast(o,Vector(vec),45)
  if ix is None:continue
  receiver=opaque.ray_cast(o,Vector(vec),45)[3]
  if receiver is None or dist>receiver+.00085:false_hits+=1;continue
  coords.append(np.array(hit)-P);pave.append(kind[ix]);nearest.append(receiver-dist);index.append(j)
 if not index:print(name,'no direct field intersection',flush=True);continue
 coords=np.asarray(coords);pave=np.asarray(pave);q=mask(coords,pave);q*=.65*(1-smooth(10,24,np.linalg.norm(eye-P)));q=np.where(q<.001,0,q)
 a=I.reshape(-1,3).copy();a[index]*=1-q[:,None]*(1-np.array([.58,.65,.68]))
 G=a.reshape(H,W,3)
 wr(name+'-dry.png',I);wr(name+'-damp.png',G)
 d={'asset':'M-WATER_LEAK-003 Calder R2','source':'Original Overcourt corrected immutable Cycles reference, exact original mesh-derived overlay triangles and true nearest opaque BVH depth; CPU multiplicative approximation of intended native blend, not native shader screenshot.','camera':cam,'reference_sha256':m['raw_linear_sha256'],'actual_hits':len(index),'active_wall_pixels':int(((q>.001)&~pave).sum()),'active_paving_pixels':int(((q>.001)&pave).sum()),'max_damp_strength':float(q.max()),'other_occluder_reject_count':false_hits,'max_linear_delta':float(np.max(abs(I-G))), 'visible_hit_distance_offset_m_range':[float(min(nearest)),float(max(nearest))]}
 (r/'evidence'/(name+'-actual-optics.json')).write_text(json.dumps(d,indent=2)+'\n');print(name,d,flush=True)
# Mathematical seam: same width, center, striation, and strength at actual world base for the two receiver material regions.
z=np.linspace(-.3,.3,601);pts=np.c_[np.zeros_like(z),np.zeros_like(z),z];err=float(max(abs(mask(pts,np.ones(len(z),bool))-mask(pts,np.zeros(len(z),bool)))));assert err<1e-12
(r/'evidence/continuous-seam-mask.json').write_text(json.dumps({'actual_matched_base_stations':len(z),'max_unit_strength_difference':err,'scope':'Actual authored wet mask across the registered base line; no GPU z-fighting or reflection claim.'},indent=2)+'\n')
