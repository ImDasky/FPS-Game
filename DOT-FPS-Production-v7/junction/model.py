"""Generate the model-space contact and proxy specification. All distances in mm."""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text('utf8'))
def dump(p,q):p.write_text(json.dumps(q,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf8')
def recipe():return read(P/'recipe.json')
def base():return read(P.parent/'tools/example/geometry.json')
def build(r=None,b=None):
    r=recipe() if r is None else r;b=base() if b is None else b
    L,R,H=b['clear_mm'];W,Z=b['size_mm'];D=b['proxy_y_mm'][1]
    f=r['frame'];g=r['joint'];a=L-f-g;c=R+f+g;top=H+f+g
    parts=[];studs=[]
    def box(key,k,lo,hi,finish,edge=0):
        parts.append(dict(id=key,role=k,lo=lo,hi=hi,finish=finish,bevel=edge))
    for n,x1,x2 in [('L',0,a),('R',c,W-20)]:
        box('support.'+n,'backing',[x1,20,0],[x2,D,Z],'bed')
    box('support.H','backing',[a,20,top],[c,D,Z],'bed')
    box('support.turn','backing',[W-D,D,0],[W-20,r['turn'],Z],'bed')
    # Cut edges close the space from the exposed bedding to the backing.
    for k,xmin,xmax in [('L',0,L),('R',R,W)]:
        box('base.'+k,'plinth',[xmin,0,r['floor']],[xmax,D,0],'slate',.3)
    box('base.turn','plinth',[W-D,D,r['floor']],[W,r['turn'],0],'slate')
    for k,x,s in [('L',L,-1),('R',R,1)]:
        def strip(id,knd,u,v,y0,y1,z0,z1,m,e=0):
            u,v=sorted([x+s*u,x+s*v]);box(k+'.'+id,knd,[u,y0,z0],[v,y1,z1],m,e)
        strip('arrise','edge',f+g,f+g+8,0,20,0,top,'bed')
        strip('core','liner',0,f,0,D,0,H,'blue',.65)
        strip('lip','face',17,f,-13,0,0,H,'blue',1.9)
        strip('rear','return',15,f,D,D+6,0,H,'blue',1.2)
        strip('weld','fillet',15,17,-4,0,0,H,'edge',.7)
        strip('joint','seal',f,f+g,0,12,0,top,'caulk',.9)
        strip('back','foam',f,f+g,12,32,0,top,'foam')
        strip('seal2','seal',f,f+g,D-12,D,0,top,'caulk',.8)
        strip('boot','wear',17,f,-17,-13,7,337,'guard',1)
        strip('rub','guard',6,15,-5,0,18,H-4,'rubber',.75)
        for i,z in enumerate(r['anchors']):
            studs.append(dict(id=f'{k}.stud.{i}',host=k+('.boot' if z<337 else '.lip'),xyz=[x+s*53,-17 if z<337 else -13,z],axis=[0,-1,0],radius=12))
            strip('packer'+str(i),'shim',f,f+g,50,145,z-25,z+25,'edge')
    box('H.core','liner',[L-f,0,H],[R+f,D,H+f],'blue',.65)
    box('H.face','face',[L-f,-13,H+17],[R+f,0,H+f],'blue',2)
    box('H.rear','return',[L-f,D,H+15],[R+f,D+6,H+f],'blue',1)
    box('H.rub','guard',[L,-5,H+6],[R,0,H+15],'rubber',.75)
    for side,x1,x2 in [('L',L-f,L),('R',R,R+f)]:
        box(side+'.cap','face',[x1,-13,H],[x2,0,H+17],'blue',.9)
    box('H.edge','edge',[a,0,top],[c,20,top+8],'bed')
    for n,y0,y1,mat in [('joint',0,12,'caulk'),('back',12,32,'foam'),('seal2',D-12,D,'caulk')]:
        box('H.'+n,'seal' if mat=='caulk' else 'foam',[L-f,y0,H+f],[R+f,y1,top],mat,.8)
    # Crown and outlet coordinates sit above the protected view.
    box('flashing.back','flash',[a-52,-9,top+23],[c+52,0,top+139],'blue',1)
    box('flashing.bed','flash',[a-52,-105,top+18],[c+52,0,top+23],'edge',1.25)
    box('flashing.fold','flash',[a-52,-110,top-18],[c+52,-105,top+23],'guard',1.4)
    for side,x0 in [('L',a-52),('R',c+47)]:
        box('flashing.'+side,'dam',[x0,-105,top+23],[x0+5,-9,top+58],'blue',1)
    box('threshold','floor',[L,0,r['floor']],[R,D,0],'edge',.4)
    # The sloping piece ends at the front plane of the clear prism.
    ramp=dict(id='sill',span=[L,R],yz=[[0,0],[-r['nose'],r['toe']],[-r['nose'],r['floor']],[0,r['floor']]])
    sockets=[dict(id=s,xyz=[x,r['port_y'],top-14],open=s==r['side']) for s,x in [('L',L+r['inset']),('R',R-r['inset'])]]
    colliders=[dict(id='proxy.'+str(i),lo=[x,0,z],hi=[u,D,v]) for i,(x,z,u,v) in enumerate(b['slabs_xz'])]
    colliders.append(dict(id='proxy.turn',lo=[W-D,D,0],hi=[W,r['turn'],Z]))
    return dict(recipe=r,clear=b['clear_mm'],rough=[a,c,top],extent=[W,D,Z],parts=parts,studs=studs,sockets=sockets,ramp=ramp,colliders=colliders)
def drain(m):
    r=m['recipe'];p=m['ramp']['yz']
    if p[0]!=[0,0] or not p[1][1]<0 or not p[1][0]<0 or not p[1][1]>p[2][1]:raise ValueError('Bad slope or folded toe')
    hits=[]
    for s in m['sockets']:
        if not s['open']:continue
        x,y,z=s['xyz']
        if p[1][0]<=y<=0 and m['ramp']['span'][0]<=x<=m['ramp']['span'][1]:
            hit='sill';h=y*p[1][1]/p[1][0];exit_y=p[1][0]
        else:hit='apron';h=r['floor'];exit_y=y
        hits.append(dict(source=s['id'],receiver=hit,hit=[x,y,h],foot=[x,exit_y,r['floor']],drop=z-h))
    return hits
if __name__=='__main__':
    folder=P/'lab'/'data';folder.mkdir(exist_ok=True)
    dump(folder/'model.json',build())
    dump(folder/'drain.json',{name:drain(build(dict(recipe(),**v))) for name,v in {'normal':{},'swap':{'side':'R'},'sealed':{'side':'off'},'short':{'nose':60},'long':{'nose':220}}.items()})
