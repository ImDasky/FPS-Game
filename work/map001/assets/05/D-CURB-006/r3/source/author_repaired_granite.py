"""Cold-build editable original granite-sett game curb. The old face has a true subtractive step, a separate thin bed and removable cropped stone insert.
One new 4m module; no external CAD or working infrastructure specification. Y up, -Z progression."""
from pathlib import Path
from PIL import Image
import json,hashlib,numpy as np,math,collections,sys
r=Path(__file__).resolve().parents[1];out=r/'production';E=r/'evidence';atlas=json.load(open(E/'registered-original-granite-atlas.json'));W,H=atlas['tile_px'];AW,AH=atlas['atlas_dimensions'];img=np.array(Image.open(out/'maps/HeightSource.png')).astype('float64')/(65535. if atlas['source_height_precision_bits']==16 else 255.);inf=atlas['selected']
med=[];spread=[]
for t in inf:
 x,y=t['atlas_origin_px'];aa=img[y:y+H,x:x+W];med.append(float(np.median(aa)));spread.append(max(.01,float(np.percentile(aa,80)-np.percentile(aa,20))))
length=[.348,.321,.357,.304,.349,.310,.342,.352,.315,.324,.331,.347];length=np.array(length)*4/sum(length);limits=np.r_[0.,np.cumsum(length)];limits[-1]=4.
hero=5;mid=(limits[hero]+limits[hero+1])*.5;TL=round(float(mid-.075),7);TR=round(float(mid+.075),7);PX=.094;seat=.0635;bed=.0642;lo=-.15
X=[0.,.0015,.004,.008,.014,.021,.029,.040,.054,.069,.082,PX,PX,.109,.126,.144,.165,.182,.193,.2]
def uv_xy(slot,t,q,mid_,limit=True):
 left,top=inf[slot]['atlas_origin_px'];u=(W/2+(t-mid_)*1024);v=(H/2+(q-.145)*1024)
 if limit:u=np.clip(u,1.2,W-1.2);v=np.clip(v,1.2,H-1.2)
 return (left+u,top+v)
def interp(slot,t,q,mid_):
 sx,sy=uv_xy(slot,t,q,mid_);x,y=int(sx),int(sy);fx=sx-x;fy=sy-y;return ((1-fx)*(1-fy)*img[y,x]+fx*(1-fy)*img[y,x+1]+(1-fx)*fy*img[y+1,x]+fx*fy*img[y+1,x+1])
def smooth(v):
 v=min(1.,max(0.,v));return v*v*(3.-2*v)
def phys(t,x,slot,mid_,am=.0009):
 h=interp(slot,t,.089+x,mid_);return float(np.clip((h-med[slot])/spread[slot],-1.65,1.65))*am
def vn(x):
 return tuple(0. if abs(float(a))<5e-10 else round(float(a),8)for a in x)
class Mesh:
 def __init__(self,name):self.name=name;self.fs=[];self.tags=[];self.st=[];self.g=[];self.norm0=[]
 def tr(self,a,b,c,tag,slot,kind,center):
  a,b,c=map(vn,[a,b,c]);n=np.cross(np.subtract(b,a),np.subtract(c,a));ll=np.linalg.norm(n)
  if ll<=1e-13:return
  self.fs.append((a,b,c));self.norm0.append(n);self.tags.append(tag);self.st.append((slot,center));self.g.append(kind)
 def qu(self,a,b,c,d,tag,slot,kind,center):self.tr(a,b,c,tag,slot,kind,center);self.tr(a,c,d,tag,slot,kind,center)
 def save(self,p):
  gnorm={}
  for i,tri in enumerate(self.fs):
   if self.g[i]=='top':
    for v in tri:
     key=(self.tags[i],v);gnorm[key]=gnorm.get(key,0)+self.norm0[i]
  # R3 recovery revision, not the lost R2 file. Unfold the actual vertical face
  # into the same registered native scan window, sewn to the true upper lip.
  # The 0.2135 m lower band used to squeeze into 0.0755 m of source texture.
  # Both shoulders of a scar share the per-stone measured lip at their own t.
  lip_by_station={}
  if self.name.startswith('OldWorkedGranite'):
   for fi,tri0 in enumerate(self.fs):
    if self.g[fi]!='front':continue
    for vx,vy,vz in tri0:
     if abs(vx)<1e-8:
      key=(self.tags[fi],vz);lip_by_station[key]=max(vy,lip_by_station.get(key,-1.))
  dat=[];lookup={};faces=[];uvviol=0;sg={}
  for i,tri in enumerate(self.fs):
   n=self.norm0[i]/np.linalg.norm(self.norm0[i]);fs=[];slot,center=self.st[i];kind=self.g[i]
   for v in tri:
    xx,y,z=v;t=-z
    if slot!=-1:
     # Source is a planar granite sample, unfolded onto independent real game stones. Hidden faces use their own correctly oriented in-tile projection.
     if kind in ['top','shelf','repair_top']:q=.089+xx;xp,yp=uv_xy(slot,t,q,center,False)
     elif kind=='front' and self.name.startswith('OldWorkedGranite') and abs(xx)<1e-8:
      # Mirrored around the actual edge, not tiled, clamped, retinted or rescaled.
      # Both U/t and V/height now use the source's actual 1024 px per metre.
      cap_y=lip_by_station[(self.tags[i],z)];q=2*cap_y-y;xp,yp=uv_xy(slot,t,q,center,False)
     elif kind in ['front','bevel','insert_front']:q=max(-.012,y);xp,yp=uv_xy(slot,t,q,center)
     elif kind=='back':q=.128+max(0.,y);xp,yp=uv_xy(slot,t,q,center)
     elif kind in ['cut','cap']:xp,yp=uv_xy(slot,center+(xx-.095),max(-.012,y),center)
     else:xp,yp=uv_xy(slot,t,.085+xx,center)
     left,tp=inf[slot]['atlas_origin_px']
     if xp<left+1 or xp>left+W-1 or yp<tp+1 or yp>tp+H-1:uvviol+=1
     uv=(xp/AW,1.-yp/AH)
    elif abs(n[1])>=max(abs(n[0]),abs(n[2])):uv=(xx/1.4,(t)/1.4)
    elif abs(n[0])>=abs(n[2]):uv=(t/1.4,y/1.4)
    else:uv=(xx/1.4,y/1.4)
    raw=gnorm.get((self.tags[i],v),n)if kind=='top'else n;sn=raw/(np.linalg.norm(raw)or 1.)
    item=(v,vn(sn),tuple(round(z0,8)for z0 in uv))
    if item not in lookup:lookup[item]=len(dat);dat.append(item)
    fs.append(lookup[item])
   faces.append(fs)
  with p.open('w')as f:
   f.write('# Native game mesh, source-group editable. Real metric scan, metres / Y-up, original named faces.\no '+self.name+'\n')
   for a,n,u in dat:f.write('v %.8f %.8f %.8f\n'%a)
   for a,n,u in dat:f.write('vt %.8f %.8f\n'%u)
   for a,n,u in dat:f.write('vn %.8f %.8f %.8f\n'%n)
   last=None
   for i,fc in enumerate(faces):
    if self.tags[i]!=last:last=self.tags[i];f.write('g '+last+'\n')
    f.write('f '+' '.join(f'{q+1}/{q+1}/{q+1}'for q in fc)+'\n')
  pp=np.array([z[0]for z in dat]);ii=np.array(faces);unique,ix=np.unique(pp,axis=0,return_inverse=True);ind=ix[ii];ed=np.vstack([ind[:,[0,1]],ind[:,[1,2]],ind[:,[2,0]]]);keys,inv,num=np.unique(np.sort(ed,axis=1),axis=0,return_inverse=True,return_counts=True);balance=np.bincount(inv,weights=np.where(ed[:,0]<ed[:,1],1.,-1.));t=pp[ii];sv=np.sum(t[:,0]*np.cross(t[:,1],t[:,2]))/6
  info={'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'triangles':len(ii),'physical_edges':len(keys),'closed_groups':len(set(self.tags)),'single_edges':int((num==1).sum()),'four_plus_edges':int((num>2).sum()),'unbalanced_edges':int((balance!=0).sum()),'signed_volume_m3':float(sv),'out_of_face_uv':uvviol,'bounds_m':[pp.min(0).tolist(),pp.max(0).tolist()]}
  if info['single_edges']or info['four_plus_edges']or info['unbalanced_edges'] or uvviol or sv<=0:
   bad=keys[(num!=2)|(balance!=0)];info['bad_examples']=unique[bad][:8].tolist();print('FAIL',p.name,str(info)[:1600],flush=True)
  return info
def pt(x,y,t):return (x,y,-t)
def cap(m,ring,t,sgn,tag,slot,center,cen=None):
 if cen is None:cen=pt(.115,-.035,t)
 for i in range(len(ring)):
  a,b=ring[i],ring[(i+1)%len(ring)]
  n=np.cross(np.subtract(b,a),np.subtract(cen,a))
  if np.linalg.norm(n)<1e-13:continue
  if n[2]*sgn<0:a,b=b,a
  m.tr(a,b,cen,tag,slot,'cap',center)
def base_height(x,artist_new=False):
 sectionx=[0,.0015,.004,.008,.014,.021,.029,.182,.20];ys=[.072,.080,.086,.092,.096,.099,.1,.1,.1]if not artist_new else [.083,.0895,.0944,.097,.0989,.09955,.09955,.09955,.09955]
 return float(np.interp(x,sectionx,ys))
def slab(m,i,near):
 start=limits[i]+.003;end=limits[i+1]-.003;center=(start+end)/2;tag='Existing_sett_%02d'%(i+1);xseq=X if near else [0.,.004,.014,.029,.064,PX,PX,.125,.164,.188,.20];step=(.012 if near else .047)if i!=hero else (.0065 if near else .034)
 sta=list(np.linspace(start,end,math.ceil((end-start)/step)+1));sta.extend([start+.0035,end-.0035])
 # Each existing stone has one or two specifically placed front-edge knocks. They never perturb the side connections.
 cx=start+(end-start)*((.37,.63,.75,.32,.54,.81,.30,.65,.39,.75,.61,.44)[i]);wid=[.029,.019,.032,.025][i%4];sta +=[q for q in [cx-wid,cx-wid*.38,cx,cx+wid*.44,cx+wid]if start<q<end]
 if i==hero:sta +=[TL,TR]
 ts=sorted(set(round(float(q),8)for q in sta));pairs=[]
 for tv in ts:
  if i==hero and abs(tv-TL)<1e-7:pairs.extend([(tv,False),(tv,True)])
  elif i==hero and abs(tv-TR)<1e-7:pairs.extend([(tv,True),(tv,False)])
  else:pairs.append((tv, i==hero and TL<tv<TR))
 def ring(t,cut):
  points=[pt(0,lo,t),pt(0,seat,t)];tags=['front','front'];hitlast=False
  for j,x in enumerate(xseq):
   second=x==PX and j>0 and xseq[j-1]==PX
   if cut and x<=PX and not second:y=seat
   else:
    y=base_height(x);endfade=smooth((t-start)/.012)*smooth((end-t)/.012)
    chip=.0041*(1-(abs(t-cx)/wid)**2)**2 if abs(t-cx)<wid else 0.
    if i==hero and TL<=t<=TR:chip=0. # crop transitions come from actual pocket, not incidental noise
    y-=chip*math.exp(-((x-.010)/.0105)**2);y-=.00095*(1-endfade)*smooth((.193-x)/.04)
    if 0<x<.192:y+=phys(t,x,i,center)*endfade*smooth(x/.022)*smooth((.192-x)/.025)
   points.append(pt(x,y,t))
   if cut and x==PX and not second:nexttag='cut'
   elif cut and x<PX:nexttag='shelf'
   elif x<.021:nexttag='bevel'
   else:nexttag='top'
   tags.append(nexttag)
  points.append(pt(.2,lo,t));tags[-1]='back';tags.append('bottom')
  return points,tags
 rings=[ring(t,c)for t,c in pairs]
 for j,((t0,c0),(t1,c1)) in enumerate(zip(pairs,pairs[1:])):
  a,types=rings[j];b,_=rings[j+1]
  for k in range(len(a)):
   m.qu(a[k],a[(k+1)%len(a)],b[(k+1)%len(a)],b[k],tag,i,'cut'if t0==t1 else types[k],center)
 cap(m,rings[0][0],pairs[0][0],1.,tag,i,center);cap(m,rings[-1][0],pairs[-1][0],-1.,tag,i,center)
def regular(m,sec,ta,tb,tag,slot=-1,center=None):
 if center is None:center=(ta+tb)/2
 ra=[pt(x,y,ta)for x,y in sec];rb=[pt(x,y,tb)for x,y in sec];cen=(np.mean(np.array(sec),axis=0))
 for i in range(len(sec)):m.qu(ra[i],ra[(i+1)%len(sec)],rb[(i+1)%len(sec)],rb[i],tag,slot,'front'if i<3 else 'top',center)
 # Input canonical mortar has a reentrant tongue at front; centroid at x0.10/y-.02 is in its kernel.
 if slot<0 and tag.startswith('Mortar'):cen=(.11,-.035)
 cap(m,ra,ta,1.,tag,slot,center,pt(*cen,ta));cap(m,rb,tb,-1.,tag,slot,center,pt(*cen,tb))
def patch(m,near):
 ta=TL+.0018;tb=TR-.0018;center=(ta+tb)*.5;xxend=PX-.00135;raw=[0,.0015,.004,.008,.014,.021,.029,.041,.061,.082,xxend]if near else [0.,.004,.014,.029,.062,xxend];tvals=np.linspace(ta,tb,math.ceil((tb-ta)/(.0055 if near else .024))+1)
 rings=[]
 for t in tvals:
  outp=[pt(0,bed,t)]
  for xx in raw:
   f=smooth(min(t-ta,tb-t)/.005)*smooth((xx-.009)/.015)*smooth((xxend-xx)/.009);y=base_height(xx,True)+phys(t,xx,12,center,.00060)*f;outp.append(pt(xx,y,t))
  outp.append(pt(xxend,bed,t));rings.append(outp)
 for j in range(len(rings)-1):
  a=rings[j];b=rings[j+1]
  for k in range(len(a)):m.qu(a[k],a[(k+1)%len(a)],b[(k+1)%len(a)],b[k],'Removable_partial_height_granite_dutchman',12,'insert_front'if k==0 else 'bottom'if k==len(a)-1 else 'back'if k==len(a)-2 else 'bevel' if k<=3 else 'top',center)
 for j,sg in [(0,1),(-1,-1)]:cap(m,rings[j],tvals[j],sg,'Removable_partial_height_granite_dutchman',12,center,pt(.047,.078,tvals[j]))
def main():
 receipt={}
 for tier,near in [('Near',True),('Far',False)]:
  M={k:Mesh(k+tier)for k in ['OldWorkedGranite','CroppedDutchman','SeatedJoints']}
  for j in range(12):slab(M['OldWorkedGranite'],j,near)
  patch(M['CroppedDutchman'],near)
  rp=[(0,-.15),(0,0),(.007,0),(.007,.069),(.029,.093),(.20,.093),(.20,-.15)]
  for i,pos in enumerate(limits):
   ta=max(0.,pos-.003);tb=min(4.,pos+.003);regular(M['SeatedJoints'],rp,ta,tb,'Mortar_bedding_%02d'%i)
  regular(M['SeatedJoints'],[(.0005,seat),(.0005,bed),(PX-.00065,bed),(PX-.00065,seat)],TL+.0009,TR-.0009,'Dutchman_actual_bed')
  for name,m in M.items():receipt[name+'-'+tier]=m.save(out/(name+'-'+tier+'.obj'))
 receipt['dimensions']={'target_m':[.2,.25,4.],'canonical_halfjoint_mm':3.,'original_snap_points_per_terminal':rp,'existing_sett_boundaries_m':list(limits),'hero_sett_index_zero_based':hero,'old_front_pocket_t_m':[TL,TR],'old_front_seat_m':seat,'patch_bottom_m':bed,'patch_top_m':.09955,'old_back_x_m':PX}
 (E/'actual-parametric-geometry.json').write_text(json.dumps(receipt,indent=2)+'\n');print([(tier,sum(v['triangles']for k,v in receipt.items()if k.endswith(tier)))for tier in ['Near','Far']]);assert all(not x['single_edges'] and not x['four_plus_edges'] and not x['unbalanced_edges'] and not x['out_of_face_uv']and x['signed_volume_m3']>0 for k,x in receipt.items()if k!='dimensions')
if __name__=='__main__':main()
