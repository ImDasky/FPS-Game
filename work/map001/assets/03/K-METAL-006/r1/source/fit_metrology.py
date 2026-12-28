"""Independently slice actual serialized triangles at 20 non-event elevations; trace pocket versus head along 240 directions at each mount. No assumed screw shape in tolerance test."""
import pathlib,json,math,numpy as np
r=pathlib.Path(__file__).resolve().parents[1];P=r/'production'
def load(name):
 v=[];f=[]
 for l in (P/name).read_text().splitlines():
  if l.startswith('v '):v.append(list(map(float,l.split()[1:4])))
  if l.startswith('f '):f.append([int(a.split('/')[0])-1 for a in l.split()[1:]])
 return (np.array(v)*1000)[np.array(f)]
def cut(f,z):
 T=f[(f[:,:,2].min(1)<z)&(f[:,:,2].max(1)>z)];res=[]
 for tr in T:
  seg=[]
  for a,b in zip(tr,np.roll(tr,1,axis=0)):
   if (a[2]<z)!=(b[2]<z):seg.append(a[:2]+(b[:2]-a[:2])*(z-a[2])/(b[2]-a[2]))
  if len(seg)==2:res.append(seg)
 return np.array(res)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
ang=((np.arange(240)+.1993)/240*2*np.pi);ds=np.column_stack([np.cos(ang),np.sin(ang)])[:,None,:]
def ray(seg,ctr,mode):
 s=seg-ctr;s=s[np.max(np.linalg.norm(s,axis=2),axis=1)<4]
 a=s[None,:,0,:];e=(s[:,1]-s[:,0])[None,:,:];d=cross(ds,e)
 with np.errstate(divide='ignore',invalid='ignore'):
  radius=cross(a,e)/d;along=cross(a,ds)/d
 b=(radius>=0)&(abs(d)>.00000001)&(along>=-.000001)&(along<1.000001)
 if mode=='inside':return np.where(b,radius,np.inf).min(1)
 ok=np.any(b,axis=1)
 vals=np.where(b,radius,-np.inf).max(1);return ok,vals
zs=[.129,.170,.199,.255,.513,.691,.739,.779,.841,.978,1.171,1.211,1.467,1.682,1.861,1.939,1.961,2.051,2.218,2.337,2.371,2.392,2.401,2.417,2.429,2.437,2.445]
results={}
for tier in ('Near','Far'):
 body=load('SM_URB_Beryl_Escutcheon_'+tier+'.obj');heads=load('SM_URB_Beryl_Heads_'+tier+'.obj')
 clear=[];neg=[];nocap=[];min_clear=None;min_pos=None
 for z in zs:
  B=cut(body,z);H=cut(heads,z)
  for x in [-25,25]:
   for y in [-75,75]:
    ctr=np.array([x,y]);b=ray(B,ctr,'inside');ok,h=ray(H,ctr,'outside');assert np.isfinite(b).all()
    gap=b[ok]-h[ok];clear.extend(gap);neg.extend(gap-.18);nocap.append((~ok).sum())
    if min_clear is None or gap.min()<min_clear:min_clear=float(gap.min());min_pos=[x,y,z,float(ang[np.nonzero(ok)[0][np.argmin(gap)]]*180/np.pi)]
 clear=np.array(clear);neg=np.array(neg)
 assert np.min(clear)>.012 and (neg<0).sum()>15000
 results[tier]={'ray_azimuths':len(ang),'section_elevations_mm':zs,'mount_centers':4,'measured_material_sections':len(clear),'azimuth_sections_empty_because_of_open_slots':int(sum(nocap)),'intersected_body_rejections':int((clear<0).sum()),'min_lateral_gap_mm':float(clear.min()),'median_lateral_gap_mm':float(np.median(clear)),'minimum_station_x_y_z_mm_angle_deg':min_pos,'deliberately_expanded_head_0_18mm_collision_observations':int((neg<0).sum()),'largest_deliberate_crossing_mm':float(-neg.min())}
print(json.dumps(results,indent=1));(r/'evidence/triangle-sliced-contact.json').write_text(json.dumps({'asset':'K-METAL-006 decorative fixture, actual source cross-sections, not a mechanical hardware specification','host':'Body and four head triangle meshes directly parsed for every tier, no profile or recipe loaded. Selected finite section/angle observations only.','results':results},indent=2)+'\n')
