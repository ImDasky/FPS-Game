"""03.2 hierarchy and typed evidence. The planner never calls an editor or a worker."""
from pathlib import Path
import json,numpy as np
from PIL import Image
from quality import digest,require,num
from .signals import channels,membership,lin
P=Path(__file__).resolve().parent

def hierarchy():
    phases={};cards={};stocks={}
    for line in (P/'steps.txt').read_text('utf8').splitlines():
        if line.startswith('@'):
            key,lane,title,deps,files,human,bad,topic=line[1:].split('|')
            phases[key]=dict(key=key,lane=lane,title=title,deps=deps.split(),files=files,human=human=='H',reject=bad,topic=topic,cards=[])
        elif line:
            title,action,proof=line.split('|')
            seq=phases[key]['cards'];cid='03.2/'+key+'/'+str(len(seq)+1).zfill(2)
            cards[cid]=dict(id=cid,title=title,procedure=action,evidence=proof)
            seq.append(cid)
    for line in (P/'stock.txt').read_text('utf8').splitlines():
        if line.startswith('@'):
            f,n=line[1:].split('|');stocks[f]={'name':n}
        elif line:
            topic,action=line.split('|')
            stocks[f][topic]=action
    return phases,cards,stocks

def extend(rows,f,bp,add):
    phases,_,stocks=hierarchy();stock=stocks[f]
    key=lambda st:f+'.'+st
    for st,p in phases.items():
        deps=[key(k) for k in p['deps']]
        if st=='r_mix' and bp:deps+=['B04','B05','B06','B07']
        questions={'r_capture':[key('RESPONSE'),key('LOBE')],'r_ids':[key('STACK')],'r_event':[key('CHANGE')]}.get(st,[])
        if f=='brick':
            if st=='r_pigment':questions+=['Q07']
            if st=='r_relief':questions+=['R06']
        action=stock.get(p['topic'],'Use the approved '+stock['name']+' specimen. '+p['title']+'.')
        add(key(st),'03.2 • '+p['title'],p['lane'],deps,action,p['files'],p['reject'],family=f,questions=questions,human=p['human'],cards=list(p['cards']))
    if bp:
        for k,source in [('B04','r_ids'),('B05','r_relief'),('B06','r_pigment'),('B07','r_lobe')]:
            rows[k]['requires'].append(key(source))
    rows[key('finish')]['requires'].append(key('r_pack'))
    rows[key('finish')]['human']=True
    rows[key('finish')]['title']='03.2 • Review the authored package'
    rows[key('repeat')]['requires'].append(key('r_runtime'))
    rows[key('decision')]['requires'].append(key('r_encounter'))
    rows[key('basis')]['questions'].remove(key('RESPONSE'))

def read(path):return json.loads(path.read_text('utf8'))
def limits(c):
    for key in ['profile','basis','tier','platform','renderer','rig','receiver','uv','exposure_id']:
        require(isinstance(c[key],str) and c[key].strip(),'Missing '+key)
    for key in ['rgb_max','data_max','normal_deg','angular_abs','mip_abs','gpu_ms','resident_mib','shimmer_max']:
        require(num(c[key]) and c[key]>=0,'Bad budget '+key)
    require(c['rgb_max']<=1 and c['data_max']<=1 and c['normal_deg']<180,'Bad normalized budget')
    owners=c['owners']
    require(isinstance(owners,dict) and owners and all(k and type(v) is int and v in (0,1) for k,v in owners.items()),'Owners must declare conductor or dielectric')
    for k in ['fit','held_out']:
        require(isinstance(c[k],list) and all(isinstance(j,str) and j.strip() for j in c[k]) and len(c[k])==len(set(c[k])),'Duplicate or blank probe ID')
    require(len(c['fit'])>=2 and len(c['held_out'])>=1 and not set(c['fit'])&set(c['held_out']),'Missing disjoint holdout')
    require(c['normal_convention']=='+Y' and c['packing']=='film-r-m' and c['color']=='sRGB','Wrong interchange convention')
    return c
def load(p):
    with np.load(p,allow_pickle=False) as q:return {k:q[k] for k in q.files}
def validate_signal(a,c):
    channels(a)
    require(list(a['labels'])==list(c['owners']),'Owner order or identity mismatch')
    membership(a['weights'],list(c['owners'].values()),a['metallic'])
    allow=a['allowed'];wet=a['absorbed']
    require(allow.dtype.kind=='b' and allow.shape==wet.shape==a['film'].shape,'Missing eligibility')
    require(np.isfinite(wet).all() and wet.min()>=0 and wet.max()<=1 and not wet[~allow].any(),'Moisture outside permission')
    require(a['film_allowed'].dtype.kind=='b' and a['film_allowed'].shape==wet.shape and not a['film'][~a['film_allowed']].any(),'Film outside permission')
def compare(a,b,c):
    channels(a);channels(b)
    require(a['base'].shape==b['base'].shape,'Changed registration')
    err={k:float(abs(a[k]-b[k]).max()) for k in ('base','roughness','metallic','film')}
    dot=(a['normal']*b['normal']).sum(axis=2)/(np.linalg.norm(a['normal'],axis=2)*np.linalg.norm(b['normal'],axis=2))
    err['normal_deg']=float(np.degrees(np.arccos(np.clip(dot.min(),-1,1))))
    require(err['base']<=c['rgb_max'] and max(err[k] for k in ['roughness','metallic','film'])<=c['data_max'] and err['normal_deg']<=c['normal_deg'],'Exceeded channel tolerance '+str(err))
    return err
def unpack(files):
    def rgb(slot):
        with Image.open(files[slot]) as im:
            require(im.format=='PNG' and im.mode=='RGB','Expected RGB PNG')
            return np.asarray(im,dtype='f')[::-1]/255
    p=rgb('pack_png');n=rgb('normal_png')*2-1
    require(np.max(abs(np.linalg.norm(n,axis=2)-1))<.008,'Non-unit encoded normal')
    return dict(base=lin(rgb('base_png')),normal=n/np.linalg.norm(n,axis=2,keepdims=True),film=p[...,0],roughness=p[...,1],metallic=p[...,2])
def check_angles(c,r):
    ids=c['fit']+c['held_out'];vals=r['samples']
    require(r['rig']==c['rig'] and r['exposure_id']==c['exposure_id'] and r['space']=='scene_linear','Inconsistent rig')
    require(len(vals)==len(ids) and set(x['id'] for x in vals)==set(ids),'Incomplete view list')
    seen=set()
    for x in vals:
        require(num(x['angle_deg']) and 0<=x['angle_deg']<90,'Invalid angle')
        seen.add(x['angle_deg'])
        a,b=x['reference'],x['observed']
        require(len(a)==len(b)==3 and all(num(t) and t>=0 for t in a+b),'Invalid radiance')
        require(max(abs(u-v) for u,v in zip(a,b))<=c['angular_abs'],'Failed angle '+x['id'])
    require(len(seen)>=3,'No angular variation')
def check_mips(c,r):
    require(r['space']=='scene_linear','Wrong mip domain')
    levels=r['levels'];phases=r['phases']
    require(all(type(i) is int and i>=0 for i in levels) and all(num(i) and 0<=i<1 for i in phases),'Bad level or phase')
    require(len(set(levels))==len(levels)>=2 and len(set(phases))==len(phases)>=2,'Insufficient level or phase coverage')
    need={(a,b) for a in levels for b in phases}
    for row in r['runs']:
        k=row['level'],row['phase']
        require(k in need,'Unknown or duplicate mip cell');need.remove(k)
        require(num(row['peak_error']) and 0<=row['peak_error']<=c['mip_abs'],'Mip exceeds budget')
        require(num(row['shimmer']) and 0<=row['shimmer']<=c['shimmer_max'] and row['leaks']==0,'Instability or leak')
    require(not need,'Skipped mip case')
def validate(stage,f,files,paths):
    prior=lambda st,k:paths[f+'.'+st][k]
    if stage=='r_contract':
        c=limits(read(files['contract']))
        require(c['family']==f and c['form_sha256']==digest(prior('form','depth')),'Wrong geometry or family')
        return
    c=read(prior('r_contract','contract'))
    if stage=='r_capture':view_reference(read(files['series']),c)
    if stage=='r_mix':validate_signal(load(files['signal']),c)
    if stage in ('r_angles','r_runtime'):
        r=read(files['angular' if stage=='r_angles' else 'runtime'])
        check_angles(c,r)
        require(view_reference(read(prior('r_capture','series')),c)==view_reference(r,c),'Capture baseline changed')
        if stage=='r_angles':
            frame_change(files['candidate_frame'],files['rejected_frame'])
        require(r['signal_sha256']==digest(prior('r_mix','signal')),'Mismatched authoring signal')
        if stage=='r_runtime':
            engine=read(prior('cook','engine_manifest'))
            require(r['build']==engine['build'] and r['platform']==c['platform']==engine['platform'] and r['tier']==c['tier'] and r['renderer']==c['renderer'],'Mismatched receiving build')
            require(r['bundle_sha256']==digest(prior('r_pack','bundle')) and r['readback_sha256']==digest(files['readback']),'Stale import or readback')
            for k in ('gpu_ms','resident_mib'):require(num(r[k]) and 0<=r[k]<=c[k],'Over runtime budget '+k)
            original=read(prior('r_angles','angular'))
            truth=lambda v:{x['id']:(x['angle_deg'],x['reference']) for x in v['samples']}
            require(truth(original)==truth(r),'Reference moved after authoring')
            compare(load(prior('r_mix','signal')),load(files['readback']),c)
            check_mips(c,r['mips'])
    if stage=='r_filter':check_mips(c,read(files['pyramid']))
    if stage=='r_pack':
        b=read(files['bundle'])
        require(b['signal_sha256']==digest(prior('r_mix','signal')),'Stale signal')
        for k,v in [('base_png','sRGB'),('normal_png','linear +Y'),('pack_png','linear film-r-m')]:
            require(b[k]['sha256']==digest(files[k]) and b[k]['encoding']==v,'Bad binding '+k)
        compare(load(prior('r_mix','signal')),unpack(files),c)

def frame_change(first,second):
    with Image.open(first) as a,Image.open(second) as b:
        require(a.format==b.format=='PNG' and a.size==b.size,'Unmatched image pair')
        x,y=(np.asarray(i.convert('RGB'),dtype='f') for i in (a,b))
    require(np.any(x!=x[0,0]) and np.any(y!=y[0,0]),'Blank plate')
    error=abs(x-y)
    require(np.any(error>0),'Identical pixels in known active comparison')
    return dict(mean_code_delta=float(error.mean()),changed_fraction=float((error.max(axis=2)>0).mean()))

def view_reference(data,c):
    require(data['rig']==c['rig'] and data['exposure_id']==c['exposure_id'] and data['space']=='scene_linear','Wrong capture setup')
    d={v['id']:(v['angle_deg'],v['reference']) for v in data['samples']}
    require(len(d)==len(data['samples']) and set(d)==set(c['fit']+c['held_out']),'Missing registered view')
    require(all(num(a) and 0<=a<90 and len(rgb)==3 and all(num(t) and t>=0 for t in rgb) for a,rgb in d.values()),'Invalid registered value')
    require(len(set(a for a,rgb in d.values()))>=3,'Duplicate angle set')
    return d
