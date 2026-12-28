"""Original Fenwick Court low urban cast divider, a static decorative Godot map prop. Sculptural folded cross-section belongs to a fictional streetscape; no engineering, protection, attachment or functional hardware specification."""
from pathlib import Path
import argparse,json,hashlib,math,sys,struct
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image
A=np.asarray
def smooth(x):
 x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def section(near):
 # Profile starts under the cast body. Each structural profile corner is physically rolled; a modest upper return casts its own narrow shadow rather than a painted stripe.
 base=np.array([[-.141,0.],[.141,0.],[.165,.014],[.165,.048],[.139,.087],[.123,.143],[.113,.384],[.113,.416],[.125,.435],[.125,.459],[.112,.474],[.091,.482],[-.090,.482],[-.112,.474],[-.125,.459],[-.125,.436],[-.118,.420],[-.117,.391],[-.129,.134],[-.145,.080],[-.165,.048],[-.165,.014]])
 limits=[.007,.007,.007,.007,.011,.009,.008,.007,.006,.007,.008,.012,.012,.007,.007,.005,.008,.008,.011,.009,.007,.007]
 ends=[]
 for i,c in enumerate(base):
  w,v=base[i-1]-c,base[(i+1)%len(base)]-c;d=min(limits[i],np.linalg.norm(w)*.34,np.linalg.norm(v)*.34);ends.append((c+w*d/np.linalg.norm(w),c,c+v*d/np.linalg.norm(v)))
 out=[]
 for j,(before,c,after) in enumerate(ends):
  for t in (np.linspace(0,1,5 if near else 3)[:-1]):out.append((1-t)**2*before+2*(1-t)*t*c+t*t*after)
  nb=ends[(j+1)%len(ends)][0];d=nb-after
  if np.linalg.norm(d)<.001:continue
  zmid=(nb+after)/2
  if near:
   normalstep=.038 if zmid[1]>.09 else .046
   # Exact local front cast-mark row radii. Keep the rest of the physical panel inexpensive, not uniformly finely subdivided.
   ts=set(np.linspace(0.,1.,max(1,round(np.linalg.norm(d)/normalstep))+1)[:-1])
   if zmid[0]>0 and abs(d[1])>.10:
    for yy in np.arange(.170,.302,.004):
     t=(yy-after[1])/d[1]
     if .0001<t<.9999:ts.add(t)
   for t in sorted(ts):out.append(after+t*d)
  else:
   ts={0.}
   if zmid[0]>0 and abs(d[1])>.10:
    for yy in [.182,.194,.209,.220,.231,.243,.255,.271,.282]:
     t=(yy-after[1])/d[1]
     if .0001<t<.9999:ts.add(t)
   for t in sorted(ts):out.append(after+t*d)
 q=np.array(out);N=np.roll(q,-1,axis=0)-np.roll(q,1,axis=0);N=np.c_[N[:,1],-N[:,0]];N/=np.linalg.norm(N,axis=1)[:,None]
 return q,N
def marks(x,y):
 # Two shallow, differently rested blind casting impressions; not holes through the game asset. No real-world mounting interface.
 rr=[];total=np.zeros_like(x)
 for i,(c,h,rx,ry,az,depth) in enumerate([(-.49,.222,.032,.027,.13,.0088),(.53,.255,.028,.027,-.21,.0076)]):
  dx=x-c;dy=y-h;co=np.cos(az);si=np.sin(az);a=(dx*co+dy*si)/rx;b=(-dx*si+dy*co)/ry;r=np.sqrt(a*a+b*b)
  # local drafted cup edge descends to a shallow smooth back with irregular asymmetric lower lip, not a dark image circle.
  bed=(1-smooth((r-.62)/.34))*depth;rim=np.exp(-((r-.992)/.115)**2)*.0009*(.55+.45*np.clip(-b,-1,1));m=bed-rim;total+=m;rr.append(m)
 return total
def fields(xs,ys,sf,nn,scan):
 x=xs[:,None].repeat(len(sf),1);z=sf[:,0][None,:].repeat(len(xs),0);y=sf[:,1][None,:].repeat(len(xs),0)
 # Isolated dual underslung supports: the two exact contact lands reach grade; the adjoining span clears it. Sculpted into the body, not intersecting cubes.
 foot=np.maximum(1.-smooth((np.abs(x+.715)-.118)/.086),1.-smooth((np.abs(x-.715)-.118)/.086));lift=.046*(1-foot);lift*=1-smooth((y-.024)/.115);y+=lift
 bevel=.015*(1.-np.sqrt(np.clip(1.-(np.maximum(abs(x)-.985,0)/.015)**2,0.,1.)))
 z-=bevel*nn[:,0];y-=bevel*nn[:,1]
 # Seat prevents tip/support flicker: touching parts remain positive-zero and never penetrate the ground.
 side=(sf[:,0]>0)[None,:]*smooth((nn[:,0]-.57)/.38)[None,:];inset=marks(x,y)*side;z-=inset
 # Tiny real casting grain (source Concrete040, 16-bit) is strongest in a deliberately bounded mid-front patch, not uniformly pebbled. No random fields.
 p=scan.shape[0];uvx=(x+.431)/1.4;uvv=(y+.318)/1.4;vals=map_coordinates(scan,[(uvv%1)*(p-1),(uvx%1)*(p-1)],order=1,mode='wrap')
 strength=(.0006+.0020*np.exp(-((x-.03)/.28)**2-((y-.245)/.12)**2))*side*smooth((y-.084)/.08)*(1-smooth((y-.393)/.04));z+=(vals-.52)*strength
 return np.stack([x,y,z],axis=2),inset
def build(near,scan):
 sf,nn=section(near);xs=set(np.linspace(-.985,.985,35 if near else 15))
 for sign in [-1,1]:
  for d in ([0,.002,.005,.010,.015,.027,.05]if near else [0,.005,.015,.040]):xs.add(sign*(1-d))
 for c in [-.715,.715]:
  for q in [-.204,-.179,-.151,-.118,0,.118,.151,.179,.204]:xs.add(c+q)
 for c in [-.49,.53]:
  for q in np.arange(-.044,.0441,.004 if near else .012):xs.add(c+q)
 for c in np.linspace(-.22,.22,12 if near else 3):xs.add(c)
 xs=np.array(sorted(set(np.round(list(xs),6))));p,di=fields(xs,None,sf,nn,scan);nx,nr=p.shape[:2];P=p.reshape(-1,3).tolist()
 # Params use constructed perimeter metric rather than a single projected side map; this is the external GLB fallback. Godot independently uses the existing real triplanar finish.
 ar=np.r_[0,np.cumsum(np.linalg.norm(np.roll(sf,-1,axis=0)-sf,axis=1))];perim=ar[-1]
 loops=np.concatenate([p,p[:,:1]],axis=1);U=np.tile(ar[None,:],(nx,1));V=np.tile(xs[:,None],(1,nr+1));tex=np.stack([(V+1.007)/1.4,1-(U+.257)/1.4],axis=2).reshape(-1,2);shape=loops.reshape(-1,3);faces=[]
 for i in range(nx-1):
  for k in range(nr):
   a=i*(nr+1)+k;b=(i+1)*(nr+1)+k;c=b+1;d=a+1;faces.extend([(a,b,c),(a,c,d)])
 # GlTF front-face winding is chosen from actual cross-section. End-cap perimeter duplicates do not open the topological solid when welded.
 f=np.array(faces);a=shape[f];fn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);j=np.argmax(a.mean(1)[:,2]);f=f[:,[0,2,1]]if fn[j,2]<0 else f;opt=[(shape,tex,f)]
 for k,sgn in [(0,-1),(-1,1)]:
  ring=p[k];center=ring.mean(0);verts=np.vstack([center[None,:],ring]);uv=np.c_[(verts[:,2]+.33)/1.4,1-(verts[:,1]+.11)/1.4];ff=np.array([(0,i+1,(i+1)%nr+1)for i in range(nr)]);v=verts[ff];norm=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]);ff=ff[:,[0,2,1]] if np.sign(np.median(norm[:,0]))!=sgn else ff;opt.append((verts,uv,ff))
 return opt,dict(axis_stations=nx,perimeter_stations=nr,authored_min_y=float(p[:,:,1].min()),max_y=float(p[:,:,1].max()),width_span_m=float(np.ptp(p[:,:,2])),true_contact_foot_centers_m=[-.715,.715],under_span_nominal_m=.046,max_cast_recess_mm=float(di.max()*1000))
def finish_json(file):
 b=file.read_bytes();l=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+l]);binchunk=b[20+l:];j['asset']['generator']='Map001 Fenwick Court original cast roadside partition';j['scenes'][0]['name']='FenwickCourt';j['materials']=[{'name':'Map001 Original licensed cast concrete','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2},'metallicFactor':0.,'roughnessFactor':1.},'normalTexture':{'index':1,'scale':.65},'occlusionTexture':{'index':3}}];j['images']=[{'uri':'../textures/TEX_URB_Concrete_Cast_001_'+key+'.png'}for key in ['BaseColor','NormalGL','Roughness','AO']];j['textures']=[{'source':k,'sampler':0}for k in range(4)];j['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]
 for me in j['meshes']:
  for pr in me['primitives']:pr['material']=0
 jj=json.dumps(j,separators=(',',':')).encode();jj+=b' '*((-len(jj))%4);raw=struct.pack('<III',0x46546c67,2,20+len(jj)+len(binchunk))+struct.pack('<II',len(jj),0x4e4f534a)+jj+binchunk;file.write_bytes(raw);return raw
def main():
 p=argparse.ArgumentParser()
 for k in ['kit','source-height','out']:p.add_argument('--'+k,type=Path,required=True)
 a=p.parse_args();sys.path.insert(0,str(a.kit.resolve()));import form_hollis as H
 assert hashlib.sha256(a.source_height.read_bytes()).hexdigest()=='e93659ccd1f648c4afeafbae32bfcba553b0d14c4d21da4e40d34277e6e39508';scan=np.asarray(Image.open(a.source_height),float)/65535;assert scan.shape==(2048,2048)
 reg={'ID':'D-CONCRETE_BARRIER-001','name':'Fenwick Court decorative low cast partition','scope':'original fictional public-square furnishing, not real-world protective equipment or mounting guidance','material':'Existing CC0 Concrete040 in the private FPS map kit, retained original PBR maps and 16-bit relief source. Geometry and dual foot configuration are original.','tiers':{}}
 H.MATS['FenwickConcrete']=(.26,.23,.19,0.,.82)
 for tier in ['Near','Far']:
  o,n=build(tier=='Near',scan);parts=[H.mesh(points,uv,f)for points,uv,f in o];r,v,ff=H.merge('CastBody',parts);phys=v[:,:3][ff];edges=np.sort(np.vstack([ff[:,[0,1]],ff[:,[1,2]],ff[:,[2,0]]]),axis=1);weld,idx=np.unique(np.round(v[:,:3],7),axis=0,return_inverse=True);us,counts=np.unique(np.sort(idx[edges],axis=1),axis=0,return_counts=True);assert np.all(counts==2),(np.unique(counts,return_counts=True));vol=np.einsum('ij,ij->i',phys[:,0],np.cross(phys[:,1],phys[:,2])).sum()/6;assert .10<vol<.32,vol;file=a.out/('FenwickCourt-'+tier+'.glb');d=H.glb(file,[(r,'FenwickConcrete',v,ff)]);native=finish_json(file);d.update(n,bytes=len(native),sha256=hashlib.sha256(native).hexdigest(),closed_welded_boundary_or_nonmanifold_edges=int((counts!=2).sum()),enclosed_mesh_volume_m3=float(vol));reg['tiers'][tier]=d;print(tier,d['total_triangles'],d['bytes'],d['sha256'],round(vol,6),flush=True)
 (a.out/'physical-geometry-register.json').write_text(json.dumps(reg,indent=2)+'\n')
if __name__=='__main__':main()
