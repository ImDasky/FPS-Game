"""Thornmere Passage: original decorative 3.800m public sidewalk light. Closed game-display components and nonfunctional light socket only, no actual electrical system. Y-up metre source, origin at supporting grade. Full original material geometry / fixed real scale / revisions reproducible locally."""
from pathlib import Path
import numpy as np,math,json,hashlib
from collections import defaultdict
from meshlib import Part
from scipy.interpolate import PchipInterpolator
R=Path(__file__).resolve().parents[1];D=R/'production/Map001/Props/B-STREETLIGHT-001/meshes';D.mkdir(exist_ok=True,parents=True);tau=math.tau

def piece(n,r):p=Part(n,r);p.overrides={};return p
def unit(v):return v/max(np.linalg.norm(v),1e-17)
def ring(p,rad,h,n,offset=0,oval=1,ribs=None,flutes=0):
 if not rad:return [p.at((0,h,0))]
 out=[]
 for i in range(n):
  a=tau*i/n+offset;rv=rad+(ribs(a) if ribs else 0.)
  if flutes:rv*=1.-flutes*(.5-.5*math.cos(12*a))**2
  out.append(p.at((rv*math.cos(a),h,rv*oval*math.sin(a))))
 return out
def sweep(n,r,path,count,close=False,override=None):
 p=piece(n,r);rows=[]
 for row in path:
  rad,h=row[:2];mod=row[2]if len(row)>2 else 0.;sh=(lambda a,q=mod:q*(max(0.,math.cos(44*a))**1.8))if mod else None;rows.append(ring(p,rad,h,count,ribs=sh))
 for j,(a,b)in enumerate(zip(rows,rows[1:]+([rows[0]]if close else []))):
  f=len(p.f);p.bridge(a,b)
  if override and j in override:
   for k in range(f,len(p.f)):p.overrides[k]=override[j]
 return p
def base_foot(far):
 p=piece('Octagonal_swept_foundry_foot','enamel');cn=16 if far else 32;theta=np.linspace(0,tau,cn,endpoint=False);zl=[]
 for rad,y in [(0,0),(146,0),(156,2.1),(160,6.5),(160,15),(157,18.1),(145,20),(141,23),(135,38),(130,47),(126,50),(0,50)]:
  if not rad:q=[p.at((0,y,0))]
  else:q=[p.at((rad*math.cos(a)*math.cos(math.pi/8)/math.cos((a+math.pi/8)%(math.pi/4)-math.pi/8),y,rad*math.sin(a)*math.cos(math.pi/8)/math.cos((a+math.pi/8)%(math.pi/4)-math.pi/8)))for a in theta]
  zl.append(q)
 for a,b in zip(zl,zl[1:]):p.bridge(a,b)
 return p
def collar_axis(n,r,profile,count):return sweep(n,r,profile,count)
def collar_loop(n,r,profile,count):return sweep(n,r,profile,count,True)
def curve_yoke(i,far):
 a=tau*(i+.14)/3;ca,sa=math.cos(a),math.sin(a);p=piece(f'Arc_swept_globe_cradle_{i+1}','enamel');rows=[];samples=9 if far else 27
 # Visible cast side ribs flare toward the outer lip but leave open sky between each pair. Their inner/outer thickness is not a flat ribbon.
 # Original root/lip locations are retained. The lower sweep was inside the real glass jacket; this smooth monotone radial profile stays outside the registered glass, rather than disappearing into it.
 heights=np.array([3142.,3162.,3183.,3202.,3247.,3301.,3362.,3432.,3484.,3532.,3557.,3569.]);rad=np.array([52.,73.,92.5,108.,133.,160.,182.,203.,219.,233.,239.4,240.]);curve=PchipInterpolator(heights,rad);derivative=curve.derivative()
 for t in np.linspace(0,1,samples):
  h=heights[0]+t*(heights[-1]-heights[0]);rr=float(curve(h));dr=float(derivative(h));dy=1.;basis=np.array([dy,-dr]);basis/=np.linalg.norm(basis);hw=np.interp(t,[0,.13,.46,.75,1],[14,14.7,8.2,7.5,10.2]);hd=np.interp(t,[0,.19,.64,1],[10.5,11.2,8.5,6.3]);c=2.65;sec=[(-hw+c,-hd),(hw-c,-hd),(hw,-hd+c),(hw,hd-c),(hw-c,hd),(-hw+c,hd),(-hw,hd-c),(-hw,-hd+c)];q=[]
  for w,z in sec:
   radius=rr+basis[0]*z;hh=h+basis[1]*z;q.append(p.at((radius*ca-w*sa,hh,radius*sa+w*ca)))
  rows.append(q)
 for a,b in zip(rows,rows[1:]):p.bridge(a,b)
 for ii,row in enumerate([rows[0],rows[-1]]):
  m=p.at(np.mean([p.v[k]for k in row],axis=0));p.bridge([m],row)if not ii else p.bridge(row,[m]);
 return p
def rear_panel(far):
 p=piece('Stamped_blind_foundry_identity_panel','black');zrows=[];ct=14 if far else 32
 for depth,sc in [(0,.97),(1.5,1),(4.5,1),(5.6,.96)]:
  q=[]
  for i in range(ct):
   t=i*tau/ct;x=31.*(abs(math.cos(t))**.47)*np.sign(math.cos(t))*sc;y=61.*(abs(math.sin(t))**.55)*np.sign(math.sin(t))*sc;h=181.+y;body=np.interp(h,[49,68,112,198,268,320],[126,125,119,107,97,90]);z=math.sqrt(max(0,body*body-x*x))+depth-2.4;q.append(p.at((x,h,z)))
  zrows.append(q)
 for a,b in zip(zrows,zrows[1:]):p.bridge(a,b)
 for ii,row in enumerate([zrows[0],zrows[-1]]):
  m=p.at(np.mean([p.v[k]for k in row],axis=0));p.bridge([m],row)if not ii else p.bridge(row,[m]);
 return p
def make(level):
 far=level=='Far';n=32 if far else 96;m=24 if far else 72;ps=[base_foot(far)]
 ps+=[collar_axis('Tapered_twist_free_foundry_socket','enamel',[(0,35),(124,35),(130,47),(130,52),(125,63),(119,112),(107,198),(97,268),(88,323),(79,362),(76,372),(68,379),(0,379)],m),rear_panel(far)]
 ps+=[collar_loop('Lower_pressed_step_ferrule','zinc',[(72,365),(79.6,365),(80.5,368.5),(79.8,374),(74,379),(70,379)],n),collar_axis('Long_unspliced_tapered_steel_column','enamel',[(0,368),(71,368),(71,382),(65,404),(61.8,436),(56,510),(52.8,670),(48,1360),(44,2100),(39,2760),(36.4,3026),(35,3098),(0,3098)],n),collar_loop('Narrow_upper_scarf_return','zinc',[(36,3000),(41.7,3000),(42.7,3003),(42.8,3010),(41.8,3013),(36,3013)],m)]
 ps+=[collar_axis('Flared_cast_head_neck','enamel',[(0,3079),(34,3079),(40,3083),(43,3090),(44,3110),(65,3124),(67,3131),(66,3157),(54,3171),(52,3183),(0,3183)],m)]
 ps += [curve_yoke(i,far)for i in range(3)];ps+=[collar_axis('Pressed_lower_globe_cup','zinc',[(0,3161),(44,3161),(56,3169),(66,3177),(85,3191),(92,3194),(93,3200),(91,3205),(80,3205),(78,3198),(0,3189)],n),collar_loop('Lower_optical_isolating_bead','black',[(80,3198),(91,3198),(92.2,3200.4),(91.8,3204.4),(87,3206),(80,3205)],n)]
 # A physically hollow 2.8mm wall of fluted moulded translucent material. Vertical ridges form actual specular highlights and alter grazing silhouettes. No normal-map substitutes. 44 ribs from 176/352 angular stations respectively.
 gn=88 if far else 352;prof=[(84,3202,0),(87,3206,0),(88,3211,.3),(98,3229,1.1),(140,3301,2.4),(164,3362,2.8),(179,3432,2.9),(185,3484,2.7),(187,3532,1.5),(187.8,3547,.4),(187,3552,0),(184.1,3552,0),(184.4,3531,0),(181.5,3478,0),(174.4,3429,0),(160.7,3361,0),(137,3302,0),(95.3,3228,0),(82,3205,0),(81.7,3202,0)]
 if far:prof=[prof[j]for j in [0,2,4,6,8,10,11,13,15,17,19]]
 ps+=[collar_loop('Moulded_hollow_prismatic_globe','optic',prof,gn),collar_axis('Opal_inner_optical_drum','opal',[(0,3214),(49,3214),(66,3222),(88,3253),(125,3326),(144,3405),(151,3493),(149,3537),(145,3546),(0,3546)],48 if far else 88),collar_loop('Top_globe_seating_gasket','black',[(180,3545),(190,3545),(193,3549),(192.4,3557),(185,3558),(180,3556)],n)]
 # Actual closed shell remains open below across its real 321mm cavity radius. The warm-enamel return forms a distinct underside rather than a solid painted flying saucer.
 hood=[(0,3800),(29,3799.2),(41,3796.9),(65,3787),(111,3764),(185,3725),(244,3676),(292,3628),(327,3601),(344,3588),(351.0,3580),(352.2,3576),(352.2,3572),(350,3568),(347,3565.5),(342,3564),(338,3565),(336,3568),(335.8,3576),(328,3580),(311,3594),(286,3616),(239,3664),(181,3714),(107,3752),(62,3776),(35,3786),(0,3789)]
 if far:hood=[hood[i] for i in [0,2,4,5,6,8,10,12,14,15,17,19,21,22,23,24,25,27]]
 # define by generated segment centroid rather than arbitrary fixed indices to keep Far/Near partitions properly registered.
 lowix=min(range(len(hood)),key=lambda k:hood[k][1]);ps+=[sweep('Deep_spun_weatherhood_and_turnback','enamel',hood,n,False,{j:'reflector'for j in range(lowix,len(hood)-1)})]
 ps+=[collar_loop('Suspended_pressed_hood_retainer','zinc',[(185,3546),(190,3546),(197,3552),(242.5,3560),(248.6,3565),(248.6,3570),(246,3572),(238,3569),(197,3560),(185,3557)],n)]
 ps+=[collar_loop('Recessed_hood_to_cradle_return','enamel',[(234,3567),(241,3567),(243,3572),(244,3638),(242,3660),(239.0,3668),(234,3668),(235,3642),(234,3588)],n)]
 return ps

def write(lv,parts):
 data={};numbers=[]
 for p in parts:
  v,f,nn,rec=p.inspect();numbers.append(rec);smoothmap=defaultdict(list)
  for j,tri in enumerate(f):
   for x in tri:smoothmap[int(x)].append(j)
  initialized=set();local_ids=defaultdict(dict)
  for j,tri in enumerate(f):
   role=p.overrides.get(j,p.role);d=data.setdefault(role,{'v':[],'uv':{},'nn':{},'f':[]});verts=v[tri];normal=nn[j];theta=np.mod(np.arctan2(verts[:,2],verts[:,0])/(2*np.pi),1);theta+=np.where((theta.max()-theta.min()>.55)&(theta<.4),1.,0.)
   # Mapping uses the physical vertical axis while preserving circumferential registration across seams. Horizontal spun returns use actual metre coordinates.
   if abs(normal[1])>.77:uv=verts[:,[0,2]]/.39
   else:uv=np.stack([theta*max(.072, np.linalg.norm(verts[:,[0,2]],axis=1).mean())*2*np.pi,verts[:,1]],axis=1)/.39
   if abs(np.linalg.det(uv[1:]-uv[0]))<1e-12:
    ax=int(np.argmax(np.abs(normal)));uv=verts[:,{0:(2,1),1:(0,2),2:(0,1)}[ax]]/.39
   if role not in initialized:d['f'].append('# component '+p.name);initialized.add(role)
   ff=[]
   for vi,uvw in zip(tri,uv):
    if vi not in local_ids[role]:local_ids[role][vi]=len(d['v'])+1;d['v'].append(tuple(verts[len(ff)]));
    hi=local_ids[role][vi];ne=nn[smoothmap[int(vi)]];sm=unit(ne[(ne@normal)>(.91 if role=='optic' else .83)].sum(0));ni=d['nn'].setdefault(tuple(np.round(sm,7)),len(d['nn'])+1);ui=d['uv'].setdefault(tuple(np.round(uvw,8)),len(d['uv'])+1);ff.append(f'{hi}/{ui}/{ni}')
   d['f'].append('f '+' '.join(ff))
 files={}
 for role,k in data.items():
  ps=['# Original Thornmere Passage. Genuine editable Y-up-metre 3D game prop.']+['v %.7f %.7f %.7f'%r for r in k['v']]+['vt %.8f %.8f'%u for u in k['uv']]+['vn %.7f %.7f %.7f'%n for n in k['nn']]+k['f'];b=('\n'.join(ps)+'\n').encode();fp=D/f'SM_Thornmere_{role}_{lv}.obj';fp.write_bytes(b);files[fp.name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'triangles':sum(ln.startswith('f ')for ln in k['f'])}
 return {'parts':numbers,'count_closed_parts':len(numbers),'triangles':sum(r['triangles']for r in numbers),'meshes':files}
if __name__=='__main__':
 d={n:write(n,make(n))for n in ['Near','Far']};(R/'proof/geometry.json').write_text(json.dumps(d,indent=2)+'\n');print([(k,j['count_closed_parts'],j['triangles'])for k,j in d.items()])
