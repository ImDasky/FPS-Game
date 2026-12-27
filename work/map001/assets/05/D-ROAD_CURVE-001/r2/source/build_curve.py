"""DELIVERY D-ROAD_CURVE-001. Original five-role map kit. Physically bend the six exact street donor GLBs, not their rendered pixels."""
from pathlib import Path
import argparse,collections,json,hashlib,struct,math,time
import numpy as np
from bake_metric_charts import add_charts
R=16.25; L=4.; PHI=2*math.atan(.5/4); K=PHI/L
PINS={
 'D-ROAD-001-Near.glb':'a4320230e323d5580c97fc4167abca3a55bd941282fc0f79c97b864aa2b2e98c','D-ROAD-001-Far.glb':'7532b0021cd550c4bd0a33b5c48a186ce62def0fc7c45edf245a9330195ffcf6',
 'D-CURB-001-Near.glb':'90b63bee409d679dc0d2730d2d004ef04f9820d6a22785b297a5ec9495a3c23d','D-CURB-001-Far.glb':'6e24ed9f51ead7c26187c18f67013d031be60261a2c8a11cd4d1d2b490f0cd4a',
 'D-SIDEWALK-001-Near.glb':'412bb670a4c22031628e0ada59b80142c8d0cfca89e2319d23be06cf88eb6e66','D-SIDEWALK-001-Far.glb':'b910a0ce5a396cbe7cde9d10caa74a661e115c63825852fb8f23ca10a838ab75'}
ROLES=[('Road','D-ROAD-001','center'),('InnerCurb','D-CURB-001','inner'),('InnerWalk','D-SIDEWALK-001','inner'),('OuterCurb','D-CURB-001','outer'),('OuterWalk','D-SIDEWALK-001','outer')]
MATERIALS={'Road':['Asphalt','AsphaltDetail'],'InnerCurb':['Limestone','CurbJoint'],'OuterCurb':['Limestone','CurbJoint'],'InnerWalk':['CastSlab','WalkJoint'],'OuterWalk':['CastSlab','WalkJoint']}
def hash(b):return hashlib.sha256(b).hexdigest()
def read(p):
 b=p.read_bytes(); assert hash(b)==PINS[p.name],('Not exact original',p);n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);start=28+n
 def acc(i):
  a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']];dims={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']];return np.frombuffer(b,dtype=dt,count=a['count']*dims,offset=start+v['byteOffset']+a.get('byteOffset',0)).reshape(-1,dims)
 return [(np.hstack([acc(m['attributes'][k])for k in ['POSITION','NORMAL','TEXCOORD_0','TANGENT']]).astype(np.float64),acc(m['indices']).reshape(-1,3))for m in j['meshes'][0]['primitives']]
def planar(xs,zs):
 t=-zs;u=xs-4;a=K*t;c=np.cos(a);s=np.sin(a);return (4+R*(1-c)+u*c,-(R-u)*s)
def prep(v,side,n):
 d=v.copy()
 if side=='inner':d[:,0]+=8.
 if side=='outer':d[:,0]*=-1.;d[:,2]=-4-d[:,2];d[:,3]*=-1.;d[:,5]*=-1.;d[:,8]*=-1.;d[:,10]*=-1.
 step=4/n;z0=np.rint(d[:,2]/step)*step;at=abs(d[:,2]-z0)<3.e-7;d[at,2]=z0[at];return d
def clip(poly,z,keepgreater):
 if not len(poly):return []
 out=[];a=poly[-1];d0=(a[2]-z)*(1 if keepgreater else -1)
 for b in poly:
  d1=(b[2]-z)*(1 if keepgreater else -1)
  if d0*d1<0:
   # Always intersect from identical endpoint ordering on both faces.
   low,high=(a,b)if a[2]<b[2]else(b,a)
   p=low+(high-low)*((z-low[2])/(high[2]-low[2]));p[2]=z;out.append(p)
  if d1>=0:out.append(b)
  a=b;d0=d1
 return out
def subd(v,f,n):
 out=[];tris=[];index={};ct=collections.Counter();step=4/n
 def vid(a):
  r=np.round(a,8);k=tuple(r)
  i=index.get(k)
  if i is None:i=len(out);out.append(r);index[k]=i
  return i
 def add(a,b,c):
  # Cut points exactly on the source plane or at shared corners can duplicate.
  if np.linalg.norm(np.cross(b[:3]-a[:3],c[:3]-a[:3]))<1.5e-14:ct['zero_cut_caps']+=1;return
  tris.append([vid(a),vid(b),vid(c)])
 long_flags=np.ptp(v[f,2],axis=1)>step+3.e-7
 def pointkey(a):return tuple(np.rint(a[:3]*1.e7).astype(np.int64))
 def edgekey(a,b):return tuple(sorted((pointkey(a),pointkey(b))))
 cuts={}
 for face in f[long_flags]:
  tri=v[face]
  for a,b in zip(tri,tri[[1,2,0]]):
   key=edgekey(a,b)
   if key in cuts:continue
   lo,hi=sorted((-a[2],-b[2]));start=math.floor((lo+1.e-9)/step)+1;end=math.ceil((hi-1.e-9)/step)-1
   if start<=end:cuts[key]=tuple(-i*step for i in range(start,end+1))
 for face,islong in zip(f,long_flags):
  tri=v[face]
  if not islong:
   polygon=[];hit=False
   for a,b in zip(tri,tri[[1,2,0]]):
    polygon.append(a);z=cuts.get(edgekey(a,b),())
    if not z:continue
    hit=True;low,high=(a,b)if a[2]<b[2] else(b,a)
    for z0 in sorted(z,reverse=bool(b[2]<a[2])):
     q=low+(high-low)*((z0-low[2])/(high[2]-low[2]));q[2]=z0;polygon.append(q)
   if not hit:add(*tri)
   else:
    mid=tri.mean(axis=0)
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):add(mid,a,b)
   continue
  lo,hi=min(tri[:,2]),max(tri[:,2]);start=int(math.floor(-hi/step+1.e-8));end=int(math.ceil(-lo/step-1.e-8))-1
  if start>=end:add(*tri);continue
  for i in range(start,end+1):
   poly=clip(clip(tri,-i*step,False),-(i+1)*step,True)
   for j in range(1,len(poly)-1):add(poly[0],poly[j],poly[j+1])
 return np.asarray(out),np.asarray(tris,dtype='<u4'),ct
def vrot(xx,zz,cc,ss):return(cc*xx-ss*zz,ss*xx+cc*zz)
def warp(v):
 d=v.copy();a=-d[:,2]*K;c=np.cos(a);s=np.sin(a);scale=(R-(d[:,0]-4))*K
 d[:,0],d[:,2]=planar(v[:,0],v[:,2])
 d[:,3],d[:,5]=vrot(v[:,3],v[:,5]/scale,c,s);nn=d[:,3:6];nn/=np.maximum(1.e-18,np.linalg.norm(nn,axis=1)[:,None])
 d[:,8],d[:,10]=vrot(v[:,8],v[:,10]*scale,c,s);tt=d[:,8:11];tt-=nn*np.sum(tt*nn,axis=1)[:,None];tt/=np.maximum(1.e-18,np.linalg.norm(tt,axis=1)[:,None]);d[:,11]=np.sign(d[:,11]);return d.astype('<f4')
def write(tier,groups,out):
 j={'asset':{'version':'2.0','generator':'Map001 D-ROAD_CURVE-001 / original work, reusable CC0 foundation 2026'},'scene':0,'scenes':[{'nodes':list(range(5))}],'nodes':[],'meshes':[],'buffers':[{'byteLength':0}],'bufferViews':[],'accessors':[],'materials':[]}
 chunks=bytearray();names=list(dict.fromkeys(n for ns in MATERIALS.values()for n in ns));j['materials']=[{'name':name}for name in names]
 def acc(a,kind,type_,target,pos=False):
  while len(chunks)%4:chunks.extend(b'\x00')
  a=np.ascontiguousarray(a);vi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':len(chunks),'byteLength':a.nbytes,'target':target});chunks.extend(a.tobytes());o={'bufferView':vi,'componentType':kind,'count':a.shape[0],'type':type_}
  if pos:o.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  i=len(j['accessors']);j['accessors'].append(o);return i
 for name,parts in groups:
  i=len(j['meshes']);j['nodes'].append({'name':name,'mesh':i});prim=[]
  for ix,(v,f)in enumerate(parts):
   attrs={key:acc(v[:,ls],5126,ty,34962,key=='POSITION')for key,ls,ty in [('POSITION',slice(0,3),'VEC3'),('NORMAL',slice(3,6),'VEC3'),('TEXCOORD_0',slice(6,8),'VEC2'),('TANGENT',slice(8,12),'VEC4'),('TEXCOORD_1',slice(12,14),'VEC2')]}
   ic=f.reshape(-1,1);dt,co=('<u2',5123)if len(v)<65536 else('<u4',5125);prim.append({'attributes':attrs,'indices':acc(ic.astype(dt),co,'SCALAR',34963),'material':names.index(MATERIALS[name][ix]),'mode':4})
  j['meshes'].append({'name':name+'Geometry','primitives':prim})
 while len(chunks)%4:chunks.append(0)
 j['buffers'][0]['byteLength']=len(chunks);jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);b=struct.pack('<III',0x46546C67,2,28+len(jb)+len(chunks))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(chunks),0x004e4942)+chunks
 p=out/('PalmerTurn-'+tier+'.glb');p.write_bytes(b);return [p.stat().st_size,hash(b)]
def main():
 a=argparse.ArgumentParser();a.add_argument('--foundation',required=True,type=Path);a.add_argument('--out',required=True,type=Path);k=a.parse_args();out=k.out;out.mkdir(exist_ok=True,parents=True);rep={'arc_radius_m':R,'end_angle_deg':math.degrees(PHI),'centerline_arc_m':R*PHI,'grid_end_centers_xz':[[4,0],[4.5,-4]],'expected_road_width_m':8,'expected_joint_width_m':12,'inputs':PINS,'tiers':{}}
 for tier,steps in [('Near',40),('Far',16)]:
  groups=[];diag={}
  for name,id,side in ROLES:
   ins=read(k.foundation/(id+'-'+tier+'.glb'));parts=[];rows=[]
   for raw,faces in ins:
    v,f,sk=subd(prep(raw,side,steps),faces,steps);d=warp(v);parts.append([v,d,f]);rows.append({'source_triangles':len(faces),'triangles':len(f),'vertices':len(v),'skipped_zero_cut_fans':sk['zero_cut_caps'],'bounds_m':[d[:,:3].min(axis=0).tolist(),d[:,:3].max(axis=0).tolist()],'max_unit_normal_error':float(abs(np.linalg.norm(d[:,3:6],axis=1)-1).max()),'max_tangent_normal_dot':float(abs(np.sum(d[:,3:6]*d[:,8:11],axis=1)).max())})
   parts,chart=add_charts(parts);diag[name]={'surfaces':rows,'uv2':chart};groups.append([name,parts]);print(tier,name,sum(x['triangles']for x in rows),flush=True)
  diag['glb_bytes_and_sha256']=write(tier,groups,out);rep['tiers'][tier]=diag
 (out/'geometry-register.json').write_text(json.dumps(rep,indent=2)+'\n')
if __name__=='__main__':main()
