"""Ostra courtyard earthenware basin. Original authored ceramic forms, not a traced commercial planter.
Profiles and angular bands are design values in mm. Godot +Y up, origin at the foot of actual saucer."""
from pathlib import Path
import numpy as np,math,json,hashlib
from collections import defaultdict
R=Path(__file__).resolve().parents[1];D=R/'production/Map001/Props/B-PLANTER-003/meshes';D.mkdir(exist_ok=True,parents=True)
# Profile is a full oriented, closed loop around an open central drain passage: undersole -> outer skin -> rolled lip -> inner body -> bore.
pot=[(10.4,26),(26,26.45),(62,24.1),(86.5,21.7),(89.65,18),(90.8,12.22),(92.0,11.0),(98.1,11.0),(99.35,12.25),(100.2,17.7),
 (104.2,22.8),(109.6,28.6),(116.6,38.2),(119.9,43.1),(121.8,47.5),(124.4,54.2),(132.8,81.5),(141.5,118.3),(152.3,160.4),(162.8,197.4),
 (169.9,220.3),(173.2,234.2),(173.9,246.0),(172.45,253.6),(169.95,258.8),(169.30,263.4),(170.05,266.2),(173.2,267.2),(176.4,269.3),
 (178.25,272.4),(178.7,276.1),(178.25,279.2),(176.6,282.0),(174.5,283.55),(171.9,284.25),(169.0,283.8),(166.7,282.7),(165.0,280.6),
 (163.95,278.1),(163.85,274),(164.55,268),(162.55,259.3),(164.7,247.8),(164.6,235.5),(162.1,222),(154.1,198),(144.2,163.3),(133.2,120),
 (123.9,84.4),(116.6,59.3),(110.2,47.4),(101.2,39.3),(89,35.3),(68,33.4),(46,33.0),(24,34.2),(13.8,34.1),(11.05,33.3),(9.4,31.6),(9.15,28.4)]
# Saucer is a conventional bowl without a drain. Solid positive-radius section except for two unique center-fan poles.
sau=[(0,4.5),(49,4.7),(82,4.1),(100.4,3.4),(107.5,2.25),(110.4,.0),(121.8,0),(124.2,1.9),(125.2,3.3),(132.6,4.15),(140.9,5.65),
 (148.3,8.65),(154.65,14.1),(158.3,20.25),(159.7,24.6),(159.65,27.25),(158.8,29.55),(157.15,31.1),(154.95,31.6),(152.85,31.0),(151.25,29.2),
 (150.65,26.9),(147.65,20.9),(143.75,17.15),(138.5,14.6),(129.5,12.5),(114.7,11.0),(104,11.0),(85.8,11.0),(60.2,11.75),(31,12.2),(0,12.4)]
def radius(R0,Y,t,s):
 # Soft asymmetry from hand finishing / firing. Ring and foot receiving faces still at exact flat Y.
 fade= min(1,max(0,(Y-(15 if s=='pot' else 3))/70))
 amp=(.57 if s=='pot' else .21)*fade*(R0/160)**1.1
 return R0+amp*(math.cos(2*t+.26)+.40*math.cos(3*t+.9)+.16*math.sin(5*t))
def vert(r,y,t,s):
 rr=radius(r,y,t,s);wav=0.
 if s=='pot':
  # Only cloth-rounded lip has ~0.62mm hand-thrown height drift. No noise on bearing or bore.
  f=min(1,max(0,(y-240)/36));wav=f*(.40*math.sin(t+.12)+.15*math.sin(3*t-.43)+.08*math.cos(6*t))
 else:
  f=min(1,max(0,(y-17)/11));wav=f*(.11*math.cos(2*t+.81)+.035*math.sin(4*t))
 return np.array([rr*math.cos(t),y+wav,rr*math.sin(t)])*.001
def semantic(s,i):
 if s=='pot':
  if i<=10 or i>=55:return 3 # lower ceramic and drain
  if i<=37:return 0 # original exterior glaze / soft thrown collar
  return 1         # inner wash
 return 2 if i>=11 and i<=25 else 3
def angularuv(role,t,h,r,theta):
 # Each horizontal atlas lane has its own longitudinal position. Height/radial placement
 # separates dry foot, original inner wash, smaller saucer glazing and original outside field.
 if role==0:v=(h-25.)/260
 elif role==1:v=(h-34.)/251
 elif role==2:v=(h-6.)/26
 else:v=(.71*r/180+.29*h/60)
 return (.016+.968*t,(role+.04+.92*np.clip(v,0,1))/4.)
def keep(s,far):
 if not far:return list(range(len(pot if s=='pot'else sau)))
 if s=='pot':return [0,2,3,4,5,6,7,8,9,11,13,15,17,19,21,22,24,25,26,27,28,30,31,32,34,35,37,39,41,42,43,45,47,49,50,51,52,54,55,56,57,58,59]
 return [0,2,3,5,6,8,10,11,12,14,16,17,18,19,20,21,23,25,26,27,28,29,31]
def make(far):
 n=40 if far else 104;allV=[];allF=[];texts={};UV=[];normal=[];rec={}
 for s,full in [('pot',pot),('saucer',sau)]:
  chosen=keep(s,far);A=[];V=[];F=[];uvs=[];groups=[];ring=[]
  for original in chosen:
   r,y=full[original];row=[]
   for j in range(n if r>0 else 1):row.append(len(V));V.append(vert(r,y,j*2*math.pi/n,s))
   ring.append(row)
  def add(f,coord,jt):
   if len(set(f))<3:return
   F.append(f);uvs.append(coord);groups.append(jt)
  spans=list(range(len(chosen)))if s=='pot'else list(range(len(chosen)-1))
  for jj in spans:
   kk=(jj+1)%len(chosen);p0=chosen[jj];p1=chosen[kk];r0,y0=full[p0];r1,y1=full[p1];rl=semantic(s,p0);a,b=ring[jj],ring[kk]
   for i in range(n):
    ii=(i+1)%n;lo=i/n;hi=(i+1)/n
    tv=lambda t,h,r:angularuv(rl,t,h,r,t*2*math.pi)
    ia=a[i%len(a)];ib=a[ii%len(a)];ic=b[ii%len(b)];id0=b[i%len(b)]
    add([ia,ib,ic],[tv(lo,y0,r0),tv(hi,y0,r0),tv(hi,y1,r1)],rl);add([ia,ic,id0],[tv(lo,y0,r0),tv(hi,y1,r1),tv(lo,y1,r1)],rl)
  V=np.array(V);F=np.array(F);uvs=np.array(uvs);cross=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]])
  signed=np.einsum('ij,ij->i',V[F[:,0]],cross).sum()/6
  if signed<0:F=F[:,[0,2,1]];uvs=uvs[:,[0,2,1]];cross=-cross
  nd=np.linalg.norm(cross,axis=1);assert np.min(nd)>1e-12
  faceN=cross/nd[:,None];acc=np.zeros_like(V);edge=defaultdict(list)
  for k,ids in enumerate(F):
   # Angle-weighted smooth ceramic, preserving geometric flat usable contact through authored profile.
   tri=V[ids]
   for q0,ix in enumerate(ids):
    a=tri[(q0+1)%3]-tri[q0];b=tri[(q0+2)%3]-tri[q0];theta=math.acos(np.clip(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)),-1,1));acc[ix]+=theta*faceN[k]
   for i,j in zip(ids,np.roll(ids,-1)):edge[tuple(sorted((i,j)))].append(i<j)
  assert all(len(val)==2 and val[0]!=val[1] for val in edge.values())
  normal0=acc/np.linalg.norm(acc,axis=1)[:,None];off=len(allV);allV.extend(V);normal.extend(normal0);start=len(allF)
  for ids,uv in zip(F,uvs):
   tup=[]
   for ix,tex in zip(ids,uv):
    UV.append(tuple(round(float(a),7)for a in tex));tup.append((int(ix)+off+1,len(UV)-1,int(ix)+off+1))
   allF.append(tup)
  texts[s]=(start,len(allF));rec[s]={'closed_shell':True,'ordinary_paired_edges':len(edge),'triangles':len(F),'component_vertices':len(V),'profile_stations':len(chosen),'angular_stations':n,'positive_signed_volume_m3':abs(float(signed))}
 dct={a:i+1 for i,a in enumerate(dict.fromkeys(UV))};name='Far'if far else'Near';f=D/f'SM_OstraBasinAndSaucer_{name}.obj'
 lines=['# Original Ostra two-shell ceramic courtyard basin, Y-up; original authored geometry with a true open central drain.']+['v %.8f %.8f %.8f'%tuple(p)for p in allV]+['vt %.7f %.7f'%x for x in dct]+['vn %.7f %.7f %.7f'%tuple(p)for p in normal]
 for s,(aa,bb)in texts.items():
  lines.append('# component '+s)
  for fac in allF[aa:bb]:lines.append('f '+' '.join(f'{i}/{dct[UV[j]]}/{k}'for i,j,k in fac))
 f.write_text('\n'.join(lines)+'\n')
 return {'tier':name,'parts':rec,'triangles':len(allF),'original_source_file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'aabb':[np.min(allV,axis=0).tolist(),np.max(allV,axis=0).tolist()]}
if __name__=='__main__':
 out=[make(False),make(True)];(R/'proof').mkdir(exist_ok=True);(R/'proof/native-mesh-author-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print([(x['tier'],x['triangles'])for x in out])
