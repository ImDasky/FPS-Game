"""A small directed surface model. Units are relative dose per sample, not litres."""
import numpy as np
from scipy.ndimage import gaussian_filter as blur
from quality import require

def route(depth,porosity,source_x,wind,dose,barrier=None,pitch=2):
    require(depth.shape==porosity.shape and np.isfinite(depth).all() and np.isfinite(porosity).all(),'Invalid receiver')
    require(np.all((0<=porosity)&(porosity<=1)) and pitch>0 and dose>=0 and abs(wind)<.5,'Invalid transport inputs')
    h,w=depth.shape
    allowed=np.ones_like(depth,dtype=bool) if barrier is None else ~barrier
    require(allowed.shape==depth.shape and allowed.dtype.kind=='b' and 0<=source_x<=(w-1)*pitch,'Mask or emitter outside site')
    x=np.arange(w)*pitch
    load=sum(gain*np.exp(-((x-source_x-offset)/width)**2) for offset,width,gain in [(-3,12,1.29),(-67,5,.28),(47,6,.8),(-21,5,.34)])*dose
    load[np.abs(x-source_x)>105]=0
    sent=float(load.sum());lost=0.
    stream=np.zeros_like(depth,dtype='d');retained=np.zeros_like(stream)
    # Projected three-way split. Grip follows low neighbouring channels. Rejected flux drains out.
    field=blur(depth,1.2)
    slope=np.gradient(field,pitch,axis=1)
    for j in range(h-1,-1,-1):
        lost+=float(load[~allowed[j]].sum());load[~allowed[j]]=0
        stream[j]=load
        retained[j]=load*(.00029+.00155*porosity[j])
        load=load-retained[j]
        if not j:break
        bias=np.clip(wind-.50*slope[j-1]+.057*np.sin(j*.036)+.037*np.cos(j*.127),-.75,.75)
        left=load*(.035+np.maximum(-bias,0));right=load*(.035+np.maximum(bias,0))
        load-=left+right
        lost+=float(left[0]+right[-1])
        load[:-1]+=left[1:];load[1:]+=right[:-1]
    bal=dict(input=sent,retained=float(retained.sum()),drained=lost,outlet=float(load.sum()))
    bal['error']=abs(sent-sum(bal[k] for k in ('retained','drained','outlet')))
    require(bal['error']<=1e-8*max(1,sent),'Dose imbalance')
    return stream.astype('f'),retained.astype('f'),load.astype('f'),bal

def pages(field,x,z):
    """Four vertex grids. Deliberately include the shared edge on both sides."""
    h,w=field.shape[:2]
    require(0<x<w-1 and 0<z<h-1,'Cut outside grid')
    return [field[rows,cols].copy() for rows in [slice(0,z+1),slice(z,None)] for cols in [slice(0,x+1),slice(x,None)]]

def stitch(parts,truth):
    a,b,c,d=parts
    pairs=[(a[:,-1],b[:,0]),(c[:,-1],d[:,0]),(a[-1],c[0]),(b[-1],d[0])]
    require(all(np.array_equal(x,y) for x,y in pairs),'Discontinuous shared edge')
    result=np.block([[a,b[:,1:]],[c[1:],d[1:,1:]]])
    require(np.array_equal(result,truth),'Changed interior after partition')
    return result
