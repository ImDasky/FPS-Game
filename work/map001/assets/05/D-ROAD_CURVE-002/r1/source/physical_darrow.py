"""D-ROAD_CURVE-002. An original 20m/5-slot level double bend with two cardinal, native-grid street terminals. Exact existing Map001 functional street donor surfaces, not a rotated copy of the old turn. Three physical bay families instance as +,+,inflection,-,-. Source parameters are for fictional game scenery."""
from pathlib import Path
import numpy as np,math,sys,json,struct,argparse,hashlib,re,tempfile
R=26.;HALF=10.;PHI=2*math.atan2(2.,10.);RATE=PHI/HALF;NAMES=[('Positive',0),('Inflect',8),('Negative',12)]
def center(t):
 t=np.asarray(t);q=np.where(t<=10,t,20-t)*RATE;c=np.cos(q);s=np.sin(q);x=np.where(t<=10,R*(1-c),4-R*(1-c));z=np.where(t<=10,-R*s,-20+R*s);return 4+x,z,q
def point(x,y,t):
 cx,cz,q=center(t);d=np.asarray(x)-4;return np.stack(np.broadcast_arrays(cx+d*np.cos(q),y,cz+d*np.sin(q)),axis=-1)
def local_warp(v,start):
 x,y,z=v[:,:3].T;q0=float(center(start)[2]);sN=-z+start;cx0,cz0,_=center(start);px,yy,pz=point(x,y,sN).T;cx,cz,q=center(sN);rot=q-q0;c,s=np.cos(rot),np.sin(rot);dx=px-cx0;dz=pz-cz0;w=v.copy();w[:,0]=dx*math.cos(q0)+dz*math.sin(q0);w[:,2]=-dx*math.sin(q0)+dz*math.cos(q0);kk=np.where(sN<=10,1/R,-1/R);metric=(R*RATE)*(1-kk*(x-4));assert np.all(metric>.70)
 # Physical covector vs tangent transforms: no generic post-warp smoothing across joints.
 w[:,3],w[:,5]=v[:,3]*c-v[:,5]/metric*s,v[:,3]*s+v[:,5]/metric*c;nn=w[:,3:6];nn/=np.maximum(1.e-18,np.linalg.norm(nn,axis=1)[:,None]);w[:,8],w[:,10]=v[:,8]*c-v[:,10]*metric*s,v[:,8]*s+v[:,10]*metric*c;tt=w[:,8:11];tt-=nn*np.sum(tt*nn,axis=1)[:,None];tt/=np.maximum(1.e-18,np.linalg.norm(tt,axis=1)[:,None]);w[:,11]=np.sign(w[:,11]);return w.astype('<f4')
def rew(p,out,shape,tier,foundation):
 raw=p.read_bytes();nn=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+nn]);chunk=raw[20+nn:];j['asset']['generator']='Map001 D-ROAD_CURVE-002 Darrow | original 26m-radius level inflected kit on actual retained Map001 stocks';j['scenes'][0]['name']='Darrow'+shape+tier
 stems={'Asphalt':'MAT_URB_Asphalt033.tres','AsphaltDetail':'MAT_URB_AsphaltDetail.tres','Limestone':'MAT_URB_Curb_Limestone.tres','CurbJoint':'MAT_URB_Curb_Joint.tres','CastSlab':'MAT_URB_Sidewalk_ConcreteShared.tres','WalkJoint':'MAT_URB_Sidewalk_Joint.tres'};images=[];textures=[];samplers=[{'minFilter':9987,'magFilter':9729,'wrapS':10497,'wrapT':10497},{'minFilter':9987,'magFilter':9729,'wrapS':33071,'wrapT':33071}];memo={};pins={}
 for m in j['materials']:
  n=m['name'];source=(foundation/stems[n]).read_text();entries=re.findall(r'path="res://textures/([^"]+)" id="([0-9]+)"',source);assert len(entries)==4,(n,entries);ids={}
  for png,channel in entries:
   assert (foundation/'textures'/png).is_file();uri='../textures/'+png;sam=1 if n=='Limestone'else 0;key=(uri,sam);pins[png]=hashlib.sha256((foundation/'textures'/png).read_bytes()).hexdigest()
   if key not in memo:
    k=len(images)if not any(v['uri']==uri for v in images)else next(i for i,v in enumerate(images)if v['uri']==uri)
    if k==len(images):images.append({'uri':uri})
    memo[key]=len(textures);textures.append({'source':k,'sampler':sam})
   ids[channel]=memo[key]
  col=[1.,1.,1.,1.];f=re.search(r'albedo_color = Color\(([^)]+)',source)
  if f:col=list(map(float,f.group(1).split(',')))
  nrm=re.search(r'normal_scale = ([.0-9]+)',source);m.update({'pbrMetallicRoughness':{'baseColorFactor':col,'baseColorTexture':{'index':ids['1']},'metallicFactor':0.,'roughnessFactor':1.,'metallicRoughnessTexture':{'index':ids['3']}},'normalTexture':{'index':ids['2'],'scale':float(nrm.group(1))if nrm else 1.},'occlusionTexture':{'index':ids['4']}})
 j.update(images=images,textures=textures,samplers=samplers);out.parent.mkdir(exist_ok=True,parents=True);b=json.dumps(j,separators=(',',':')).encode();b+=b' '*((-len(b))%4);data=struct.pack('<III',0x46546c67,2,20+len(b)+len(chunk))+struct.pack('<II',len(b),0x4e4f534a)+b+chunk;out.write_bytes(data);return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),actual_registered_material_roles=list(stems),external_original_image_pins=pins)
def main():
 p=argparse.ArgumentParser()
 for n in ['foundation','palmer-source','out']:p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();sys.path.insert(0,str(a.palmer_source.resolve()));import build_curve as P
 c=np.asarray([center(x)for x in [0,10,20]]);assert np.allclose(c,[[4,0,0],[6,-10,PHI],[8,-20,0]],atol=1e-11);r={'ID':'D-ROAD_CURVE-002','name':'Darrow Crescent','ports_m_xz':[[4,0],[8,-20]],'both_cardinal_heading_deg':[0,0],'centerline_m':2*R*PHI,'max_signed_turn_magnitude_deg':math.degrees(PHI),'splined_compound':'two original 26 meter arcs joined at the actual centered inflection; 10m forward/2m side per arc, 4m complete grid offsets at both Cardinal terminals. Five 4m workstation slots; not a rotated Palmer.','staged_unique_bay_types':3,'five_instance_sequence':[[v[0],float(s),list(map(float,center(s)))]for v,s in [(NAMES[0],0),(NAMES[0],4),(NAMES[1],8),(NAMES[2],12),(NAMES[2],16)]],'source_pins':P.PINS,'tiers':{}}
 for tier,steps in [('Far',8),('Near',16)]:
  prepared={};d={}
  for role,ident,side in P.ROLES:
   prep_parts=[]
   for v0,f0 in P.read(a.foundation/(ident+'-'+tier+'.glb')):
    pre,count,skip=P.subd(P.prep(v0,side,steps),f0,steps);prep_parts.append((pre,count))
   prepared[role]=prep_parts
  for typ,start in NAMES:
   group=[];diag={}
   for role,_,_ in P.ROLES:
    parts=[[v,local_warp(v,start),f]for v,f in prepared[role]];parts,ch=P.add_charts(parts);group.append([role,parts]);diag[role]={'triangles':sum(len(f)for _,f in parts),'real_atlas':ch}
   with tempfile.TemporaryDirectory()as temp:
    own=Path(temp);P.write(tier,group,own);key='Darrow'+typ+'-'+tier+'.glb';receipt=rew(own/('PalmerTurn-'+tier+'.glb'),a.out/key,typ,tier,a.foundation)
   d[typ]=dict(receipt,name=key,roles=diag,actual_triangles=sum(v['triangles']for v in diag.values()));print(tier,typ,d[typ]['actual_triangles'],receipt['bytes'],flush=True)
  r['tiers'][tier]=d;(a.out/'Darrow-original-source-register.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()
