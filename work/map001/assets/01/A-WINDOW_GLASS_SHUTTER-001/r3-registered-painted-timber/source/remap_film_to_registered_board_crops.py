"""Source-only UV correction on original R2 physical film. No authored geometry changes."""
import json,hashlib,sys,math,re
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]
old,shared,out=map(lambda p:Path(p).resolve(),sys.argv[1:4])
assert not out.exists() or not any(out.glob('*.obj')), 'candidate geometry output already present'
out.mkdir(parents=True,exist_ok=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
j=json.loads((old/'geometry.json').read_text())
runtime=json.loads((shared/'conversion.json').read_text())
for q in runtime['roles']:assert sha(shared/q['runtime_filename'])==q['sha256']
color=np.asarray(Image.open(shared/'distressed_painted_planks_basecolor_sRGB_2k.png')).astype(np.int16);normal=np.asarray(Image.open(shared/'distressed_painted_planks_normalGL_2k.png')).astype(np.float64)
N=2048;tile=1.6;px=N/tile
# Actual broad vertical plank seam signal on unchanged registered normal X. Vertical joints are not shutter wear;
# select only interior source board strips and an 18px exclusion each side.
joint_signal=np.mean(np.abs(normal[:,:,0]-127.5),axis=0)
seams=[0]+[max(range(round(k*N/14)-14,round(k*N/14)+15),key=lambda i:joint_signal[i]) for k in range(1,14)]+[N]
assert seams==[0,147,297,440,586,731,879,1026,1175,1325,1471,1616,1762,1908,2048]
guard=18.0
warm=(color[:,:,0]-color[:,:,1]>=10)&(color[:,:,1]-color[:,:,2]>=5)
def read(tier):
 spec=j['roles'][tier];p=old/spec['file'];assert sha(p)==spec['sha256']
 v=[];f=[];vlines=[];fline=[]
 for line in p.read_text().splitlines():
  if line.startswith('v '):vlines.append(line);v.append(list(map(float,line.split()[1:4])))
  if line.startswith('f '):f.append([int(x.split('/')[0])-1 for x in line.split()[1:]]);fline.append(' '.join(x.split('/')[0] for x in line.split()[1:]))
 v=np.array(v);f=np.array(f);assert len(v)==spec['vertices'] and len(f)==spec['triangles']
 comps=[];vi=fi=0
 for c in spec['components']:
  count=c['vertices'];n=count//2
  vv=v[vi:vi+count];ff=f[fi:fi+c['triangles']]-vi
  assert np.min(ff)>=0 and np.max(ff)<count and count%2==0
  # First half rear, second half front; reconstruct original planar base with existing 0.02mm inward film seat.
  front_ids=ff[np.all(ff>=n,axis=1)];actual=vv[front_ids];raw_n=np.cross(actual[:,1]-actual[:,0],actual[:,2]-actual[:,0]).sum(axis=0);nrm=raw_n/np.linalg.norm(raw_n)
  assert np.max(np.abs(np.linalg.norm(vv[n:]-vv[:n],axis=1)-.00018))<2e-8
  base=vv[:n]+nrm*.00002
  member=c['name'].rsplit('_',2)[0]
  grain=np.array([0.,1.,0.]) if 'stile' in member else np.array([1.,0.,0.])
  # Existing two chipped slat bodies have genuinely angled near-only facets; preserve source.
  # Project grain tangent into each actual plane, preserving orthonormal metric.
  tangent=grain-(grain@nrm)*nrm;tangent/=np.linalg.norm(tangent)
  across=np.cross(tangent,nrm);across/=np.linalg.norm(across)
  # Front polygon true area from original triangles.
  front=ff[np.all(ff>=n,axis=1)]-n
  vec=base[front];area=float(np.linalg.norm(np.cross(vec[:,1]-vec[:,0],vec[:,2]-vec[:,0]),axis=1).sum()/2)
  comps.append({'member':member,'name':c['name'],'vi':vi,'fi':fi,'n':n,'nn':nrm,'g':grain,'tangent':tangent,'cross':across,'base':base,'vv':vv,'ff':ff,'area':area})
  vi+=count;fi+=c['triangles']
 assert vi==len(v) and fi==len(f)
 return {'path':p,'spec':spec,'v':v,'f':f,'vlines':vlines,'fline':fline,'comps':comps}
D={tier:read(tier) for tier in ['Near','Far']}
by=defaultdict(list)
for tier,d in D.items():
 for c in d['comps']:
  c['tier']=tier;by[c['member']].append(c)
assert len(by)==44 and all({c['tier'] for c in comps}=={'Near','Far'} for comps in by.values())
# Reference across grain from largest genuine Far plane per member. All Near planes retain actual metric tangent length.
# Adjacent bevel planes unwrapped from intersection with reference plane; for near-parallel original single plane
# the absolute world projection is stable across both tiers, so same real photo phase, not piece-local resets.
for member,cs in by.items():
 main=max((c for c in cs if c['tier']=='Far'),key=lambda c:c['area'])
 g=main['g'];n0=main['nn'];c0=main['cross'];d0=float(np.mean(main['base']@n0))
 allbase=np.concatenate([x['base'] for x in cs])
 l0=float(np.min(allbase@g));l1=float(np.max(allbase@g))
 for c in cs:
  n=c['nn'];cross=c['cross'];pts=c['base']
  d1=float(np.mean(pts@n))
  # section coordinates as two orthonormal axes crossM, nM, grain discarded.
  t=float(np.mean(pts@g))
  if abs(np.dot(n,n0))>.999999 and abs(n@g)<1e-6:
   ur=pts@c0
   vr=pts@g
  else:
   M=np.array([[n0@c0,n0@n0],[n@c0,n@n0]])
   c2,z2=np.linalg.solve(M,np.array([d0-t*(n0@g),d1-t*(n@g)]))
   q=c2*c0+z2*n0+t*g
   ur=c2+(pts-q)@cross
   vr=t+(pts-q)@c['tangent']
  c['ur']=ur
  c['vr']=vr
 vmin=min(float(np.min(c['vr'])) for c in cs);vmax=max(float(np.max(c['vr'])) for c in cs)
 for c in cs:c['vr']-=vmin
 umin=min(float(np.min(c['ur'])) for c in cs);umax=max(float(np.max(c['ur'])) for c in cs);center=(umin+umax)/2
 for c in cs:c['ur']-=center
 w=(umax-umin)*px;h=(vmax-vmin)*px
 assert h>0 and w>0 and w<109
 for c in cs:
  c['width_px']=w;c['height_px']=h
 by[member]={'comps':cs,'w':w,'h':h,'g':g.tolist(),'reference_normal':n0.tolist()}
# Each distinct physical member receives one nonoverlapping real donor board region in source metric.
# Four 1.34m stiles reserve four different tracks, short rails/slats use unique along-board positions.
stile_tracks={'leaf_0_stile0':2,'leaf_0_stile1':5,'leaf_1_stile0':12,'leaf_1_stile1':9}
unused=[b for b in range(14) if b not in stile_tracks.values()]
slots={(b,s) for b in unused for s in range(6)}
crops={}
def rect(member,b,ytop):
 a=by[member];cen=(seams[b]+seams[b+1])/2
 return (cen-a['w']/2,ytop,cen+a['w']/2,ytop+a['h'])
def score(r):
 x0,y0,x1,y1=r
 a=warm[max(0,int(math.ceil(y0))):min(N,int(math.floor(y1))),max(0,int(math.ceil(x0))):min(N,int(math.floor(x1)))]
 return float(np.mean(a))
def valid(r,b):
 x0,y0,x1,y1=r
 return x0>seams[b]+guard+1 and x1<seams[b+1]-guard-1 and y0>1 and y1<N-1
for m,b in stile_tracks.items():
 h=by[m]['h'];target=.08 if m.endswith('0') else .025
 opts=[(rect(m,b,y),y) for y in [42,103,164,225,286] if y+h<N-2]
 rs,y=min(opts,key=lambda q:(abs(score(q[0])-target),q[1]))
 assert valid(rs,b)
 crops[m]={'board':b,'slot':None,'rect_top_origin_px':list(rs),'source_warm_grain_proxy_fraction':score(rs),'weathering_target_proxy':target}
# A deterministic authored allocation, not random locations or generated scars. Lower rail/slats prefer visibly worn
# authentic source windows but adjacent louvres avoid the same donor board. Higher members progressively restrained.
targets=[.19,.075,.12,.05,.14,.035,.085,.06,.035,.055,.03,.068,.018,.04,.026,.043,.02,.014]
members=[]
for leaf in range(2):
 for rail in [0,1]:members.append((f'leaf_{leaf}_rail{rail}',.17 if rail==0 else .035,None))
for index in range(18):
 for leaf in range(2):
  m=f'leaf{leaf}_louvre{index}';prev=f'leaf{leaf}_louvre{index-1}' if index else None
  members.append((m,targets[index]*(1 if leaf==0 else .82),prev))
for m,target,prev in members:
 a=by[m];opts=[]
 for b,s in sorted(slots):
  top=19+s*335+(335-a['h'])/2
  rr=rect(m,b,top)
  if not valid(rr,b):continue
  sc=score(rr)
  # Avoid consecutive slats along same physical donor board and use moderate authentic source variation.
  penalty=1 if prev and prev in crops and crops[prev]['board']==b else 0
  opts.append((abs(sc-target)+penalty,b,s,rr,sc))
 _,b,s,rr,sc=min(opts,key=lambda x:(x[0],x[1],x[2]))
 slots.remove((b,s));crops[m]={'board':b,'slot':s,'rect_top_origin_px':list(rr),'source_warm_grain_proxy_fraction':sc,'weathering_target_proxy':target}
assert len(crops)==44
# Test strict crop separation and actual donor seam exclusion, extending every source envelope by one pixel for edge strips.
for a,aa in crops.items():
 u0,v0,u1,v1=aa['rect_top_origin_px'];b=aa['board']
 assert valid(aa['rect_top_origin_px'],b)
 for k,bb in crops.items():
  if a>=k:continue
  x0,y0,x1,y1=bb['rect_top_origin_px']
  assert u1+1<x0-1 or x1+1<u0-1 or v1+1<y0-1 or y1+1<v0-1,(a,k,aa,bb)
roles={};maxscale=0.;maxseam=0.;uv_area_min=1.;mapped_face_tri=0;all_tri=0
for tier,d in D.items():
 U=[]
 for c in d['comps']:
  crop=crops[c['member']];x0,y0,x1,y1=crop['rect_top_origin_px'];center=(x0+x1)/2;nn=c['n']
  uv=np.column_stack(((center+c['ur']*px)/N,1-(y1-c['vr']*px)/N))
  assert np.max(uv[:,0])<=x1/N+1e-9 and np.min(uv[:,0])>=x0/N-1e-9
  assert np.min(uv[:,1])>=1-y1/N-1e-9 and np.max(uv[:,1])<=1-y0/N+1e-9
  for lf in c['ff']:
   ids=lf%nn;q=uv[ids].copy()
   front=lf>=nn
   if not (front.all() or (~front).all()):
    # The two side triangles share exactly one physical boundary edge; unwrap 0.18mm film thickness
    # along an orthogonal chart direction, using source pixels immediately adjacent to the same piece.
    ii,jj=sorted(set(ids.tolist()));assert ii!=jj and len(set(ids.tolist()))==2
    if (ii==0 and jj==nn-1): ii,jj=jj,ii
    elif jj!=ii+1:raise ValueError(('non-boundary side',c['name'],lf))
    e=uv[jj]-uv[ii];e=e/np.linalg.norm(e);offset=np.array([-e[1],e[0]])*.00018/tile
    q[~front]+=offset
   else:
    # Check actual geometric side lengths against sampled source coordinates on every broad triangle.
    p=c['vv'][lf]
    for i,k in [(0,1),(1,2),(2,0)]:
     L=np.linalg.norm(p[i]-p[k]);uvL=np.linalg.norm(q[i]-q[k])*tile
     if L>1e-7:maxscale=max(maxscale,abs(uvL/L-1))
    mapped_face_tri+=1
   area=abs(float(np.linalg.det(np.array([q[1]-q[0],q[2]-q[0]]))))/2
   assert area>1e-13,(c['name'],area)
   uv_area_min=min(uv_area_min,area)
   xx=q[:,0]*N;yy=(1-q[:,1])*N;b=crop['board']
   margin=min(float(np.min(xx)-seams[b]),float(seams[b+1]-np.max(xx)))
   assert margin>guard and np.min(yy)>0 and np.max(yy)<N
   maxseam=max(maxseam,0)
   U.append(q);all_tri+=1
 assert len(U)==len(d['f'])
 U=np.asarray(U);uvs,idx=np.unique(np.round(U.reshape(-1,2),9),axis=0,return_inverse=True)
 p=out/f'SM_URB_AldwychRegisteredPaintFilm{tier}_001.obj'
 with p.open('w') as f:
  f.write('# Identical original R2 film vertices and triangle indices; only shared real photographed grain-aligned UVs changed.\n')
  for line in d['vlines']:f.write(line+'\n')
  for q in uvs:f.write('vt %.9f %.9f\n'%tuple(q))
  f.write('s off\n')
  for a,b in zip(d['f'],idx.reshape(-1,3)):f.write('f '+' '.join(f'{x+1}/{y+1}' for x,y in zip(a,b))+'\n')
 # Physical source vertices and ordered faces must match R2 exactly, down to original source printed precision.
 chk_v=[];chk_f=[]
 for l in p.read_text().splitlines():
  if l.startswith('v '):chk_v.append(l)
  if l.startswith('f '):chk_f.append(' '.join(x.split('/')[0] for x in l.split()[1:]))
 assert chk_v==d['vlines'] and chk_f==d['fline']
 roles[tier]={'file':p.name,'sha256':sha(p),'original_source_sha256':sha(d['path']),'vertices':len(d['v']),'triangles':len(d['f']),'source_position_text_sha256':hashlib.sha256(('\n'.join(chk_v)+'\n').encode()).hexdigest(),'source_ordered_face_index_sha256':hashlib.sha256(('\n'.join(chk_f)+'\n').encode()).hexdigest(),'source_positions_and_ordered_face_indices_exact':True,'components':d['spec']['components']}
assert maxscale<.001,(maxscale)
report={'scope':'Existing R2 physical film source exact positions/indices/peel/collision preserved; only UV to 44 distinct real photographed source board crops. No new geometry or stock.','original_geometry_sha256':sha(old/'geometry.json'),'source_conversion_receipt_sha256':sha(shared/'conversion.json'),'physical_source_tile_m':tile,'physical_texels_per_m':px,'actual_detected_donor_board_seam_columns':seams,'actual_seam_exclusion_px':guard,'warm_grain_proxy':'R-G>=10 and G-B>=5 in exact 2K sRGB source; selecting real existing crop, no physical material mask or synthetic wear','distinct_member_crop_count':44,'nonoverlapping_padded_crop_pairs':44*43//2,'maximum_true_broad_triangle_edge_metric_relative_error':maxscale,'minimum_actual_UV_triangle_area':uv_area_min,'broad_triangle_count':mapped_face_tri,'total_triangle_count':all_tri,'crops':crops,'roles':roles,'actual_peel_probes':j['actual_peel_probes'],'film_thickness_mm':j['film_thickness_mm'],'outer_projection_mm':j['outer_projection_mm'],'backside_overlap_mm':j['backside_overlap_mm']}
(out/'geometry.json').write_text(json.dumps(report,indent=2)+'\n')
print('Mapped',[(k,v['triangles']) for k,v in roles.items()],len(crops),'metric error',maxscale,'minimum area',uv_area_min)
