"""Standalone analytical and independent convex-minimization controls."""
import json
import numpy as np
from scipy.optimize import minimize
from geometry import triangle_rect,bbox_distance2

X=0.; Y=(-2.,2.); Z=(.3,1.4)
def calc(v):return float(np.sqrt(triangle_rect(np.asarray([v]),X,*Y,*Z)[0][0]))
def edge_triangle(x):return np.array([[x,-.001,.51],[x,.001,.51],[x,0,.84]])
def cases():
    # True radius threshold .30m; none of these side slivers intersects the thin spine.
    control=np.array([[-.40,-.02,.82],[-.40,.02,.82],[-.40,0,1.2]])
    cases={
       'side gap (positive)':(edge_triangle(.40),.40),
       'off-axis bite (planted negative)':(edge_triangle(.20),.20),
       'tangency':(edge_triangle(.30),.30),
       'same gap to mirrored side':(control,.40),
       'crossing entirely between route endpoints':([[0,-.001,.51],[0,.001,.51],[0,0,.84]],0.),
       'triangle edge through rectangle face':([[-.8,0,.6],[.8,0,.8],[.8,.5,1.1]],0.),
       'rectangle edge through larger triangle face':([[-.7,-1.,-.4],[.7,-1.,-.4],[0.,-1.,2.3]],0.),
       'coplanar crossing':([[0,-3,1.0],[0,3,1.0],[0,3,1.1]],0.),
       'degenerate line':([[.11,-.7,.8],[.11,.7,.8],[.11,0,.8]],.11),
       'degenerate point':([[.25,0,1.65],[.25,0,1.65],[.25,0,1.65]],np.hypot(.25,.25)),
       'sphere cap has rounded corners (AABB false hit)':([[.29,2.29,1.4],[.29,2.32,1.4],[.29,2.32,1.41]],np.hypot(.29,.29)),
       'side contact at worst cap endpoint':([[.12,2.16,1.41],[.12,2.17,1.41],[.12,2.19,1.41]],np.linalg.norm([.12,.16,.01])),
       'overhead lip outside height':([[.1,0,1.71],[.12,.025,1.71],[.11,-.025,1.71]],np.hypot(.1,.31)),
    }
    proof={}
    for k,(t,want) in cases.items():
       for order in [[0,1,2],[2,1,0],[1,2,0]]:
          actual=calc(np.asarray(t)[order]);assert abs(actual-want)<1e-9,(k,actual,want)
       proof[k]={'distance_m':actual,'at_r_0_30':('contact' if actual<=.3+1.e-8 else 'clear')}
    # Independent objective: minimize the squared distance over continuous
    # barycentric triangle and rectangle coordinates using a constrained QP.
    def qbound(t):
        f=np.array([t[1]-t[0],t[2]-t[0],[0,Y[0]-Y[1],0],[0,0,Z[0]-Z[1]]]).T
        bias=t[0]-[X,Y[0],Z[0]]
        fun=lambda c:float((f@c+bias)@(f@c+bias))
        der=lambda c:2*f.T@(f@c+bias)
        o=minimize(fun,[.3,.3,.5,.5],jac=der,bounds=[(0,1)]*4,
           constraints=({'type':'ineq','fun':lambda c:1.-c[0]-c[1],'jac':lambda c:np.array([-1.,-1.,0,0])},),
           method='SLSQP',options={'ftol':1.e-13,'maxiter':200})
        assert o.success,o.message
        return o.fun
    rng=np.random.default_rng(1524); tris=rng.uniform([-1.5,-3.2,-.9],[1.5,3.2,2.6],(360,3,3))
    ds,pt,pr=triangle_rect(tris,X,*Y,*Z);wd=np.einsum('ij,ij->i',pt-pr,pt-pr)
    assert np.max(abs(ds-wd))<1.e-12
    b=bbox_distance2(tris.min(axis=1),tris.max(axis=1),[X,Y[0],Z[0]],[X,Y[1],Z[1]])
    assert float(np.max(b-ds))<1.e-12
    q=np.array([qbound(t) for t in tris]);err=float(np.max(abs(q-ds)));assert err<1.e-9,err
    return {'analytic':proof,'winding_permutations':3,'random_qp_checks':len(tris),'worst_squared_distance_error_m2':err}
if __name__=='__main__':print(json.dumps(cases(),indent=2))
