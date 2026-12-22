"""Fit a lighter single-sided glTF patch. Regularize around steps before projecting tangent-space detail."""
from pathlib import Path
from scipy.spatial import Delaunay
from scipy.ndimage import gaussian_filter,maximum_filter
import numpy as np, json,struct,zlib,sys
from skin import png
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'relief'
dst=Path(sys.argv[2]) if len(sys.argv)>2 else root.parent/'transfer'
dst.mkdir(parents=True,exist_ok=False)
def load(name,count=1,precision=1):
    # Decode only the filter-zero raw maps produced by skin.py.
    d=(root/(name+'.png')).read_bytes();i=d.index(b'IDAT')
    n=struct.unpack('>I',d[i-4:i])[0]
    x,y=struct.unpack('>II',d[16:24])
    a=np.frombuffer(zlib.decompress(d[i+4:i+4+n]),np.uint8).reshape(y,-1)
    assert not a[:,0].any()
    t=a[:,1:].copy().view('>u2' if precision==2 else 'u1').reshape(y,x,count)
    return t[::-1].squeeze()
def unit(v):return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
with (root/'mesh.f32').open('rb') as f:
    shape=np.fromfile(f,dtype='<u4',count=2)
    h=np.fromfile(f,dtype='<f4').reshape(shape)
assert tuple(shape)==(901,1201) and json.loads((root/'model.json').read_text())['sample_shape']==[3601,4801]
def grid(x,y):
    U,V=np.meshgrid(x,y)
    return np.stack((U.ravel(),V.ravel()),axis=-1)
def lookup(q):
    idx=D.find_simplex(q)
    if np.any(idx<0):raise ValueError('sample outside mesh')
    T=D.transform[idx]
    b=np.einsum('ijk,ik->ij',T[:,:2,:],q-T[:,2,:])
    return D.simplices[idx],np.column_stack((b,1-b.sum(1))).astype('f')
def evaluate(p):
    tri,bary=lookup(p)
    return (values[tri]*bary).sum(1)
target=gaussian_filter(h,.64)
points=grid(np.arange(0,1201,24),np.arange(0,901,20))
q=grid(np.arange(0,1201,2),np.arange(0,901,2))
for limit in [1350,1850,1900,1950,2080,1550,1200,0]:
    D=Delaunay(points)
    values=target[points[:,1],points[:,0]]
    if not limit:break
    delta=np.abs(evaluate(q)-target[::2,::2].ravel()).reshape(451,601)
    ix=np.flatnonzero((delta==maximum_filter(delta,3))&(delta>.27))
    add=q[ix[np.argsort(delta.ravel()[ix])[-limit:]]]
    points=np.unique(np.vstack([points,add]),axis=0)
# A 2 mm candidate lattice can miss the deepest part of a narrow joint. Refit peak residuals at 1 mm.
full=grid(np.arange(1201),np.arange(901))
history=[]
for trial in range(5):
    errors=np.abs(evaluate(full)-h.ravel()).reshape(h.shape)
    history.append([len(points),float(errors.max())])
    idx=np.flatnonzero((errors==maximum_filter(errors,3))&(errors>2.6))
    if trial==4 or not len(idx):break
    points=np.unique(np.vstack((points,full[idx])),axis=0)
    D=Delaunay(points)
    values=target[points[:,1],points[:,0]]
    adjust=h[points[:,1],points[:,0]]-values
    values=values+np.sign(adjust)*np.maximum(0,np.abs(adjust)-1.45)
xyz=np.column_stack([points,values]).astype('f')
tris=D.simplices
normal=np.zeros_like(xyz)
a,b,c=xyz[tris].transpose(1,0,2)
norms=np.cross(b-a,c-a)
assert np.all(norms[:,2]>0)
for i in range(3):np.add.at(normal,tris[:,i],norms)
normal=unit(normal)
tangent=unit(np.stack([normal[:,2],np.zeros(len(normal)), -normal[:,0]],axis=1))
assert np.abs((normal*tangent).sum(1)).max()<1e-5
UV=points/[1200,900]
UV[:,1]=1-UV[:,1]
assert len(points)<65536
err=errors.ravel()
print('transfer',len(points),len(tris),np.percentile(err,[50,95,100]),flush=True)
# Sample the source records at 2 texels/mm and bake the residual in the local tangent frame.
# Pixel centers lie between source samples. Apply an area kernel with half weight at either end.
def filtered(a):
    s=a.astype('f')
    return (s[1::2,1::2]*4+2*(s[0:-1:2,1::2]+s[2::2,1::2]+s[1::2,0:-1:2]+s[1::2,2::2])+s[0:-1:2,0:-1:2]+s[2::2,0:-1:2]+s[0:-1:2,2::2]+s[2::2,2::2])/16
def quant(a):return np.rint(np.clip(a,0,255)).astype('u1')
srgb=load('fired-clay',3).astype('f')/255
linear=np.where(srgb<=.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
rgb=filtered(linear)
png(dst/'base.png',quant(255*np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)))
del srgb,rgb,linear
mr=quant(filtered(load('roughness')))
png(dst/'surface.png',np.stack([np.full_like(mr,255),mr,np.zeros_like(mr)],axis=-1))
phys=load('elevation',1,2).astype('f')*(40/65535)-20
soft=gaussian_filter(phys,.58)
dy,dx=np.gradient(soft,.25)
sx,sy=filtered(dx),filtered(dy)
del phys,soft,dx,dy
bake=np.zeros((1800,2400,3),dtype='u1')
clips=0
for j in range(0,1800,50):
    p=grid((np.arange(2400)+.5)*.5,(np.arange(j,j+50)+.5)*.5)
    cells,b=lookup(p)
    def interpolate(a):return unit((a[cells]*b[...,None]).sum(1))
    n=interpolate(normal);v=interpolate(tangent);u=unit(np.cross(n,v))
    v=np.cross(u,n)
    goal=unit(np.column_stack([-sx[j:j+50].ravel(),-sy[j:j+50].ravel(),np.ones(len(p),dtype='f')]))
    nt=np.stack([(goal*axis).sum(1) for axis in (v,u,n)],axis=1)
    clips+=int((nt[:,2]<.01).sum());nt[:,2]=np.maximum(nt[:,2],.01)
    bake[j:j+50]=quant(127.5*(unit(nt).reshape(50,2400,3)+1))
png(dst/'normal.png',bake)
doc={'asset':{'version':'2.0','generator':'Depot relief transfer 1'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'Depot • fired clay'}],'accessors':[],'bufferViews':[],'images':[],'textures':[],'samplers':[{'wrapS':33071,'wrapT':33071,'magFilter':9729,'minFilter':9987}]}
buf=bytearray()
def view(data,target=None):
    v=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
    if target:v['target']=target
    doc['bufferViews'].append(v)
    buf.extend(data);buf.extend(b'\x00'*(-len(buf)%4));return len(doc['bufferViews'])-1
def acc(a,idx=False,pos=False):
    a=np.array(a,dtype='<u2' if idx else '<f4')
    v=dict(bufferView=view(a.tobytes(),34963 if idx else 34962),componentType=5123 if idx else 5126,count=len(a),type='SCALAR' if idx else 'VEC'+str(a.shape[1]))
    if pos:v.update(min=a.min(0).tolist(),max=a.max(0).tolist())
    doc['accessors'].append(v);return len(doc['accessors'])-1
attrs=dict(POSITION=acc(xyz*.001,pos=True),NORMAL=acc(normal),TANGENT=acc(np.column_stack((tangent,np.ones(len(tangent))))),TEXCOORD_0=acc(UV))
doc['meshes']=[dict(primitives=[dict(indices=acc(tris.ravel(),True),attributes=attrs,material=0)])]
for name in ['base','normal','surface']:
    doc['textures'].append(dict(sampler=0,source=len(doc['images'])))
    doc['images'].append(dict(name=name,mimeType='image/png',bufferView=view((dst/(name+'.png')).read_bytes())))
doc['materials']=[dict(name='Fired clay and mortar',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2),metallicFactor=0),normalTexture=dict(index=1))]
doc['buffers']=[dict(byteLength=len(buf))]
s=json.dumps(doc,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
(dst/'Depot-Relief.glb').write_bytes(struct.pack('<4sIIII',b'glTF',2,len(s)+len(buf)+28,len(s),0x4e4f534a)+s+struct.pack('<II',len(buf),0x004e4942)+buf)
result=dict(refinement_history=history,vertices=len(points),triangles=len(tris),triangle_reduction_pct=round(100*(1-len(tris)/2160000),2),abs_height_error_mm={name:round(float(v),4) for name,v in zip(['median','p95','max'],np.percentile(err,[50,95,100]))},normal_hemisphere_clamps=clips,texels=2400*1800)
(dst/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
