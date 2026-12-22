"""R2: re-profile only the central shoulder of the held R1 notch (1145..1206 mm).
No new component, texture, shader, surface broadening, or overall scale change.
Install R1 first, then call reprofile(cutter). Source R1 and its evidence remain immutable."""
import math,sys,bpy,bmesh
from pathlib import Path
def reprofile(cut):
    from math import sin,pi
    if cut.get('form_revision') or len(cut.data.vertices)!=120 or len(cut.data.polygons)!=230:raise ValueError('Not the retained R1 cutter')
    src=cut.data;v0=[tuple(v.co) for v in src.vertices];oldrows=[list(range(i,i+6)) for i in range(0,120,6)]
    zvals=[round(1000*v0[row[2]][2],2) for row in oldrows]
    lo=1145.;hi=1206.;ia=zvals.index(lo);ib=zvals.index(hi)
    stock=[(z,2737.0-1000*v0[row[2]][0],1000*v0[row[-1]][1]+111.5) for z,row in zip(zvals,oldrows)]
    def interp(z,i):
        for a,b in zip(stock,stock[1:]):
            if a[0]<=z<=b[0]:
                f=(z-a[0])/(b[0]-a[0]);return a[i]*(1-f)+b[i]*f
        raise ValueError(z)
    def tri(x,c,a,b):
        return max(0,1-(c-x)/a if x<c else 1-(x-c)/b)
    def W(z):
        # A narrow sliver remains below the main failure; two shoulders never share a rhythm.
        return interp(z,1)-3.7*tri(z,1155.7,3.4,2.1)-8.7*tri(z,1176.3,7.1,4.8)-2.0*tri(z,1195.5,2.6,5.1)
    def D(z):
        return interp(z,2)-2.3*tri(z,1162.1,4.1,6.4)-2.8*tri(z,1183.6,3.5,5.9)
    verts=[];faces=[];mp={}
    for k,vs in enumerate(oldrows):
        if k<=ia or k>=ib:
            for idx in vs:mp[idx]=len(verts);verts.append(v0[idx])
    for f in src.polygons:
        ids=list(f.vertices)
        if max(ix//6 for ix in ids)<=ia or min(ix//6 for ix in ids)>=ib:
            faces.append(tuple(mp[ix] for ix in ids))
    def info(row_pts):
        xs=[verts[i][0] for i in row_pts[2:]]
        return row_pts,[(x-xs[0])/(xs[-1]-xs[0]) for x in xs]
    rows=[info([mp[k] for k in oldrows[ia]])]
    def ridge(z,p,c,L,R,shear,q,rad):
        center=q+shear*(z-c)
        return tri(z,c,L,R)*max(0,1-abs(p-center)/rad)
    zs=[1147.6,1150.4,1153.3,1155.7,1158.1,1161.8,1164.8,1167.,1169.6,1173.1,
        1176.3,1179.1,1182.4,1185.8,1189.2,1192.4,1195.5,1198.0,1201.4,1204.0]
    for row,z in enumerate(zs):
        fade=min(1.,(z-lo)/6.0,(hi-z)/6.0)
        pvals=[0.0]+[q+.016*sin((z-1145)*.157+1.6*j) for j,q in enumerate((.125,.270,.420,.570,.713,.853))]+[1.0]
        coords=[(2738.,-120.5,z),(2737.-W(z)-3.6,-120.5,z)]
        for p in pvals:
            # Shear the triangle network. The fracture breaks have different orientation on the
            # front and return and do not form the planar, row-wide shelves in R1.
            zz=z+fade*sin(pi*p)*(1.45*sin(.083*(z-1145)+4.1*p)+1.12*sin(2*pi*p-.35))
            w,d=W(zz),D(zz);u=w-p*(w+1)
            base=d*p**1.45
            rem=(2.45*ridge(zz,p,1156.5,9.3,12.5,.014,.35,.23)
                 -2.65*ridge(zz,p,1176.2,15.1,12.4,-.008,.62,.19)
                 +1.85*ridge(zz,p,1194.1,8.2,10.3,.016,.41,.16))
            # Kept negative/positive steps vary only the cut surface, never the intact face.
            dep=max(0,min(d,base+fade*rem))
            coords.append((2737.-u,-111.5+dep,zz))
        rowi=[]
        for xyz in coords:rowi.append(len(verts));verts.append(tuple(x*.001 for x in xyz))
        rows.append((rowi,pvals))
    rows.append(info([mp[k] for k in oldrows[ib]]))
    sq=lambda a,b:sum((verts[a][i]-verts[b][i])**2 for i in (0,1,2))
    for (row,q),(nxt,r) in zip(rows,rows[1:]):
        # Three exterior walls lie entirely in air. Triangulate the stepped material fracture
        # with unequal end sampling and shorter diagonals across the central shoulder.
        for j,k in [(0,1),(1,2),(-1,0)]:
            faces.extend(((row[j],row[k],nxt[k]),(row[j],nxt[k],nxt[j])))
        left=row[2:];right=nxt[2:];i=j=0
        while i<len(left)-1 or j<len(right)-1:
            if i==len(left)-1:adv=False
            elif j==len(right)-1:adv=True
            else:
                candL=abs(q[i+1]-r[j]);candR=abs(r[j+1]-q[i])
                adv=(sq(left[i+1],right[j])<=sq(left[i],right[j+1])) if abs(candL-candR)<.15 else candL<candR
            if adv:faces.append((left[i],left[i+1],right[j]));i+=1
            else:faces.append((left[i],right[j+1],right[j]));j+=1
    d=bpy.data.meshes.new('FORM / 05-PJ-01 R2 shoulder');d.from_pydata(verts,[],faces);d.materials.append(src.materials[0]);d.update()
    bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    assert all(e.is_manifold for e in bm.edges),sum(not e.is_manifold for e in bm.edges)
    bm.to_mesh(d);bm.free();cut.data=d;cut['form_revision']='R2';return cut
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    if a.out.exists():raise ValueError('Use a new file')
    sys.path.insert(0,str(Path(__file__).resolve().parent));import junction as J
    cut=bpy.data.objects[J.CUT];reprofile(cut);J.switch(J.host_for(J.fixture_collection()),True)
    bpy.context.scene['form_revision']='R2';a.out.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(a.out),compress=True)
    print('R2',len(cut.data.vertices),len(cut.data.polygons))
