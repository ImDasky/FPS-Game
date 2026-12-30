"""Single deterministic Far-only back facet correction: exact original near chart triangles, preserve original back perimeter and all non-back original faces. No donor fetch or source regeneration."""
from pathlib import Path
from collections import Counter,defaultdict
import ast,json,hashlib,zipfile,os
import numpy as np
P=Path(__file__).resolve().parents[1];archive=Path(os.environ['KILNMERE_ORIGINAL_ARCHIVE']);sha=lambda b:hashlib.sha256(b).hexdigest();expected='3550995636f183a868889bc0a3fd2fd9586f804e2f589c8a1c2d2191654eaa6a';assert sha(archive.read_bytes())==expected
base='work/map001/assets/04/F-BRICK-005/r2/';meshbase=base+'production/meshes/SM_URB_Kilnmere_';z=zipfile.ZipFile(archive);assert z.testzip() is None
raw={t:z.read(meshbase+t+'.obj')for t in ['Near','Far']}; original_field=z.read(base+'author/field.py'); original_material=z.read(base+'production/materials/MAT_URB_Kilnmere_Clay.tres'); original_scene=z.read(base+'production/F-BRICK-005.tscn');editable=z.read(base+'author/Kilnmere_EDITABLE.blend');z.close()
charts=next(ast.literal_eval(x.value)for x in ast.parse(original_field).body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='charts'for t in x.targets));rect=charts['back']
def parse(b):
 vs=[];uv=[];ns=[];fs=[]
 for line in b.decode().splitlines():
  if line.startswith('v '):vs.append([float(s)for s in line.split()[1:]])
  if line.startswith('vt '):uv.append([float(s)for s in line.split()[1:]])
  if line.startswith('vn '):ns.append([float(s)for s in line.split()[1:]])
  if line.startswith('f '):fs.append([[int(x)-1 for x in q.split('/')]for q in line.split()[1:]])
 return dict(v=np.asarray(vs),uv=np.asarray(uv),n=np.asarray(ns),f=np.asarray(fs,int))
G={t:parse(b)for t,b in raw.items()}
for tier,g in G.items():
 q=g['uv'][g['f'][:,:,1]];m=q.mean(axis=1);ids=np.flatnonzero((m[:,0]>=rect[0])&(m[:,0]<=rect[2])&(m[:,1]>=rect[1])&(m[:,1]<=rect[3]));g['back']=ids;g['back_uv']=q[ids];g['p']=g['v'][g['f'][:,:,0]];g['centers']=m;assert len(ids)==(2912 if tier=='Near'else 1008)
N,F=G['Near'],G['Far'];fuv=np.unique(F['back_uv'].reshape(-1,2),axis=0);nuv=np.unique(N['back_uv'].reshape(-1,2),axis=0);xs=np.unique(fuv[:,0]);ys=np.unique(fuv[:,1]);nxs=np.unique(nuv[:,0]);nys=np.unique(nuv[:,1]);assert len(xs)==29 and len(ys)==19 and len(nxs)==57 and len(nys)==27
assert not set(xs)-set(nxs) and not set(ys)-set(nys)
# Exact original source position and UV incidence map for all original back grid nodes.
for g in [N,F]:
 uv_to_v={}
 for i in g['back']:
  for v,t,n in g['f'][i]:
   q=tuple(g['uv'][t]); old=uv_to_v.setdefault(q,(int(v),int(t)));assert old==(v,t)
 g['uv_to_v']=uv_to_v
assert set(F['uv_to_v'])<=set(N['uv_to_v'])
common_error=max(np.linalg.norm(F['v'][row[0]]-N['v'][N['uv_to_v'][q][0]])for q,row in F['uv_to_v'].items());assert common_error<1e-10
# Map triangles to coarse back cells, selected directly by exact original source geometry.
def map_cell(g):
 out=defaultdict(list)
 for f in g['back']:
  q=g['centers'][f];ix=np.searchsorted(xs,q[0],side='right')-1;iy=np.searchsorted(ys,q[1],side='right')-1;assert 0<=ix<len(xs)-1 and 0<=iy<len(ys)-1;out[int(ix),int(iy)].append(int(f))
 return out
NF,FF=map_cell(N),map_cell(F);assert set(NF)==set(FF) and all(len(v)==2 for v in FF.values())
def bary(q,tri):return np.linalg.solve(np.vstack((tri.T,np.ones(3))),np.r_[q,1])
def source_interp(g,ids,q):
 for j in ids:
  tri=g['uv'][g['f'][j,:,1]];w=bary(q,tri)
  if w.min()>=-1e-8:return w@g['p'][j],int(j)
 raise ValueError((q,ids))
def normal(t):
 n=np.cross(t[1]-t[0],t[2]-t[0]);return n/np.linalg.norm(n)
selected=set();risks={}
for (i,j),ids in NF.items():
 ang=[]; mm=[]
 for a in ids:
  q=N['centers'][a];np0=N['p'][a].mean(0);fp,b=source_interp(F,FF[i,j],q);ang.append(float(np.rad2deg(np.arccos(np.clip(normal(N['p'][a])@normal(F['p'][b]),-1,1))))); mm.append(float(np.linalg.norm(np0-fp)*1000))
 # Never split any of the shared external perimeter edges. Transition ring is confined to back chart.
 if 0<i<len(xs)-2 and 0<j<len(ys)-2 and (max(ang)>15. or max(mm)>.18):selected.add((i,j));risks[i,j]=[max(ang),max(mm)]
assert 0<len(selected)<len(FF)
V=[tuple(x)for x in F['v']];T=[tuple(x)for x in F['uv']];NN=[tuple(x)for x in F['n']];vm={v:i for i,v in enumerate(V)};tm={t:i for i,t in enumerate(T)};nm={tuple(np.round(n,8)):i for i,n in enumerate(NN)}
def add_uv(q,p):
 q=tuple(np.round(q,9));p=tuple(np.round(p,9));t=tm.get(q)
 if t is None:t=len(T);T.append(q);tm[q]=t
 v=vm.get(p)
 if v is None:v=len(V);V.append(p);vm[p]=v
 return [v,t,-1]
def source_node(q,cell):
 q=tuple(np.round(q,9));old=F['uv_to_v'].get(q)
 if old:return [old[0],old[1],-1]
 near=N['uv_to_v'].get(q)
 if near:return add_uv(q,N['v'][near[0]])
 p,_=source_interp(N,NF[cell],np.asarray(q));return add_uv(q,p)
def near_face(fid,cell):
 return [source_node(N['uv'][t],cell)for v,t,n in N['f'][fid]]
# Transition polygon: only shared edge points inserted from the exact adjacent refined Near tiles. No UV T-junctions.
new_back=[];new_change=[];changed_cells=[];transition=[];preserved_cells=[]
for cell,ids in sorted(FF.items()):
 i,j=cell;x0,x1=xs[i:i+2];y0,y1=ys[j:j+2]
 if cell in selected:
  for face in NF[cell]:new_back.append(near_face(face,cell));new_change.append(True)
  changed_cells.append(cell);continue
 e0=[(x,y0)for x in nxs if x0<x<x1]if(i,j-1)in selected else[]
 e1=[(x1,y)for y in nys if y0<y<y1]if(i+1,j)in selected else[]
 e2=[(x,y1)for x in nxs[::-1]if x0<x<x1]if(i,j+1)in selected else[]
 e3=[(x0,y)for y in nys[::-1]if y0<y<y1]if(i-1,j)in selected else[]
 if not(e0 or e1 or e2 or e3):
  for face in ids:new_back.append(F['f'][face].tolist());new_change.append(False)
  preserved_cells.append(cell);continue
 path=[(x0,y0),*e0,(x1,y0),*e1,(x1,y1),*e2,(x0,y1),*e3];center=source_node(((x0+x1)/2,(y0+y1)/2),cell);polygon=[source_node(q,cell)for q in path]
 for a,b in zip(polygon,polygon[1:]+polygon[:1]):new_back.append([center.copy(),a,b]);new_change.append(True)
 transition.append(cell)
start=int(F['back'][0]);end=int(F['back'][-1])+1;assert list(F['back'])==list(range(start,end));faces=F['f'][:start].tolist()+new_back+F['f'][end:].tolist(); changed=[False]*start+new_change+[False]*(len(F['f'])-end)
A=np.asarray(V);UV=np.asarray(T);fi=np.asarray([[x[0]for x in f]for f in faces]);tu=np.asarray([[x[1]for x in f]for f in faces]);tri=A[fi];cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);area=np.linalg.norm(cross,axis=1);assert area.min()>2e-13;fn=cross/area[:,None]
for f in np.asarray(new_back):
 q=UV[f[:,1]];assert np.linalg.det(np.stack([q[1]-q[0],q[2]-q[0]]))>1e-12
neighbors=defaultdict(list)
for i,f in enumerate(fi):
 for v in f:neighbors[v].append(i)
# Exact original 35-degree authored facet policy for only the changed triangle corners. All original untouched corner normal references preserved.
for i,flag in enumerate(changed):
 if not flag:continue
 for x in faces[i]:
  v=x[0];ids=np.asarray(neighbors[v]);good=ids[(fn[ids]@fn[i])>=np.cos(np.deg2rad(35))];n=cross[good].sum(0);n/=np.linalg.norm(n);key=tuple(np.round(n,8));ii=nm.get(key)
  if ii is None:ii=len(NN);NN.append(tuple(n));nm[key]=ii
  x[2]=ii
f=np.asarray(faces,int);assert np.all(f>=0)
# Every original exact non-back face including original position/UV/normal indices retained. All external back perimeter edges exact.
assert np.array_equal(f[:start],F['f'][:start])and np.array_equal(f[start+len(new_back):],F['f'][end:])
assert np.array_equal(A[:len(F['v'])],F['v'])and np.array_equal(UV[:len(F['uv'])],F['uv'])and np.array_equal(np.asarray(NN[:len(F['n'])]),F['n'])
def perimeter(fs):
 c=Counter(tuple(sorted([tuple(a[:2]),tuple(b[:2])]))for tri in fs for a,b in zip(tri,np.roll(tri,-1,axis=0)));return {k for k,v in c.items()if v==1}
assert perimeter(F['f'][start:end])==perimeter(f[start:start+len(new_back)])
orient=Counter((int(a),int(b))for tri in fi for a,b in zip(tri,np.roll(tri,-1)));assert all(v==1 and orient[b,a]==1 for(a,b),v in orient.items()),[x for x in orient if orient[x]!=1 or orient[x[::-1]]!=1][:5]
assert min(A[:,1])==min(F['v'][:,1]);totalvol=float(np.einsum('ij,ij->i',np.cross(tri[:,0],tri[:,1]),tri[:,2]).sum()/6);assert totalvol>0
# Verify all original Far source bounds may shift only toward original Near physical extents, never outside exact original Near/Far union.
lo=np.minimum(N['v'].min(0),F['v'].min(0));hi=np.maximum(N['v'].max(0),F['v'].max(0));assert np.all(A.min(0)>=lo-1e-9)and np.all(A.max(0)<=hi+1e-9)
out=P/'production/meshes/SM_URB_Kilnmere_Far_BackFacetR21.obj';fmt=lambda q:' '.join('%.9f'%x for x in q)
with out.open('w')as o:
 o.write('# Kilnmere R2.1 Far-only exact source back-fracture chart refinement; original Near and all non-back Far faces unchanged.\n')
 for v in V:o.write('v '+fmt(v)+'\n')
 for uv in T:o.write('vt '+fmt(uv)+'\n')
 for n in NN:o.write('vn '+fmt(n)+'\n')
 for r in faces:o.write('f '+' '.join('/'.join(str(int(x)+1)for x in q)for q in r)+'\n')
# An independent parse of actual written body demonstrates original index-body preservation and exact output count.
a=parse(out.read_bytes());assert np.array_equal(a['f'],f) and np.array_equal(a['v'][:len(F['v'])],F['v'])and np.array_equal(a['uv'][:len(F['uv'])],F['uv'])and np.array_equal(a['n'][:len(F['n'])],F['n'])
scene=original_scene.decode().replace('path="meshes/SM_URB_Kilnmere_Near.obj"','path="../../r2/production/meshes/SM_URB_Kilnmere_Near.obj"').replace('path="meshes/SM_URB_Kilnmere_Far.obj"','path="meshes/SM_URB_Kilnmere_Far_BackFacetR21.obj"').replace('path="materials/MAT_URB_Kilnmere_Clay.tres"','path="../../r2/production/materials/MAT_URB_Kilnmere_Clay.tres"').replace('R2 original thin clay corner, mortar-free chip and granularity','R2.1 exact source Far-only back fracture chart refinement; whole art HOLD')
(P/'production/F-BRICK-005.tscn').write_text(scene)
proof={'source_archive_sha256':expected,'original_exact_source_body_sha256':{t:sha(b)for t,b in raw.items()}|{'original_field.py':sha(original_field),'material_tres':sha(original_material),'original_scene':sha(original_scene),'original_editable_blend':sha(editable)},'source_selection_rule':'Inside existing back-chart perimeter only: any actual Near original triangle centroid within Far UV cell has raw exact source geometric face-normal difference >15deg OR actual same-UV positional discrepancy >0.18mm. Exact Near face positions/UVs reused; only necessary adjacent transition edges tessellated, actual source interpolation at center. Exact original 35-degree facet-compatible normal policy only changed triangle corners. Common original Far/Near back grid positions exactly match. No exterior chart change.','common_original_back_grid_max_pos_diff_m':float(common_error),'refined_back_cells':len(selected),'transition_back_cells':len(transition),'unaltered_back_cells':len(preserved_cells),'original_back_cells':len(FF),'source_refined_cell_indices':[list(x)for x in sorted(selected)],'original_near_triangles':len(N['f']),'original_far_triangles':len(F['f']),'new_far_triangles':len(f),'original_back_triangles':len(F['back']),'candidate_back_triangles':len(new_back),'identical_original_non_back_faces':len(F['f'])-len(F['back']),'original_back_perimeter_edges_exact':len(perimeter(F['f'][start:end])),'all_original_vertices_uv_normals_retained_byte_numeric':True,'all_original_nonback_faces_indices_exact':True,'closed_oriented_manifold_edges':len(orient),'min_triangle_area_m2':float(area.min()/2),'original_far_bounds_m':[F['v'].min(0).tolist(),F['v'].max(0).tolist()],'new_far_bounds_m':[A.min(0).tolist(),A.max(0).tolist()],'original_near_bounds_m':[N['v'].min(0).tolist(),N['v'].max(0).tolist()],'candidate_volume_m3':totalvol,'new_obj_sha256':sha(out.read_bytes()),'new_scene_sha256':sha((P/'production/F-BRICK-005.tscn').read_bytes()),'new_uv_vertices':len(T)-len(F['uv']),'new_position_vertices':len(V)-len(F['v']),'new_normal_entries':len(NN)-len(F['n'])}
(P/'proof/source-revision.json').write_text(json.dumps(proof,indent=2)+'\n');print('selected',len(selected),'transition',len(transition),'untouched',len(preserved_cells),'far tris',len(f),'original perimeter',proof['original_back_perimeter_edges_exact'],'obj bytes',out.stat().st_size,flush=True)
