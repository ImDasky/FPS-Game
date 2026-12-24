"""Read the explicit original Wavefront topology, not the generator's in-memory geometry."""
import collections,json,math,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
def sub(a,b):return [x-y for x,y in zip(a,b)]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def dot(a,b):return sum(x*y for x,y in zip(a,b))
data={}
for p in sorted((root/'production/meshes').glob('*.obj')):
    v=[];uv=[];n=[];neg=zero=uvzero=count=bad_normals=overlaps=0;min_dot=1.;volume=0.;edges=collections.Counter()
    for l in p.read_text().splitlines():
        q=l.split()
        if q[0]=='v':v.append(tuple(map(float,q[1:])))
        elif q[0]=='vt':uv.append(tuple(map(float,q[1:])))
        elif q[0]=='vn':n.append(tuple(map(float,q[1:])))
        elif q[0]=='f':
            face=[tuple(int(x)-1 for x in w.split('/')) for w in q[1:]];assert len(face)==3
            vs=[v[i[0]] for i in face];us=[uv[i[1]] for i in face]
            volume+=dot(vs[0],cross(vs[1],vs[2]))/6.
            nrms=[n[i[2]] for i in face]
            geo=cross(sub(vs[1],vs[0]),sub(vs[2],vs[0]));dbl=math.sqrt(dot(geo,geo));count+=1
            zero+=dbl<=1e-12
            vals=[dot(geo,nm)/dbl if dbl else 0 for nm in nrms];min_dot=min(min_dot,*vals)
            neg+=any(dv<=0 for dv in vals)
            bad_normals+=any(abs(math.sqrt(dot(nm,nm))-1)>.00001 for nm in nrms)
            ua,ub=sub(us[1],us[0]),sub(us[2],us[0]);uvzero+=abs(ua[0]*ub[1]-ua[1]*ub[0])<=1e-12
            for v0,v1 in zip(vs,vs[1:]+vs[:1]):edges[(v0,v1)]+=1
    unmatched=sum(c for (a,b),c in edges.items() if c!=edges.get((b,a),0))
    data[p.name]={'triangles':count,'zero_area':zero,'reversed_corner_normals':neg,'bad_unit_normals':bad_normals,'zero_area_uv':uvzero,'unmatched_or_inconsistently_wound_edges_after_position_weld':unmatched,'min_geometric_vertex_normal_dot':round(min_dot,8),'positive_signed_volume_cm3':volume*1000000}
r={'asset_id':'O-ELIGHT-003','result':'PASS','parts':data,'triangles':sum(dd['triangles'] for dd in data.values()),'scope':'All source triangles nondegenerate, normals align to winding, UV triangles nonzero; oriented geometric edges pair after welding exact positions per part. Deliberate interpenetration of separate fitted components is not a global Boolean manifold or a physical stress test.'}
assert len(data)==8 and 3000<r["triangles"]<10000
for d in data.values():assert d["positive_signed_volume_cm3"]>0 and all(not d[k] for k in ['zero_area','reversed_corner_normals','bad_unit_normals','zero_area_uv','unmatched_or_inconsistently_wound_edges_after_position_weld']),d
(root/'evidence/topology.json').write_text(json.dumps(r,indent=2)+'\n');print('PASS',len(data),'parts',r['triangles'],'triangles; winding, normals, UV area and paired boundary edges')
