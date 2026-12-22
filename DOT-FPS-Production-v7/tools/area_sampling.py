"""Numerical check of a physical signal before filtering or shading. Does not rewrite the bake."""
from forge import *
def area_bake(c,s,n=10):
    # Each stamp is inside its host. Faces are separated by 10 mm, exceeding the largest texel.
    check_structure(s)
    ppm=c['pixels_per_m'];w,h=c['size_mm'];pitch=1000/ppm
    out=np.zeros((h*ppm//1000,w*ppm//1000),dtype=np.float64)
    exposure=np.zeros_like(out)
    stamp=primitive.load()['chip']
    for a in s['anchors']:
        x0=a['x'];z0=h-a['z'];p=a['size']
        i0=math.floor((x0-24)/pitch);i1=math.ceil((x0+24)/pitch)
        j0=math.floor(z0/pitch);j1=math.ceil((z0+21)/pitch)
        u=(np.arange(i0*n,i1*n)+.5)*(pitch/n)-x0
        v=(np.arange(j0*n,j1*n)+.5)*(pitch/n)-z0
        cut=primitive.chip(u[None,:]*(-1 if a['flip'] else 1)/p,v[:,None]/p,stamp)*p*c['cut_depth_mm']
        def mean(data):return data.reshape(j1-j0,n,i1-i0,n).mean(axis=(1,3))
        out[j0:j1,i0:i1]+=mean(cut/6)
        exposure[j0:j1,i0:i1]+=mean(primitive.easing(cut/.6))
    return out,exposure

def run(output=None):
    if output is not None:
        req(not output.exists(),'choose a fresh comparison directory')
        output.mkdir(parents=True)
    c=read();s=solve(c);stamp=primitive.load()['chip']
    def reference(step):
        # The same primitive for every anchor, with lengths and depth all multiplied by size.
        x=np.arange(-24+step/2,24,step)
        z=np.arange(step/2,21,step)
        total=0.
        for j in range(0,len(z),64):
            total+=float(primitive.chip(x[None,:],z[j:j+64,None],stamp).sum())
        return total*step**2*c['cut_depth_mm']*sum(a['size']**3 for a in s['anchors'])
    approx=reference(.05);ref=reference(.025)
    def local(ppm,n):
        # Quadrature on the actual world lattice inside each support, with hard ownership resolved per subsample.
        # Summing those samples is equivalent to integrating the area means over all intersected pixels.
        d=1000/(ppm*n);h=c['size_mm'][1];total=0
        for a in s['anchors']:
            x0=a['x'];z0=h-a['z'];p=a['size']
            x=(np.arange(np.floor((x0-24)/d),np.ceil((x0+24)/d))+.5)*d-x0
            z=(np.arange(np.floor(z0/d),np.ceil((z0+21)/d))+.5)*d-z0
            data=primitive.chip(x[None,:]*(-1 if a['flip'] else 1)/p,z[:,None]/p,stamp)
            total+=float(data.sum())*p*d**2*c['cut_depth_mm']
        return total
    rows=[]
    for ppm in [160,320,480,640]:
        v=dict(c,pixels_per_m=ppm);m=field_data(v,s);check(s,m)
        integral=m['cut'].sum(dtype=np.float64)*6*(1000/ppm)**2
        req(abs(integral-local(ppm,1))<.01,'local integration mismatch')
        area,interior=area_bake(v,s)
        means=area.sum()*6*(1000/ppm)**2
        req(abs(means-local(ppm,10))<.01,'area integration mismatch')
        req(not np.any(area[~m['solid']]) and not np.any(interior[~m['solid']]),'leak')
        req(area.max()<=1 and interior.max()<=1 and not np.any(interior[area==0]),'invalid area')
        decoded=np.rint(area*65535).sum()/65535*6*(1000/ppm)**2
        if output is not None:
            for name,value in [('cut',area),('exposure',interior)]:
                (output/(name+'-area-'+str(ppm)+'.png')).write_bytes(primitive.encode(value))
        del area,interior
        rows.append(dict(ppm=ppm,texel_mm=1000/ppm,raw_mm3=float(integral),raw_error_pct=float(100*(integral/ref-1)),area_estimate_mm3=means,area_error_pct=100*(means/ref-1),area_u16_error_pct=100*(decoded/ref-1)))
        del m
    return dict(scope='Front-face integral of cut depth. The 10 by 10 diagnostic averages coverage before quantization. No output textures or engine filters are replaced.',reference_mm3=ref,coarser_reference_mm3=approx,rows=rows)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path)
    print(json.dumps(run(p.parse_args().output),indent=2))
