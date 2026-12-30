"""Exact Meregate R1 face barrel UV-only patch. Input: archived R1 face OBJ; output differs only in 160/80 true axial side triangle vt rows. No texture/material or geometry changes."""
from pathlib import Path
import json,math,hashlib,sys
def digest(b):return hashlib.sha256(b).hexdigest()
def cross(a,b,c):
 u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)]
 return (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
def area2(q):
 a,b,c=q;return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def radius_uv(p):
 x,y,z=p;r=math.hypot(x,y)
 assert abs(r-.217)<.0000001 and .0399999<=z<=.0460001,p
 # Radial strip inside original nonprinted enamel margin; +Z front retains closest original outer UV.
 rho=.498-(.046-z)/.434
 return (round(.5+x/r*rho,6),round(.5+y/r*rho,6))
def seg_min(a,b):
 ax,ay=a[0]-.5,a[1]-.5;bx,by=b[0]-.5,b[1]-.5;dx,dy=bx-ax,by-ay
 t=max(0.,min(1.,-(ax*dx+ay*dy)/(dx*dx+dy*dy)))
 return math.hypot(ax+t*dx,ay+t*dy)
def patch(src,dst,tier,pins):
 raw=Path(src).read_bytes();assert digest(raw)==pins[tier],tier
 ls=raw.decode('ascii').splitlines(keepends=True)
 verts=[];uv=[];uvl=[];faces=[]
 for i,l in enumerate(ls):
  if l.startswith('v '):verts.append(tuple(float(n) for n in l.split()[1:]))
  elif l.startswith('vt '):uv.append(tuple(float(n) for n in l.split()[1:]));uvl.append(i)
  elif l.startswith('f '):faces.append([tuple(int(n)-1 for n in s.split('/')) for s in l.split()[1:]])
 assert len(uv)==len(faces)*3 and len({x[1] for f in faces for x in f})==len(uv)
 sides=[];changed=set();side_areas=[];uv_radii=[];metric=[];signs=[]
 for j,f in enumerate(faces):
  p=[verts[q[0]] for q in f];u=[uv[q[1]] for q in f];n=cross(*p);nl=math.sqrt(sum(x*x for x in n))
  zero=abs(area2(u))<=1e-12;axis=abs(n[2])/nl<=1e-10
  assert zero==axis,(tier,j,zero,axis)
  if not axis:continue
  assert sorted(set(q[2] for q in p))==[.04,.046]
  ns=[radius_uv(q) for q in p];a=area2(ns);assert abs(a)>1e-7
  sides.append(j);side_areas.append(abs(a));signs.append(a>0)
  uv_radii.extend(math.hypot(q[0]-.5,q[1]-.5) for q in ns)
  uv_radii.extend(seg_min(ns[k],ns[(k+1)%3]) for k in range(3)) # conservative triangle-chord inner radius.
  for i in range(3):
   vi=f[i][1];ls[uvl[vi]]=('vt %.6f %.6f'%ns[i])+chr(10);changed.add(uvl[vi])
   p1,p2=p[i],p[(i+1)%3];u1,u2=ns[i],ns[(i+1)%3];geo=math.dist(p1,p2);uvm=.434*math.dist(u1,u2);metric.append(uvm/geo)
 assert len(sides)==(160 if tier=='Near' else 80) and len(changed)==len(sides)*3 and len(set(signs))==1
 new=''.join(ls).encode('ascii');original=raw.splitlines(keepends=True);updated=new.splitlines(keepends=True)
 assert len(original)==len(updated) and {i for i,(a,b) in enumerate(zip(original,updated)) if a!=b}==changed
 unchanged_original=b''.join(a for i,a in enumerate(original) if i not in changed);unchanged_new=b''.join(a for i,a in enumerate(updated) if i not in changed);assert unchanged_original==unchanged_new
 assert .480<min(uv_radii) and max(uv_radii)<.499 and min(metric)>.95 and max(metric)<1.02
 Path(dst).write_bytes(new)
 return {'tier':tier,'original_sha256':digest(raw),'corrected_sha256':digest(new),'triangles':len(faces),'old_zero_area_barrel_triangles':len(sides),'new_zero_area_triangles':0,'changed_uv_loop_rows':len(changed),'unchanged_rows_sha256':digest(unchanged_new),'original_non_uv_and_front_back_bevel_uv_exact':True,'all_side_uv_winding_consistent':True,'minimum_abs_side_uv_area2':min(side_areas),'source_uv_footprint_r_bounds_including_triangle_chords':[min(uv_radii),max(uv_radii)],'uv_metric_edge_to_actual_3d_edge_ratio':[min(metric),max(metric)],'side_z_range_m':[.04,.046],'original_radius_m':.217}
if __name__=='__main__':
 src=Path(sys.argv[1]);dst=Path(sys.argv[2]);lock=json.loads(Path(sys.argv[3]).read_text());dst.mkdir(parents=True,exist_ok=True)
 pins={t:lock['original_sha_pins']['production/Map001/Props/B-STREET_SIGN-003/meshes/SM_Meregate_face_'+t+'.obj']['sha256'] for t in ['Near','Far']}
 p=[patch(src/('SM_Meregate_face_'+t+'.obj'),dst/('SM_Meregate_face_'+t+'_R1_1.obj'),t,pins) for t in ['Near','Far']]
 Path(sys.argv[4]).write_text(json.dumps(p,indent=2)+chr(10))
 print('SOURCE_PATCH',[(q['tier'],q['old_zero_area_barrel_triangles'],q['new_zero_area_triangles']) for q in p])
