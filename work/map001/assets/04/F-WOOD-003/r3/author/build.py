"""Original F-WOOD-003. Continuous warped wooden offcut with an irregular torn end.
Metre-native, +Y up. Geometry samples licensed donor height; no random noise.
Use Blender/OBJ or Python source to edit. No gameplay body or dynamic simulation.
"""
import math,json,hashlib,sys
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.interpolate import PchipInterpolator
from scipy.spatial import ConvexHull
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1];D=Path(sys.argv[1]) if len(sys.argv)>1 else P/'donors';OUT=Path(sys.argv[2]) if len(sys.argv)>2 else P
A=OUT/'production';(A/'meshes').mkdir(parents=True,exist_ok=True);(A/'maps').mkdir(exist_ok=True);(OUT/'proof').mkdir(exist_ok=True)
PIN={'Color':'bd68ea79908d3c5d96fe6c2fb11d74aec5dd12b82051e1f33a2bfb8a07e923c2','NormalGL':'d9213b2897c705dc3a9d754efe76a248721286e7663497563ea3cdcdb2e1dad9','Roughness':'eb7eda8a72254bec750a355e4d06f1605eddc7bd6806c006d29f3a2a7799d555'}
files={c:D/f'Wood092_1K-PNG_{c}.png' for c in ['Color','NormalGL','Roughness','Displacement']}
for c,v in PIN.items():assert hashlib.sha256(files[c].read_bytes()).hexdigest()==v
# Actual source stocks: broad face, reverse face, long fibre edges, the narrow torn tips.
# Crop atlas uses nearest exact 8-bit color/roughness pixels, normals reduced from the original
# 16-bit source by Pillow RGB decoding. Fracture slots use restrained documented tint and normal attenuation.
slots={'face':(8,8,164,385),'reverse':(183,8,164,385),'fibre_a':(360,8,31,385),'fibre_b':(404,8,31,385),
       'end_a':(16,403,132,27),'end_b':(168,403,132,27)}
crop={'face':(496,368),'reverse':(316,214),'fibre_a':(653,368),'fibre_b':(483,368),'end_a':(677,393),'end_b':(802,427)}
# 0.8m donor field -> 1,280px/m. Each broad atlas crop carries 0.300m long and .128m cross.
for typ in ['Color','Roughness','NormalGL']:
 im=np.asarray(Image.open(files[typ]).convert('RGB'));atlas=np.empty((512,512,3),np.uint8);atlas[:]=[128,128,255]if typ=='NormalGL' else [128]*3
 for k,(x,y,w,h) in slots.items():
  X,Y=crop[k];a=im[Y:Y+h,X:X+w].copy()
  if k.startswith(('fibre','end')) and typ=='Color':
   f=.91 if k.startswith('fibre') else .70
   a=np.clip(np.round(a*f+np.array([34,30,23])*(1-f)),0,255).astype(np.uint8)
  if k.startswith(('fibre','end')) and typ=='Roughness':a=np.maximum(a,179).astype(np.uint8)
  if k.startswith('end') and typ=='NormalGL':
   # A gentle non-directional average: end textures are an authored scan-sampled approximation,
   # not falsely described as photographic endgrain. Tiny real fractures supply shape.
   a=np.clip(np.round(a*.24+np.array([128,128,255])*.76),0,255).astype(np.uint8)
  atlas[y-4:y+h+4,x-4:x+w+4]=np.pad(a,((4,4),(4,4),(0,0)),mode='edge')
 Image.fromarray(atlas).save(A/'maps'/f'Avenwood_{typ}.png',optimize=True)
H=np.asarray(Image.open(files['Displacement']),np.float64)/65535
def G(t,c,w):
 return np.exp(-((t-c)/w)**2)
def edge_profile():
 # Fibrous tearing leaves several stepped but short and blunt breaks across the width.
 vv=[0,.05,.091,.146,.178,.218,.242,.264,.293,.347,.382,.406,.441,.467,.493,.55,.626,.69,.731,.765,.781,.84,.91,1.]
 xx=[.914,.924,.935,.941,.952,.962,.930,.886,.885,.893,.909,.942,.955,.961,.956,.952,.959,.970,.964,.944,.932,.938,.941,.947]
 return PchipInterpolator(vv,xx)
edge_right=edge_profile()
def pos(s,v,upper,detail=True):
 # The base is a snapped small die-cut/sawn end; one end shows a short across-width run of fracture.
 a=(-.001+.0025*np.sin(v*math.pi*.77))+.006*G(v,.86,.084)
 x=-.124+.265*(a+(edge_right(v)-a)*s)
 p=(x+.124)/.265
 wL=-.048+.006*G(p,.25,.17)+.003*G(p,.82,.21)+.007*G(p,.68,.032)
 wR=.047-.004*G(p,.46,.20)-.007*G(p,.81,.055)-.003*G(p,.22,.032)
 z=wL*(1-v)+wR*v
 u=(z+.066)/.128; q=(x+.134)/.300
 def hsample():
  fu=(496+np.clip(u,.002,.998)*164);fy=(368+(1-np.clip(q,.002,.998))*385)
  return float(map_coordinates(H,[[fy],[fu]],order=1,mode='nearest')[0])
 # Longitudinal springback and cross-grain cupping of a weathered 7mm offcut.
 p=(x+.124)/.265
 warp=.012*(1-p)**5+.039*np.clip((p-.49)/.51,0,1)**2.25
 warp+=(.0026*(2*v-1)**2+.002*(v-.48)*(s-.30))*(.60+.40*np.cos(math.pi*s)**2)
 # Local splitting loss runs along grain into the break, not across the broad face.
 taper=1.-.59*np.clip((s-.64)/.36,0.,1.)**1.55
 tear=0.0019*G(v,.267,.023)*np.clip((s-.79)/.21,0,1)**1.4
 groove=(.0014*G(v,.27+.022*(1-s),.017)*G(s,.92,.15)+.00065*G(v,.765-.04*(1-s),.013)*G(s,.96,.075))
 lifted=(.00080*G(v,.245+.01*(1-s),.014)+.00055*G(v,.48-.018*(1-s),.022)+.00046*G(v,.783,.018))*G(s,.97,.08)
 fade=1-.32*G(v,.03,.038)-.30*G(v,.97,.04)
 gauge=.0077*taper*fade
 y=warp+(gauge if upper else 0.)
 if upper:
  y+=.0038*(hsample()-.655) if detail else 0.
  y+=lifted-groove-tear
 # Broken terminal face shears away through the thickness, with three compressed fiber exits.
 local=np.clip((s-.90)/.10,0,1)**2
 retreat=(.0028*G(v,.87,.14)+.0021*G(v,.60,.12)+.0015*G(v,.085,.08)+.00045)*local
 if not upper:x-=retreat
 else:y-=.00075*G(v,.90,.10)*local+.00032*G(v,.61,.07)*local
 return np.array([x,y,z])
# preserve outline stations across both authored LODs; more dense sampling catches scanned height.
u0=[0,.05,.091,.146,.178,.218,.242,.264,.293,.347,.382,.406,.441,.467,.493,.55,.626,.69,.731,.765,.781,.84,.91,1.]
def stations(n,special):return sorted(set(np.linspace(0,1,n).round(7).tolist()+special))
def uvface(slot,s,t):
 x,y,w,h=slots[slot]
 return [(x+.5+t*(w-1))/512,1-(y+.5+(1-s)*(h-1))/512]
def build(tier):
 ss=stations(46 if tier=='Near'else 32,[.22,.648,.68,.81,.86,.93]);vv=stations(24 if tier=='Near'else 12,u0)
 # Face UVs remain metre-based across actual uneven edges; sides use continuous longitudinal grain.
 n,m=len(ss),len(vv); V=[];F=[];UV=[];roles=[]
 for b in [False,True]:
  for s in ss:
   for v in vv:V.append(pos(s,v,b))
 def tri(i,j,k,uvs,role):
  F.append((i,j,k));UV.append(uvs);roles.append(role)
 def quad(inds,uvs,role,reverse=False):
  for ids in [(0,1,2),(0,2,3)]:
   if reverse:ids=ids[::-1]
   tri(*(inds[i] for i in ids),[uvs[i]for i in ids],role)
 def faceuv(i,role):
  x,_,z=V[i];return uvface(role,np.clip((x+.134)/.300,0,1),np.clip((z+.066)/.128,0,1))
 for b in [0,n*m]:
  slot='face'if b else 'reverse'
  for i in range(n-1):
   for j in range(m-1):
    ix=[b+i*m+j,b+(i+1)*m+j,b+(i+1)*m+j+1,b+i*m+j+1]
    quad(ix,[faceuv(k,slot)for k in ix],slot,reverse=bool(b))
 rims=[[(i*m,ss[i])for i in range(n)],[(i*m+m-1,ss[i])for i in range(n)],[(j,vv[j])for j in range(m)],[((n-1)*m+j,vv[j])for j in range(m)]]
 for k,rim in enumerate(rims):
  slot=['fibre_a','fibre_b','end_a','end_b'][k]
  if k==3:
   mid={};wm={}
   for i,vv0 in rim:
    if vv0==0 or vv0==1:continue
    blend=.38+.23*G(vv0,.80,.13)-.11*G(vv0,.31,.14)
    q=(1-blend)*V[i]+blend*V[i+n*m]
    q[0]+=.0010*G(vv0,.716,.036)-.0009*G(vv0,.925,.033)-.00045*G(vv0,.48,.05)+.00054*G(vv0,.12,.04)
    mid[i]=len(V);V.append(q);wm[i]=blend
   for (i,s),(j,t) in zip(rim,rim[1:]):
    # Triangle fan at each end; internal ring is connected to both layer edges.
    if i not in mid:
     q=[i,j,mid[j],j+n*m,i+n*m];uvs=[uvface(slot,0,s),uvface(slot,0,t),uvface(slot,wm[j],t),uvface(slot,1,t),uvface(slot,1,s)]
     for a,b,c in [(0,1,2),(0,2,4),(2,3,4)]:tri(q[c],q[b],q[a],[uvs[c],uvs[b],uvs[a]],slot)
    elif j not in mid:
     q=[i,j,j+n*m,i+n*m,mid[i]];uvs=[uvface(slot,0,s),uvface(slot,0,t),uvface(slot,1,t),uvface(slot,1,s),uvface(slot,wm[i],s)]
     for a,b,c in [(0,1,4),(1,2,4),(2,3,4)]:tri(q[c],q[b],q[a],[uvs[c],uvs[b],uvs[a]],slot)
    else:
     quad([i,j,mid[j],mid[i]],[uvface(slot,0,s),uvface(slot,0,t),uvface(slot,wm[j],t),uvface(slot,wm[i],s)],slot,reverse=True)
     quad([mid[i],mid[j],j+n*m,i+n*m],[uvface(slot,wm[i],s),uvface(slot,wm[j],t),uvface(slot,1,t),uvface(slot,1,s)],slot,reverse=True)
   continue
  for (i,s),(j,t) in zip(rim,rim[1:]):
   if k<2:uvs=[uvface(slot,s,0.),uvface(slot,t,0.),uvface(slot,t,1.),uvface(slot,s,1.)]
   else:uvs=[uvface(slot,0.,s),uvface(slot,0.,t),uvface(slot,1.,t),uvface(slot,1.,s)]
   quad([i,j,j+n*m,i+n*m],uvs,slot,reverse=k in [0,3])
 v=np.array(V);f=np.array(F);uv=np.array(UV)
 # Down/up surface normals, orientation audit and positive signed volume.
 a,b,c=v[f].transpose((1,0,2));volume=np.einsum('ij,ij->i',a,np.cross(b,c)).sum()/6
 if volume<0:f=f[:,::-1];uv=uv[:,::-1]
 return v,f,uv,roles
def mass(v,f):
 a,b,c=v[f].transpose((1,0,2));w=np.einsum('ij,ij->i',a,np.cross(b,c));return ((a+b+c)*w[:,None]).sum(axis=0)/(4*w.sum())
def seat(v,f):
 h=ConvexHull(v);cm=mass(v,f);good=[]
 for ind,eq in zip(h.simplices,h.equations):
  normal=eq[:3];cos=-normal[1]
  if cos<.8:continue
  projected=cm-(normal@cm+eq[3])*normal
  a,b,c=v[ind];uv,_,_,_=np.linalg.lstsq(np.stack((b-a,c-a),axis=1),projected-a,rcond=None);bar=[1-uv.sum(),*uv]
  if min(bar)<-1e-8:continue
  t=(projected-a);edges=[np.linalg.norm(np.cross(v[ind[(i+1)%3]]-v[ind[i]],projected-v[ind[i]]))/np.linalg.norm(v[ind[(i+1)%3]]-v[ind[i]])for i in range(3)]
  good.append((cos+min(edges)*5,normal,min(edges)))
 if not good:raise RuntimeError('no stable support')
 _,normal,margin=max(good,key=lambda z:z[0]);down=np.array([0.,-1.,0]);axis=np.cross(normal,down);angle=np.arccos(np.dot(normal,down));rot=Rotation.from_rotvec(axis/np.linalg.norm(axis)*angle).as_matrix()
 return rot,margin
N=build('Near');F=build('Far');rot,support=seat(N[0],N[1]);report={'asset_id':'F-WOOD-003','metres':True,'up':'+Y','reference':'+X grain, drop-in inert ground dressing; no body','exact_donor':{k:{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size} for k,p in files.items()},'source':'ambientCG Wood092 Surface Photogrammetry CC0; https://ambientcg.com/view?id=Wood092; 0.8m nominal field. Atlas registration as documented; narrow fracture tint is authored scan-sampled approximation, not photographed endgrain.','atlas_slots':slots,'atlas_source_pixels':crop,'support_margin_mm':support*1000}
for tier,data in [('Near',N),('Far',F)]:
 v,f,uv,roles=data;v=v@rot.T;v[:,1]-=min(v[:,1])
 center=mass(v,f)
 # Vertex normals averaged separately per physical surface-role. This leaves the real fractured edge defined.
 sums=defaultdict(lambda:np.zeros(3));raw=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 for face,n,r in zip(f,raw,roles):
  for i in face:sums[(int(i),r)]+=n
 keys=sorted(sums);ni={k:i+1 for i,k in enumerate(keys)}
 p=A/'meshes'/f'SM_Avenwood_{tier}.obj'
 with p.open('w')as fp:
  fp.write('# F-WOOD-003 original editable positive-volume metre-native OBJ\n'+'o Avenwood_'+tier+'\n')
  for row in v:fp.write('v %.8f %.8f %.8f\n'%tuple(row))
  uv_keys=sorted(set(tuple(row)for row in uv.reshape(-1,2)));uv_idx={k:i+1 for i,k in enumerate(uv_keys)}
  for row in uv_keys:fp.write('vt %.8f %.8f\n'%tuple(row))
  for k in keys:
   an=sums[k]/np.linalg.norm(sums[k]);fp.write('vn %.8f %.8f %.8f\n'%tuple(an))
  for fi,(face,r) in enumerate(zip(f,roles)):fp.write('f '+' '.join(f'{j+1}/{uv_idx[tuple(uv[fi,k])]}/{ni[int(j),r]}' for k,j in enumerate(face))+'\n')
 ec=defaultdict(list)
 for face in f:
  for a,b in zip(face,np.roll(face,-1)):ec[tuple(sorted((a,b)))].append((a,b))
 errs=sum(len(e)!=2 or e[0]!=(e[1][1],e[1][0]) for e in ec.values())
 # Strict UV area, signed volume, contact support.
 du=np.cross(np.pad(uv[:,1]-uv[:,0],((0,0),(0,1))),np.pad(uv[:,2]-uv[:,0],((0,0),(0,1))))[:,2]
 vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 assert errs==0 and min(np.linalg.norm(raw,axis=1))>1e-12 and min(abs(du))>1e-12 and vol>0, (tier,errs,min(abs(du)),vol)
 contact=v[v[:,1]<.00016][:,[0,2]];h=ConvexHull(contact);margin=-np.max(h.equations[:,:2]@center[[0,2]]+h.equations[:,2])
 report[tier]={'vertices':len(v),'triangles':len(f),'dimensions_mm':(np.ptp(v,axis=0)*1000).tolist(),'volume_cm3':vol*1e6,'minimum_contact_hull_margin_mm':margin*1000,'contact_stations':len(contact),'edge_errors':errs,'minimum_triangle_area_mm2':min(np.linalg.norm(raw,axis=1))*.5e6,'minimum_uv_area':min(abs(du))*.5,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
(OUT/'proof/form-metrics.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
