"""Independent measured chart topology on every triangle actually returned by Godot's runtime Mesh.
Intersections use convex polygon clipping in atlas pixels against an AABB broadphase. Shared edges and
vertices have ZERO area and may (correctly) coincide. A detached duplicated-face control must be caught."""
from pathlib import Path
import sys,json,math,itertools,collections,hashlib
import numpy as np
root,out=map(Path,sys.argv[1:3]);result={}
EPS=1e-9
def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def area(x):return sum(x[i-1][0]*x[i][1]-x[i][0]*x[i-1][1] for i in range(len(x)))*.5
def intersection(subject,clip):
    poly=subject[:]
    if area(clip)<0:clip=clip[::-1]
    for k in range(3):
        a,b=clip[k-1],clip[k];next_poly=[]
        if len(poly)<3:return 0.0
        p=poly[-1];cp=cross(a,b,p)
        for q in poly:
            cq=cross(a,b,q);ip=cp>=-EPS;iq=cq>=-EPS
            if iq!=ip:
                t=cp/(cp-cq);next_poly.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
            if iq:next_poly.append(q)
            p,cp=q,cq
        poly=next_poly
    return abs(area(poly)) if len(poly)>2 else 0.0
def check(T):
    triangles=[list(map(tuple,x)) for x in T.tolist()];grid=collections.defaultdict(list);seen=set();over=[];maxa=0
    for i,tri in enumerate(triangles):
        x0,y0=np.min(T[i],axis=0);x1,y1=np.max(T[i],axis=0);cells=list(itertools.product(range(int(x0//8),int(x1//8)+1),range(int(y0//4),int(y1//4)+1)));cand=set(j for c in cells for j in grid[c])
        for j in cand:
            seen.add((j,i));aa=intersection(tri,triangles[j]);maxa=max(maxa,aa)
            if aa>2e-4:over.append((j,i,aa))
        for c in cells:grid[c].append(i)
    return dict(broadphase_candidates=len(seen),overlaps=len(over),largest_competing_area_px2=maxa,first_overlaps=over[:3])
for tier,expect in [('Near',1260),('Far',724)]:
    raw=(root/(tier+'.uv2f32')).read_bytes();T=np.frombuffer(raw,'<f4').astype('f8').reshape(-1,3,2)*[512,128];assert len(T)==expect
    c=check(T);label=np.where(T[:,0,0]<.92*512,0, np.where(T[:,0,1]<.32*128,1,2));bounds=[[np.min(T[label==j],axis=(0,1)).tolist(),np.max(T[label==j],axis=(0,1)).tolist()] for j in (0,1,2)]
    b0,b1,b2=bounds;gaps=[min(b1[0][0],b2[0][0])-b0[1][0],b2[0][1]-b1[1][1]]
    areas=np.array([abs(area(t)) for t in T]);k=int(areas.argmax());negative=intersection(T[k].tolist(),T[k].tolist());assert abs(negative-areas[k])<1e-5
    result[tier]={'native_expanded_uv_SHA256':hashlib.sha256(raw).hexdigest(),'all_faces':len(T),'per_chart_bounds_px':bounds,'min_gutter_x_and_y_px':gaps,'smallest_triangle_area_px2':float(areas.min()),'largest_triangle_area_px2':float(areas.max()),'positive_control_duplicate_area_px2':float(negative),'positive_control_face':k,**c}
ok=all(v['overlaps']==0 and min(v['min_gutter_x_and_y_px'])>=6 and v['smallest_triangle_area_px2']>.001 and v['positive_control_duplicate_area_px2']>100 for v in result.values())
out.write_text(json.dumps({'asset':'A-WINDOW_FRAME-002 new R3','source':'secondary UVs exported from actual Godot 4.8 displayed mesh after cold import. Atlas 512x128; allowed shared crease edges and at most 0.0002 square pixel computational tolerance. Does not imply baked light or GPU rendering.','tiers':result,'pass':ok},indent=2)+'\n');print('SOuTER independent UV2 chart intersections',ok,[(t,r['overlaps'],r['largest_competing_area_px2'],r['min_gutter_x_and_y_px'],r['positive_control_duplicate_area_px2']) for t,r in result.items()]);sys.exit(0 if ok else 4)
