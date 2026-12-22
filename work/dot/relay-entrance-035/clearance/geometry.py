"""Continuous distance from a swept, upright capsule spine to triangle surfaces.

The center spine moves at constant X and base Z along a straight Y segment.
Its swept set is exactly a rectangle in the YZ plane. Adding a radius r is the
Minkowski sum with a sphere. No longitudinal stepping, AABB-only decisions,
or assumed engine physics. World coordinates in metres, float64 here.
"""
import numpy as np

EPS = 1e-12

def dot(a, b):
    return np.einsum('...i,...i->...',a,b)

def bbox_distance2(lo, hi, rlo, rhi):
    """AABB lower bound used only to discard obviously remote triangles."""
    off=np.maximum(0.,np.maximum(lo-rhi,rlo-hi))
    return dot(off,off)

def triangle_rect(tris, x, y0, y1, z0, z1):
    """Squared distances, closest point on each triangle, and on the rectangle.

    All potentially closest feature pairs are considered: vertex to face/edge,
    edge to edge, and both directions of edge through face. Degenerate input
    triangles are still handled as edges/points. The rectangle must have area.
    """
    T=np.asarray(tris,dtype=np.float64)
    if T.ndim!=3 or T.shape[1:]!=(3,3) or not (y0<y1 and z0<z1):
        raise ValueError('triangles Nx3x3, Y0<Y1, Z0<Z1 required')
    n=len(T);Q=np.array([[x,y0,z0],[x,y1,z0],[x,y1,z1],[x,y0,z1]],dtype=np.float64)
    s=np.full(n,np.inf);a=np.empty((n,3));b=np.empty((n,3))
    def offer(p,q,good=True):
        diff=p-q;d=dot(diff,diff)
        use=(d<s)&good
        s[use]=d[use];a[use]=np.broadcast_to(p,(n,3))[use];b[use]=np.broadcast_to(q,(n,3))[use]
    for i in range(3):
        p=T[:,i];q=p.copy()
        q[:,0]=x;q[:,1]=np.clip(q[:,1],y0,y1);q[:,2]=np.clip(q[:,2],z0,z1)
        offer(p,q)
    A=T[:,0];ab=T[:,1]-A;ac=T[:,2]-A;normal=np.cross(ab,ac)
    n2=dot(normal,normal);ab2=dot(ab,ab);ac2=dot(ac,ac);abc=dot(ab,ac)
    valid_plane=(n2>1.e-40)&(n2>ab2*ac2*1.e-20)
    inv=np.divide(1.,n2,out=np.zeros_like(n2),where=valid_plane)
    def inside(q):
        aq=q-A;aqb=dot(aq,ab);aqc=dot(aq,ac)
        u=(ac2*aqb-abc*aqc)*inv;v=(ab2*aqc-abc*aqb)*inv
        return valid_plane&(u>=-EPS)&(v>=-EPS)&(u+v<=1.+EPS)
    for q in Q:
        off=dot(q-A,normal)*inv
        p=q-normal*off[:,None]
        offer(p,q,inside(p))
    for i in range(3):
        p=T[:,i];edge=T[:,(i+1)%3]-p
        e2=dot(edge,edge);einv=np.divide(1.,e2,out=np.zeros_like(e2),where=e2>0)
        for q in Q:
            t=np.clip(dot(q-p,edge)*einv,0.,1.)
            offer(p+edge*t[:,None],q)
        # Triangle edge through interior of rectangle.
        tx=np.divide(x-p[:,0],edge[:,0],out=np.zeros(n),where=np.abs(edge[:,0])>EPS)
        q=p+edge*tx[:,None]
        yes=(np.abs(edge[:,0])>EPS)&(tx>=-EPS)&(tx<=1.+EPS)&(q[:,1]>=y0-EPS)&(q[:,1]<=y1+EPS)&(q[:,2]>=z0-EPS)&(q[:,2]<=z1+EPS)
        offer(q,q,yes)
        for j in range(4):
            q=Q[j];v=Q[(j+1)%4]-q
            vv=dot(v,v);ev=dot(edge,v);w=p-q;ew=dot(edge,w);vw=dot(v,w)
            den=e2*vv-ev*ev;nonparallel=(den>e2*vv*1.e-16)&(den>0.)
            iv=np.divide(1.,den,out=np.zeros_like(den),where=nonparallel)
            u=(ev*vw-ew*vv)*iv;t=(e2*vw-ew*ev)*iv
            good=nonparallel&(u>=-EPS)&(u<=1.+EPS)&(t>=-EPS)&(t<=1.+EPS)
            offer(p+edge*u[:,None],q+v*t[:,None],good)
    # All rectangle edges through a triangle, including intersections where no
    # triangle vertex projects inside the rectangle and no triangle edge cuts it.
    for j in range(4):
        p=Q[j];edge=Q[(j+1)%4]-p
        den=dot(normal,edge);good=valid_plane&(np.abs(den)>np.sqrt(n2)*np.linalg.norm(edge)*1e-13)
        t=np.divide(dot(A-p,normal),den,out=np.zeros(n),where=good)
        q=p+edge*t[:,None]
        offer(q,q,good&(t>=-EPS)&(t<=1.+EPS)&inside(q))
    return s,a,b
