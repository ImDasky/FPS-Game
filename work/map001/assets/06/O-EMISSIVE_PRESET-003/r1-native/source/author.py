"""Author original non-glyph privacy infill, closed physical coupon and folded witness louvers in metric XY / +Z face coordinates."""
from pathlib import Path
import numpy as np, json, hashlib, math
from PIL import Image
from rounded_coupon import coupon
r=Path(__file__).resolve().parents[1]; mats=r/'production/material';inspect=r/'production/inspection';ev=r/'evidence';sh=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
W,H=512,256;yy,xx=np.mgrid[:H,:W];x=(xx+.5)/W*256.;y=(1.-(yy+.5)/H)*128.
def smooth(a,b,q):
 u=np.clip((q-a)/(b-a),0.,1.);return u*u*(3.-2.*u)
# Signed distance to an 8 mm-radius rectangle: physical ceramic frit, 4 mm inner polish, etched field.
ax=np.abs(x-128)-(128.-8);ay=np.abs(y-64)-(64.-8)
inner=8.-(np.sqrt(np.maximum(ax,0.)**2+np.maximum(ay,0.)**2)+np.minimum(np.maximum(ax,ay),0.))
transmit_base=smooth(3.,4.2,inner);core=smooth(8.,10.4,inner)
# One broad diagonal privacy apron: a softly eased top edge and two clear 1mm ribbons left by the masking tool.
# No random noise, periodic sine ridges, text, glyphs, or repeats. Lower plane stays continuous between polished slots.
t=smooth(26.,230.,x);datum=77.-20.*t
z=datum-y
band=smooth(-12.,6.,z)
island=band*(.73+.20*smooth(-2.,34.,z))
for offset in [12.25,16.75]:
 island*=1.-.77*np.exp(-((z-offset)/.72)**2)*smooth(16.,29.,inner)
# Directional finishing loss through the long panel has a gently nonlinear center, not a noisy painted illumination decal.
center=.95-.12*((x-128.)/128.)**2
frost=core*(.10+.84*island);emit=core*island*center
# B is transmission fraction, NOT alpha coverage: satin field admits a wider but dimmer view of opaque objects.
through=transmit_base*(.82-.34*frost)
rgb=np.clip(np.rint(np.stack([emit,frost,through],2)*255),0,255).astype(np.uint8)
p=mats/'TX_URB_Etched_IvoryInfill_Mask.png';Image.fromarray(rgb).save(p,optimize=True)
nv,nt=coupon('infill_coupon_256x128x6',(256.,128.,6.0,8.,1.10))
# A formed architectural louver cross-section. Side edge is double-returned and has thickness, unlike a single opacity card.
# Single triangulated extrusion plus point tags. Seven blades are instanced, not seven assets.
def blade():
 # mm section in local XZ: return, inclined mid-web, rolled front lip approximated with 4 tangents; closed slate extrusion.
 outline=[(-5.5,-3.0),(-5.5,-1.2),(-4.3,-1.2),(-4.3,-1.62),(4.94,1.65),(5.37,2.13),(5.46,2.66),(5.15,3.13),(4.96,3.18),(4.89,2.72),(4.49,2.37),(-4.8,-.93),(-5.83,-.77),(-6.20,-1.01),(-6.20,-3.0)]
 # Reconcile outline fillet intersection with an independent simple polygon ear clip.
 def cross(u,v):return u[0]*v[1]-u[1]*v[0]
 xy=np.array(outline)
 if sum(cross(a,b) for a,b in zip(xy,np.roll(xy,-1,axis=0)))<0:xy=xy[::-1]
 N=len(xy);remain=list(range(N));caps=[]
 while len(remain)>3:
  for j in range(len(remain)):
   ai,bi,ci=remain[j-1],remain[j],remain[(j+1)%len(remain)];A,B,C=xy[[ai,bi,ci]]
   if cross(B-A,C-B)<=1e-9:continue
   if any(all(cross(q-p,xy[k]-p)>=-1e-10 for p,q in [(A,B),(B,C),(C,A)]) for k in remain if k not in (ai,bi,ci)):continue
   caps.append((ai,bi,ci));remain.pop(j);break
  else:raise Exception(('invalid or self-intersecting louver section',remain))
 caps.append(tuple(remain))
 a=np.array([(x/1000.,y/1000.,z/1000.) for y in [-83.,83.] for x,z in xy]);fs=[]
 for i,j,k in caps:fs.extend([(i,j,k),(k+N,j+N,i+N)])
 for i in range(N):
  j=(i+1)%N;fs.extend([(i,i+N,j+N),(i,j+N,j)])
 fs=np.array(fs);vf=a[fs];raw=np.cross(vf[:,1]-vf[:,0],vf[:,2]-vf[:,0]);ns=raw/np.linalg.norm(raw,axis=1)[:,None]
 vol=np.einsum('ij,ij->i',vf[:,0],np.cross(vf[:,1],vf[:,2])).sum()/6.;assert vol>0 and np.isfinite(ns).all()
 from collections import Counter
 edges=Counter();dr=Counter()
 for A,B,C in fs:
  for f,t in [(A,B),(B,C),(C,A)]:edges[tuple(sorted((int(f),int(t))))]+=1;dr[int(f),int(t)]+=1
 assert set(edges.values())=={2} and all(dr[t,f]==1 for f,t in dr)
 q=inspect/'folded_louver_witness.obj'
 with q.open('w') as f:
  f.write('# Original formed slat. Metric XY face; inspection-only opaque backing.\no FormedSlat\n')
  for row in a:f.write('v %.8f %.8f %.8f\n'%tuple(row))
  for i,n in enumerate(ns):
   f.write('vn %.8f %.8f %.8f\n'%tuple(n))
  for i,ff in enumerate(fs):f.write('f '+' '.join(f'{j+1}//{i+1}' for j in ff)+'\n')
 return {'path':str(q.relative_to(r)),'sha256':sh(q),'mesh_vertices':len(a),'triangles':len(fs),'closed':True,'signed_volume_m3':vol,'dimensions_m':np.ptp(a,axis=0).tolist()}
bl=blade()
info={'preset':'O-EMISSIVE_PRESET-003','original_scene_names':['frit ceramic surround','polished margin','bright continuous etched apron','paired polished masked reveals','folded nontransparent background witness'], 'single_material_chart_m':[.256,.128],'physical_coupon_m':[.256,.128,.006],'png':{'path':str(p.relative_to(r)),'sha256':sh(p),'px':[W,H],'linear_rgb8':True,'min':rgb.min((0,1)).tolist(),'max':rgb.max((0,1)).tolist(),'channel_means':rgb.mean((0,1)).tolist(),'all_zero_surround':int((rgb.max(2)==0).sum()),'transmissive_nonemissive':int(((rgb[:,:,0]==0)&(rgb[:,:,2]>0)).sum()),'frost_mask_gt_0p5':int((rgb[:,:,1]>128).sum())},'coupon':{'vertices':nv,'triangles':nt,'file_sha256':sh(inspect/'infill_coupon_256x128x6.obj')},'original_louver':bl,'seed':'none; all chart curves and solid sections independently authored, native original inspection artwork for project use'}
(ev/'build.json').write_text(json.dumps(info,indent=2)+'\n');print(json.dumps(info,indent=1))
