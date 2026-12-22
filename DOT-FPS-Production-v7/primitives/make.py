"""Original procedural scalar fields and closed metrology fixtures. Requires NumPy.
Run in a fresh output folder. No source images are loaded. All dimensions are chosen.
"""
from pathlib import Path
from argparse import ArgumentParser
import numpy as np
import json, struct, zlib, hashlib,sys

HOME=Path(__file__).resolve().parent
def load():
    return json.loads((HOME/'recipe.json').read_text())
def write_json(path,v):
    path.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def check(ok,msg):
    if not ok:raise ValueError(msg)
def easing(a):
    t=np.clip(a,0,1)
    return t*t*(3-2*t)
def packet(name,data):
    return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
def encode(data):
    # One unsigned linear data channel. Rows start at minimum Y. No color profile.
    a=np.rint(data*65535).astype('>u2')
    rows=b''.join(b'\0'+r.tobytes() for r in a)
    h,w=data.shape
    return b'\x89PNG\r\n\x1a\n'+packet(b'IHDR',struct.pack('>IIBBBBB',w,h,16,0,0,0,0))+packet(b'IDAT',zlib.compress(rows,6))+packet(b'IEND',b'')
def layout(u,v):
    # Coordinates measured in tile widths. 8 columns, 16 courses.
    j=np.floor(16*v)
    k=u*8-(j%2)*0.5
    i=np.floor(k)
    a,b=k%1,(v*16)%1
    d=np.minimum(np.minimum(a,1-a)*200,np.minimum(b,1-b)*100)-5
    return (j%16)*8+i%8,d
def field(u,v,seed):
    rng=np.random.default_rng(seed)
    acc=np.zeros_like(u,dtype=float)
    for k,amp in [(3,1),(7,.48),(16,.22),(32,.09)]:
        x,y=u*k,v*k
        ix,iy=np.floor(x).astype(int),np.floor(y).astype(int)
        a,b=easing(x-ix),easing(y-iy)
        q=rng.random((k,k))
        line=lambda j: (1-a)*q[(iy+j)%k,ix%k]+a*q[(iy+j)%k,(ix+1)%k]
        acc+=amp*((1-b)*line(0)+b*line(1))
    return acc/1.79
def chip(x,y,p):
    # x along the edge about the pivot, y inward in mm. Positive cut amount.
    a,b=x/(p['length_mm']/2),y/p['reach_mm']
    left=1.32*(a+1)-.36*b
    right=1.62*(1-a)-.72*b
    inner=1.18*(1-b)-.22*a
    flank=1.03+.28*a-.26*b
    facet=np.minimum(np.minimum(left,right),np.minimum(inner,flank))
    rough=.021*np.sin(20*a+9*b)*np.sin(12*a-21*b)
    return np.where(b>=0,np.clip(facet+rough,0,1),0)
def plateaus(u,v,seed,count,low,high):
    # Periodic ellipses. Taper tails and combine using max.
    result=np.zeros_like(u,dtype=float)
    rng=np.random.default_rng(seed)
    for _ in range(count):
        x,y=rng.uniform(0,1,2)
        a=rng.uniform(low,high)
        b=a*rng.uniform(.44,.96)
        angle=rng.uniform(0,np.pi)
        dx,dy=(u-x+.5)%1-.5,(v-y+.5)%1-.5
        p=dx*np.cos(angle)+dy*np.sin(angle)
        q=-dx*np.sin(angle)+dy*np.cos(angle)
        r=(p/a)**2+(q/b)**2
        result=np.maximum(result,rng.uniform(.38,1)*easing(1-r))
    return result
def arrays(c):
    n,seed=c['samples'],c['seed']
    check(n>=128 and n%16==0,'Test domain requires a multiple of 16 >=128')
    u,v=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n)
    ids,d=layout(u,v)
    s=field(u,v,seed)
    ridge=np.clip(1-np.abs(2*u-1),0,1)
    quarter=1-np.sqrt(np.maximum(0,1-(1-ridge)**2))
    cut=chip((u-.5)*48,(v-.125)*24,c['chip'])
    streak=np.zeros_like(u)
    for start,width,reach in [(.22,.016,.74),(.36,.009,.56),(.61,.035,.86),(.72,.012,.34)]:
        drift=.012*np.sin(11*v+start*24)+.018*v
        val=np.exp(-((u-start-drift)/(width*(1.1-.5*v)))**2)
        streak=np.maximum(streak,val*easing((reach-v)/.14)*easing((v-.06)/.05))
    t=(v-.08)/.84
    half=.325*np.power(np.maximum(0,np.sin(np.pi*np.clip(t,0,1))),.82)*(1.1-.23*t)
    a=u-.5-.05*np.sin(np.pi*t)
    leaf=easing((half*(1+.045*np.sin(31*t))-np.abs(a))*n/1.6)
    ribs=.38+.30*np.exp(-(a/.013)**2)+.20*np.exp(-(np.sin(np.pi*(8*t-3*np.abs(a)))/.22)**2)
    feed=.5+.5*np.sin(2*np.pi*(24*v+.07*np.sin(2*np.pi*u*2)))
    vals=[
      ('01_cell_ids',ids/127,1600,1600,'round(value × 127) gives cell 0–127. Nearest reads only.','wrap'),
      ('01_face',(d>0)*1.,1600,1600,'One is unit face, zero is joint.','wrap'),
      ('02_variation',s,300,300,'Unitless placement weight.','wrap'),
      ('03_roundover',quarter,12,12,'Normalized test cross-section, maximum recess at each boundary.','clamp'),
      ('04_joint',1-easing((np.abs(u-.5)*32-3)/4),32,32,'Subtract up to 2 mm in this profile experiment.','clamp'),
      ('05_edge',((d>0)&(d<=12))*1.,1600,1600,'Eligibility on clay within 12 mm of a joint.','wrap'),
      ('06_pores',plateaus(u,v,seed+11,270,.005,.027),12,12,'Recess weights for an independent fine layer.','wrap'),
      ('07_chip',cut,48,24,'Subtract normalized depth × recipe depth. Pivot (0.5,0.125).','zero'),
      ('07_exposure',easing(cut/.15),48,24,'Hypothetical freshly exposed region derived from the cut.','zero'),
      ('08_runoff',streak*(.58+.42*s),280,480,'Hypothetical downward streak, y increases downward.','zero'),
      ('09_inclusions',plateaus(u,v,seed+19,64,.012,.068),80,80,'One is strong inclusion influence.','wrap'),
      ('10_feed',feed,12,12,'One is crest. Grooves parallel to U, 0.5 mm pitch.','wrap'),
      ('11_leaf',leaf,50,80,'Blade coverage, root at minimum V.','zero'),
      ('11_veins',ribs*leaf,50,80,'Synthetic relief weight clipped to blade.','zero')]
    return {key:(a.astype('<f4'),w,h,sem,wrap) for key,a,w,h,sem,wrap in vals}
def block(c,length,amp=1):
    # Build a closed sample with a planar back and identical boundary topology.
    depth,height,pitch=(c[k] for k in ('block_depth_mm','block_height_mm','mesh_pitch_mm'))
    check(all(np.isclose(s/pitch,round(s/pitch)) for s in (length,depth)),'Pitch must divide face extents')
    x=np.linspace(0,length,round(length/pitch)+1)
    y=np.linspace(0,depth,round(depth/pitch)+1)
    X,Y=np.meshgrid(x,y)
    D=chip(X-length/2,Y,c['chip'])*c['chip']['depth_mm']*amp
    check(np.min(height-D)>0,'Through cut')
    verts=list(zip(X.ravel(),Y.ravel(),(height-D).ravel()))
    ny,nx=X.shape
    faces=[]
    for j in range(ny-1):
        for i in range(nx-1):
            a=j*nx+i
            faces.extend([(a,a+1,a+nx+1),(a,a+nx+1,a+nx)])
    ii=np.arange(ny*nx).reshape(ny,nx)
    rim=np.concatenate([ii[0,:-1],ii[:-1,-1],ii[-1,:0:-1],ii[:0:-1,0]])
    below=len(verts)
    verts.extend([(verts[a][0],verts[a][1],0.) for a in rim])
    mid=len(verts)
    verts.append((length/2,depth/2,0.))
    for j,a in enumerate(rim):
        k=(j+1)%len(rim)
        faces.extend([(a,below+j,below+k),(a,below+k,rim[k]),(mid,below+k,below+j)])
    return np.array(verts),np.array(faces,dtype=int)
def validate_mesh(v,f):
    tri=v[f]
    cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    check(np.min(np.linalg.norm(cross,axis=1))>1e-10,'zero-area triangle')
    edges=set()
    for a,b,c in f.tolist():
        for i,j in ((a,b),(b,c),(c,a)):
            check((i,j) not in edges,'duplicate directed edge')
            edges.add((i,j))
    check(all((j,i) in edges for i,j in edges),'open boundary or flipped winding')
    vol=float((tri[:,0]*cross).sum()/6)
    check(vol>0,'negative volume')
    return vol
def make(out,c):
    check(not out.exists(),'Choose a fresh output directory')
    data=arrays(c)
    out.mkdir(parents=True)
    report={'scope':c['scope'],'recipe':c,'numpy':np.__version__,'python':sys.version.split()[0],
            'axes':'Texture first row V=0. Object positions in mm. OBJ coordinates X right, Y inward, Z up.','samples':[],'meshes':[]}
    for key,(a,w,h,sem,wrap) in data.items():
        check(np.all(np.isfinite(a)) and a.min()>=0 and a.max()<=1 and a.max()>a.min(),key+' bad range')
        np.save(out/(key+'.npy'),a,allow_pickle=False)
        (out/(key+'.png')).write_bytes(encode(a))
        report['samples'].append(dict(id=key,width_mm=w,height_mm=h,semantic=sem,border=wrap,minimum=float(a.min()),maximum=float(a.max()),mean=float(a.mean())))
    for label,length,gain in [('control',c['test_edge_lengths_mm'][0],0),('jamb',c['test_edge_lengths_mm'][0],1),('step',c['test_edge_lengths_mm'][1],1)]:
        v,f=block(c,length,gain);vol=validate_mesh(v,f)
        with (out/(label+'.obj')).open('w',encoding='ascii') as dst:
            dst.write('# Units mm, Z up. No material or collision.\n')
            np.savetxt(dst,v,fmt='v %.8f %.8f %.8f')
            np.savetxt(dst,f+1,fmt='f %d %d %d')
        report['meshes'].append(dict(id=label,extent_mm=np.ptp(v,axis=0).tolist(),vertices=len(v),triangles=len(f),removed_mm3=float(np.prod(np.ptp(v,axis=0))-vol)))
    report['checksums']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}
    write_json(out/'manifest.json',report)
    print('Produced',len(data),'field pairs and',len(report['meshes']),'closed fixtures in',out)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--recipe',type=Path,default=HOME/'recipe.json')
    a=p.parse_args()
    make(a.folder,json.loads(a.recipe.read_text()))
