"""An original test-only beveled panel swatch; actual material preset is editable .tres.
No new baseline 3D asset or functional signage. Direct text OBJ in metres."""
from pathlib import Path
import math
root=Path(__file__).resolve().parents[1]
verts=[];normals=[];uv=[];indices=[]
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def face(points):
    n=cross(sub(points[1],points[0]),sub(points[2],points[0]));l=math.sqrt(sum(x*x for x in n));n=[x/l for x in n]
    st=len(verts);verts.extend(points);normals.extend([n]*len(points));ax=max(range(3),key=lambda j:abs(n[j]));u,v=((1,2),(0,2),(0,1))[ax];uv.extend([(p[u]+.5,p[v]+.5) for p in points])
    for i in range(1,len(points)-1):indices.append((st+1,st+i+1,st+i+2))
def ring(w,h,r,z):
    a=w/2;b=h/2
    return [(-a+r,-b,z),(a-r,-b,z),(a,-b+r,z),(a,b-r,z),(a-r,b,z),(-a+r,b,z),(-a,b-r,z),(-a,-b+r,z)]
rings=[ring(w,h,r,z) for w,h,r,z in [(.400,.128,.007,0),(.404,.132,.008,.002),(.404,.132,.008,.006),(.398,.126,.007,.009),(.392,.120,.006,.010)]]
face(rings[0][::-1]);face(rings[-1])
for a,b in zip(rings,rings[1:]):
    for i in range(8):j=(i+1)%8;face([a[i],a[j],b[j],b[i]])
def fmt(v):return ('%.7f'%v).rstrip('0').rstrip('.') if abs(v)>1e-9 else '0'
out=['# Diagnostic source only: O-EMISSIVE_PRESET-001 opaque low-emission decorative coupon','o NeutralOpalCoupon']
out+=['v '+' '.join(fmt(x) for x in p) for p in verts]
out+=['vt '+' '.join(fmt(x) for x in p) for p in uv]
out+=['vn '+' '.join(fmt(x) for x in p) for p in normals]
out+=['f '+' '.join(f'{i}/{i}/{i}' for i in ids) for ids in indices]
d=root/'production/inspection/panel_coupon.obj';d.write_text('\n'.join(out)+'\n')
print(len(indices),'actual swatch triangles')
