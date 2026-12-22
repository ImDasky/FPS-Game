"""Numerical witnesses in physical coordinates. A diagnostic cannot issue an art decision."""
from pathlib import Path
import numpy as np, json, hashlib
from scipy.ndimage import gaussian_filter
def require(ok,why):
    if not ok:raise ValueError(why)
def num(x):return type(x) in (int,float) and np.isfinite(x)
def policy(c):
    require(isinstance(c,dict) and c.get('basis') and c.get('units')=='mm','Missing basis or units')
    require(num(c.get('pitch')) and c['pitch']>0 and num(c.get('filter_mm')) and c['filter_mm']>=c['pitch'],'Sampling scale')
    require(num(c.get('sample_error_limit_pct')) and c['sample_error_limit_pct']>=0,'Declare a sampling error budget')
    require(c.get('zones') and isinstance(c['zones'],dict),'Missing zones')
    for name,z in c['zones'].items():
        require(name.isidentifier() and name not in ('depth','pitch') and z.get('role') in ('feature','quiet'),'Bad zone name or role')
        for band in ['relief','broad','fine']:
            lo,hi=z[band]
            require(num(lo) and num(hi) and 0<=lo<=hi,'Bad '+band+' interval')
        if z['role']=='feature':require(z['broad'][0]>0,'Feature needs a broad form minimum')
        for key in ['p95_error','peak_error','tilt_limit_deg']:
            require(num(z.get(key)) and z[key]>=0,'Bad limit '+key)
        require(z['p95_error']<=z['peak_error'],'Inconsistent transfer limits')
    return c
def read_surface(path,c):
    with np.load(path,allow_pickle=False) as f:
        require(set(f.files)=={'depth','pitch',*c['zones']},'Channel contract')
        h=f['depth']
        require(h.ndim==2 and min(h.shape)>=8 and h.dtype.kind=='f' and np.isfinite(h).all(),'Bad depth field')
        require(f['pitch'].shape==() and np.isclose(f['pitch'].item(),c['pitch'],atol=1e-9,rtol=0),'Changed pitch')
        zones={k:f[k] for k in c['zones']}
        for mask in zones.values():require(mask.shape==h.shape and mask.dtype.kind=='b' and mask.sum()>=64,'Bad zone')
        return h,zones
def measure(h,mask,pitch,sigma_mm):
    z,x=np.nonzero(mask)
    A=np.stack((x*pitch,z*pitch,np.ones(len(z))),axis=1)
    y=h[mask];coeff,_,rank,_=np.linalg.lstsq(A,y,rcond=None)
    require(rank==3,'Degenerate plane')
    err=y-A@coeff
    plane_residual=np.zeros_like(h,dtype=float);plane_residual[mask]=err
    low=gaussian_filter(plane_residual,sigma_mm/pitch)[mask]/np.maximum(gaussian_filter(mask.astype(float),sigma_mm/pitch)[mask],1.e-8)
    span=lambda a:float(np.diff(np.percentile(a,[5,95]))[0])
    return dict(relief=span(err),broad=span(low),fine=span(err-low),tilt_deg=float(np.degrees(np.arctan(np.hypot(*coeff[:2])))))
def inspect(c,master,other=None):
    policy(c)
    a,masks=read_surface(master,c)
    if other is not None:
        b,comparison=read_surface(other,c)
        require(b.shape==a.shape and all(np.array_equal(v,comparison[k]) for k,v in masks.items()),'Registration or ROI changed')
    report={};bad=[]
    for k,m in masks.items():
        lim=c['zones'][k]
        r=measure(a if other is None else b,m,c['pitch'],c['filter_mm'])
        for key in ['relief','broad','fine']:
            if not lim[key][0]<=r[key]<=lim[key][1]:bad.append(k+'.'+key)
        if r['tilt_deg']>lim['tilt_limit_deg']:bad.append(k+'.tilt')
        if other is not None:
            delta=np.abs(a[m].astype(float)-b[m])
            for label,p in [('p95_error',95),('peak_error',100)]:
                r[label]=float(np.percentile(delta,p))
                if r[label]>lim[label]:bad.append(k+'.'+label)
        report[k]=r
    return {'results':report,'failures':bad}
def comparison(record):
    """Identical lighting per A/B pair and opposite direction for two neutral witnesses."""
    for key in ('camera','units','exposure','receiver','specimen'):
        valid=num(record.get(key)) if key=='exposure' else bool(record.get(key))
        require(valid and all(p.get(key)==record[key] for p in record['passes']),'Mismatch '+key)
    require(record['units']=='mm','Capture units')
    views={v['view']:v for v in record['passes']}
    require(set(views)=={'left','right','grazing'} and len(record['passes'])==3,'View set')
    for v in views.values():
        require(v['textures'] is False and v['bump'] is False and v['override']=='neutral','Not neutral')
        require(num(v.get('key_x')) and num(v.get('angle_from_normal')),'Light or view angle missing')
        require(0<=v['angle_from_normal']<90,'Bad angle')
    require(views['left']['key_x']<0<views['right']['key_x'],'Light was not reversed')
    require(views['left']['angle_from_normal']==views['right']['angle_from_normal']<views['grazing']['angle_from_normal'] and views['grazing']['angle_from_normal']>=60,'No grazing view')
def capture_files(files):
    from PIL import Image
    frames=[]
    for key in ('left','right','grazing'):
        with Image.open(files[key]) as im:
            require(im.format=='PNG','Use lossless PNG review plates')
            a=np.asarray(im.convert('RGB'))
            require(np.any(a!=a[0,0]),'Blank review plate')
            require(all(f.shape==a.shape and not np.array_equal(f,a) for f in frames),'Duplicate image or changed framing dimensions')
            frames.append(a)
def sweep(record,c):
    """Check every reported cell against the predeclared budget. Not a trusted measurement source."""
    res,ph=record['resolutions'],record['phases']
    require(all(type(x) is int and x>0 for x in res) and all(num(v) and 0<=v<1 for v in ph),'Bad sampling grid')
    require(len(set(res))==len(res)>=2 and len(set(ph))==len(ph)>=2 and record['accepted'] is True,'Incomplete sample sweep')
    left={(r,p) for r in res for p in ph}
    for r in record['runs']:
        pair=(r['resolution'],r['phase'])
        require(pair in left,'Duplicate or unknown sample')
        left.remove(pair)
        require(num(r['error_pct']) and 0<=r['error_pct']<=c['sample_error_limit_pct'],'Sampling error outside budget')
        require(r['mask_leaks']==0 and r['unstable_ids']==0,'Mask leak or unstable ID')
    require(not left,'Missing sampling cell')
def repetition(r):
    require(r['seed_override_stable'] is True and r['planted_repeat_found'] is True and r['independent_context'] is True,'Failed repeat control')
    require(type(r['windows']) is int and r['windows']>=2 and r['unexplained_repeats']==0,'Unresolved reuse pattern')
def digest(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run_examples(root):
    from tempfile import TemporaryDirectory
    root=Path(root);r={}
    for path in sorted((root/'studies/swatches').glob('*/form.npy')):
        a=np.load(path)
        r[path.parent.name]=measure(a,np.ones_like(a,dtype=bool),1,4)
    with TemporaryDirectory() as d:
        # The earlier flat face and a section of the revised pinned face under identical bounds.
        brick=np.load(root/'studies/swatches/brick/form.npy')
        z,x=np.indices(brick.shape);mask=(x>197)&(x<360)&(z>48)&(z<115)
        p=np.load(root/'studies/swatches/polymer/form.npy')
        pm=(x>=145)&(x<215)&(z>=75)&(z<=153)
        c={'sample_error_limit_pct':1,'basis':'Synthetic defect challenge only','pitch':1,'filter_mm':4,'units':'mm','zones':{'roi':dict(role='feature',relief=[.25,7],broad=[.15,5],fine=[0,4],tilt_limit_deg=10,p95_error=1,peak_error=2)}}
        tests={}
        def trial(name,a,m,should):
            f=Path(d)/(name+'.npz')
            np.savez(f,depth=a.astype('f'),pitch=1.,roi=m)
            q=inspect(c,f);q['expected']=should
            require(bool(q['failures'])==(should=='reject'),name)
            tests[name]=q
        trial('flat interior from the box design',x*0,mask,'reject')
        trial('tilt without shape',x*.03,mask,'reject')
        trial('high frequency noise without shape',((x+z)%2)*1.,mask,'reject')
        trial('revised brick interior',brick,mask,'pass')
        c['zones']['roi'].update(role='quiet',relief=[0,.04],broad=[0,.04],fine=[0,.03])
        trial('molded quiet land',p,pm,'pass')
        trial('damaged quiet land',p+.26*np.sin(x/6),pm,'reject')
    return dict(scope='Numbers from synthetic test pieces. Whole swatch statistics include joins. Limits are test-only.',whole_panels=r,controls=tests)
if __name__=='__main__':print(json.dumps(run_examples(Path(__file__).resolve().parent),indent=2))
