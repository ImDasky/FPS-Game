"""Original three distinct storage furnishings, editable authored solid parts.
Uses exact existing Sella Wood092 .80m face grain/endcut shader and passive fitting
atlas. Metric Y-up, original source geometry, no copied furniture mesh or new donor.
"""
from pathlib import Path
from collections import defaultdict
import numpy as np, math,json,hashlib,time
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
def rect(name,c,size,ax,grain,r=.002,b=.001,role='wood'):
 return {'name':name,'kind':'rect','center':c,'size':size,'axis':ax,'grain':grain,'r':r,'bevel':b,'role':role}
def poly(name,pts,axis,ax_center,thick,grain,b=.001,role='wood'):
 return {'name':name,'kind':'poly','points':pts,'axis':axis,'ax_center':ax_center,'thickness':thick,'grain':grain,'bevel':b,'role':role}
def sector(name,y,r=.54):
 return {'name':name,'kind':'sector','axis':1,'radius':r,'cy':y,'thickness':.026,'grain':0,'bevel':.0021,'role':'wood'}
def peg(name,x,y,z):
 return {'name':name,'kind':'peg','center':(x,y,z),'role':'fitting','grain':2,'axis':2}
# Original cabinet: floor plinth/feet, full open garment bay, shoe bench,
# narrow independent open cubbies, rear grain panel and separate decorative pegs.
H=[
 rect('PlinthFront',(0,.035,.142),(.882,.070,.050),1,0,.003,.0015),
 rect('PlinthRear',(0,.035,-.155),(.882,.070,.050),1,0,.003,.0015),
 rect('BottomDeck',(0,.083,0),(.900,.029,.359),1,0,.004,.0014),
 rect('SideL',(-.443,.956,-.001),(.025,1.751,.361),0,1,.003,.0013),
 rect('SideR',(.443,.956,-.001),(.025,1.751,.361),0,1,.003,.0013),
 rect('BackPanel',(0,.959,-.171),(.875,1.752,.018),2,1,.003,.0010),
 rect('TopCap',(0,1.830,0),(.919,.034,.377),1,0,.005,.0017),
 rect('BenchShoeDivider',(0,.429,.009),(.887,.032,.366),1,0,.005,.0016),
 rect('RightOpenBayDivider',(.176,1.134,-.002),(.024,1.367,.346),0,1,.003,.001),
 rect('RightCubbieLower',(.309,.786,.002),(.247,.025,.344),1,0,.003,.0012),
 rect('RightCubbieMiddle',(.309,1.145,.002),(.247,.025,.344),1,0,.003,.0012),
 rect('RightCubbieUpper',(.309,1.504,.002),(.247,.025,.344),1,0,.003,.0012),
 rect('LeftHatShelf',(-.137,1.604,.002),(.604,.027,.343),1,0,.004,.0013),
 rect('DecorativePegRail',(-.137,1.346,-.150),(.569,.072,.036),2,0,.0045,.0014),
]+[peg('PassivePeg'+str(i),x,1.346,-.133) for i,x in enumerate([-.332,-.137,.058])]
HJOIN=[('PlinthFront','BottomDeck'),('PlinthRear','BottomDeck'),('BottomDeck','SideL'),('BottomDeck','SideR'),('SideL','TopCap'),('SideR','TopCap'),('BackPanel','TopCap'),('BackPanel','SideL'),('BackPanel','SideR'),('SideL','BenchShoeDivider'),('SideR','BenchShoeDivider'),('RightOpenBayDivider','BenchShoeDivider'),('RightOpenBayDivider','TopCap'),('BackPanel','DecorativePegRail'),('LeftHatShelf','SideL'),('LeftHatShelf','RightOpenBayDivider')]
for a in ['RightCubbieLower','RightCubbieMiddle','RightCubbieUpper']:HJOIN.extend([(a,'SideR'),(a,'RightOpenBayDivider')])
for i in range(3):HJOIN.append(('DecorativePegRail','PassivePeg'+str(i)))
# Wall-attached two open shelf tiers: real beveled horizontal solid shelves,
# back wall rails, triangular passive corbels. Wall plane local Z0.
W=[];WJOIN=[]
for j,y in enumerate([.230,.610]):
 tag='Tier'+str(j)
 W.extend([rect(tag+'Shelf',(0,y,.117),(.718,.027,.230),1,0,.006,.0015),
  rect(tag+'WallRail',(0,y-.044,.010),(.686,.088,.020),2,0,.004,.001),
  rect(tag+'FrontLip',(0,y+.013,.231),(.706,.028,.015),2,0,.003,.001)])
 for side,x in [('L',-.295),('R',.295)]:
  # convex profiled wooden corbel in Y,Z, from lower wall to actual supported shelf.
  pts=[(y-.180,.011),(y-.180,.024),(y-.041,.218),(y-.012,.220),(y-.012,.012)]
  W.append(poly(tag+'Corbel'+side,pts,0,x,.028,1,.0012))
  WJOIN.extend([(tag+'Corbel'+side,tag+'Shelf'),(tag+'Corbel'+side,tag+'WallRail')])
 WJOIN.extend([(tag+'Shelf',tag+'WallRail'),(tag+'Shelf',tag+'FrontLip')])
# Free-standing quarter-circle corner fan: four actual curved slab boards,
# three separate posts and side-to-post rails. No A10/Marin rectangular shelf duplication.
F=[]
posts=[('BackCornerPost',(.035,.796,.035)),('XEdgePost',(.499,.796,.035)),('ZEdgePost',(.035,.796,.499))]
for name,cen in posts:F.append(rect(name,cen,(.058,1.592,.058),1,1,.006,.002))
FJOIN=[]
for j,y in enumerate([.132,.561,.988,1.415]):
 tag='Fan'+str(j);F.append(sector(tag+'Shelf',y,.550 if j<3 else .542))
 F.extend([rect(tag+'RailX',(.267,y-.030,.035),(.490,.040,.046),0,0,.003,.001),rect(tag+'RailZ',(.035,y-.030,.267),(.046,.040,.490),2,2,.003,.001)])
 for post in ['BackCornerPost','XEdgePost','ZEdgePost']:FJOIN.append((tag+'Shelf',post))
 FJOIN.extend([(tag+'Shelf',tag+'RailX'),(tag+'Shelf',tag+'RailZ'),(tag+'RailX','BackCornerPost'),(tag+'RailX','XEdgePost'),(tag+'RailZ','BackCornerPost'),(tag+'RailZ','ZEdgePost')])
def box_proxy(name,c,size):return {'name':name,'kind':'box','center':c,'size':size}
def conv_sector(name,y,r):
 pts=[(.014,.014)]+[(.014+(r-.014)*math.cos(math.pi/2*i/12),.014+(r-.014)*math.sin(math.pi/2*i/12)) for i in range(13)]
 return {'name':name,'kind':'convex','points':[(x,q,z) for q in [y-.012,y+.012] for x,z in pts]}
PROPS={
'C-CABINET_WARDROBE-003':{'name':'SellaInspiredHawickHallTree','purpose':'Original open floor-seated entry hall wardrobe/bench with two broad open areas, divided shoe/storage bays, three passive pegs; not existing two-panel cabinet or five drawer unit.','components':H,'joins':HJOIN,'lod':6.0,'seat_mode':'floor','seat_points':[[0,.142],[.22,.142],[-.22,.142],[0,-.155]],'native_ray':{'probe_xy':[-.14,.065],'tops':[.0975,.445,1.6175,1.847],'negative_shift':.012,'clear_z':[-.140,1.02,.30,-.10]},'collision':[box_proxy('FloorBase',(0,.050,0),(.88,.10,.35)),box_proxy('SideL',(-.443,.956,0),(.022,1.75,.35)),box_proxy('SideR',(.443,.956,0),(.022,1.75,.35)),box_proxy('BackPanel',(0,.959,-.171),(.87,1.75,.016)),box_proxy('Bench',(0,.429,.009),(.88,.030,.36)),box_proxy('Divider',(.176,1.134,-.002),(.023,1.366,.34)),box_proxy('Top',(0,1.83,0),(.91,.030,.37)),box_proxy('HatShelf',(-.137,1.604,.002),(.60,.025,.34))]+[box_proxy('Cubbie'+str(i),(.309,y,.002),(.242,.022,.34)) for i,y in enumerate([.786,1.145,1.504])]},
'C-SHELVING-003':{'name':'BexwickWallPantryShelf','purpose':'Original wall-mounted two-tier small kitchen/service shelf with physically modeled corbels, separate back fitting rail and raised nose lip, fully open between tiers; +Z front, wall-side plane Z0.','components':W,'joins':WJOIN,'lod':5.0,'seat_mode':'wall','seat_points':[[0,.19],[-.15,.19],[.15,.19],[0,.57]],'native_ray':{'probe_xy':[0,.12],'tops':[.2435,.6235],'negative_shift':.012,'clear_z':[0,.405,.32,-.05]},'collision':[box_proxy('Tier'+str(i), (0,y,.117),(.71,.025,.224)) for i,y in enumerate([.230,.610])]+[box_proxy('Rail'+str(i),(0,y-.044,.010),(.68,.084,.019)) for i,y in enumerate([.230,.610])]},
'C-SHELVING-004':{'name':'RookwickCornerFanShelving','purpose':'Original purpose-built quarter-circle floor-standing corner display shelf, four true curved shelf noses, three vertical posts and separately fitted rails, open central bays, different plan shape from prior A10/Marin.','components':F,'joins':FJOIN,'lod':6.5,'seat_mode':'floor','seat_points':[[.035,.035],[.499,.035],[.035,.499]],'native_ray':{'probe_xy':[.170,.170],'tops':[y+.013 for y in [.132,.561,.988,1.415]],'negative_shift':.012,'clear_z':[.17,.36,.61,.16]},'collision':[box_proxy(k,c,(.056,1.590,.056)) for k,c in posts]+[conv_sector('Fan'+str(j),y,.55 if j<3 else .542) for j,y in enumerate([.132,.561,.988,1.415])]},
}
def outline_rect(w,h,r,seg):
 # Corresponding rounded corner loops in an orthogonal plane. True 3D rolled edges.
 q=[]
 for cx,cy,start in [(w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)]:
  for i in range(seg+1):
   a=math.radians(start+90*i/seg);q.append((cx+r*math.cos(a),cy+r*math.sin(a)))
 return np.asarray(q,float)
def make(c,lod):
 P=[];center=np.array(c.get('center',(0,0,0)),float);ax=c['axis'];ort=[i for i in range(3) if i!=ax]
 if c['kind']=='rect':
  d=np.array(c['size']);th=d[ax];w,h=d[ort]/2;r=min(c['r'],w*.40,h*.40);be=min(c['bevel'],r*.7,th*.15);s=4 if lod=='Near' else 2
  for a,b in [(-th/2,be),(-th/2+be,0),(th/2-be,0),(th/2,be)]:
   q=outline_rect(w-b,h-b,max(r-b,r*.32),s);P.append((a,q))
 elif c['kind']=='poly':
  q=np.asarray(c['points'],float);cent=q.mean(0);q-=cent;center[ax]=c['ax_center'];center[ort]=cent;th=c['thickness'];be=c['bevel'];ratio=max(.94,1-be/max(np.max(np.linalg.norm(q,axis=1)),1e-4))
  for a,scale in [(-th/2,ratio),(-th/2+be,1),(th/2-be,1),(th/2,ratio)]:P.append((a,q*scale))
 elif c['kind']=='sector':
  r=c['radius'];N=36 if lod=='Near' else 18;cent=np.array([r*.40,r*.40]);center[ax]=c['cy'];center[ort]=cent;th=c['thickness'];be=c['bevel']
  q=np.array([(.014,.014)]+[(.014+(r-.014)*math.cos(math.pi*i/(2*N)),.014+(r-.014)*math.sin(math.pi*i/(2*N))) for i in range(N+1)])-cent
  for a,ratio in [(-th/2,.993),(-th/2+be,1),(th/2-be,1),(th/2,.993)]:P.append((a,q*ratio))
 else:
  # Original passive rounded knob/small decorative peg, seated to wood rail.
  ax=2;ort=[0,1];s=28 if lod=='Near' else 14
  for a,r in [(-.002,.012),(.001,.013),(.004,.009),(.010,.0065),(.032,.0065),(.041,.0095),(.045,.0105),(.047,.0085)]:
   q=np.array([(r*math.cos(2*math.pi*i/s),r*math.sin(2*math.pi*i/s)) for i in range(s)]);P.append((a,q))
 V=[];F=[];rings=[]
 def vtx(a,q):
  v=center.copy();v[ax]+=a;v[ort]+=q;V.append(v);return len(V)-1
 for a,q in P:rings.append([vtx(a,r) for r in q])
 n=len(rings[0]);a=vtx(P[0][0],[0,0]);b=vtx(P[-1][0],[0,0])
 for i in range(n):F.append([a,rings[0][(i+1)%n],rings[0][i]])
 for l,r in zip(rings,rings[1:]):
  for i in range(n):j=(i+1)%n;F.extend([[l[i],l[j],r[j]],[l[i],r[j],r[i]]])
 for i in range(n):F.append([b,rings[-1][i],rings[-1][(i+1)%n]])
 v=np.asarray(V);f=np.asarray(F)
 vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(n,axis=1);assert ar.min()>1e-10,(c['name'],ar.min())
 n/=ar[:,None];edges=defaultdict(list);adj=defaultdict(list)
 for i,t in enumerate(f):
  for x in t:adj[x].append(i)
  for x,y in zip(t,np.roll(t,-1)):edges[tuple(sorted((x,y)))].append(x<y)
 assert vol>1e-10 and all(len(x)==2 and x[0]!=x[1] for x in edges.values()) and len(v)-len(edges)+len(f)==2,c['name']
 return v,f,n,adj,{'component':c['name'],'role':c['role'],'triangles':len(f),'vertices':len(v),'component_bounds':[v.min(0).tolist(),v.max(0).tolist()],'volume_m3':float(vol),'closed_edges':len(edges),'Euler':2}
def write_mesh(key,p,lod,role):
 comps=[c for c in p['components'] if c['role']==role]
 if not comps:return None
 target=HOST/'Map001/Props'/key/'meshes'/f'SM_{p["name"]}_{role}_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];Uvs=[];Ns=[];Faces=[];records=[]
 for seed,c in enumerate(comps,1):
  v,f,n,adj,rec=make(c,lod);base=len(V);V.extend(v);st=len(Faces);ec=0;minuv=1.
  for j,row in enumerate(f):
   dominant=int(np.argmax(abs(n[j])));g=c['grain'];uv=[];corner=[]
   for i in row:
    a=v[i];ns=n[adj[i]];sm=ns[(ns@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    if role=='wood':
     # Exact original Sella helper convention: real .8m source grain, true cut-end
     # source branch and marker. Not generic triplanar grain across cut ends.
     if dominant!=g:
      cross=3-dominant-g;u=.097*seed+a[cross]/.80;w=.143*seed+a[g]/.80
     else:
      rem=[q for q in range(3)if q!=g];u=64+(a[rem[0]]-v[:,rem[0]].min())/.095+(seed%5)*.22;w=100+(a[rem[1]]-v[:,rem[1]].min())/.095
     if dominant==g:ec+=1
    else:
     ax0,ax1=[q for q in range(3)if q!=dominant];dt=(a-v.min(0))/np.maximum(v.max(0)-v.min(0),1e-6);u=.04+.92*dt[ax0];w=(1+.04+.92*dt[ax1])/3
    uv.append((u,w));Uvs.append((round(float(u),7),round(float(w),7)));Ns.append(tuple(round(float(x),7) for x in sm));corner.append((base+int(i)+1,len(Uvs)-1,len(Ns)-1))
   ua=abs(np.cross(np.array(uv[1])-uv[0],np.array(uv[2])-uv[0]));assert ua>1e-12,(c['name'],j,ua);minuv=min(minuv,ua);Faces.append(corner)
  rec['source_cut_end_triangles']=ec//3;rec['min_source_uv_area2']=float(minuv);rec['face_start']=st;rec['face_end']=len(Faces);records.append(rec)
 uvmap={x:i+1 for i,x in enumerate(dict.fromkeys(Uvs))};nmap={x:i+1 for i,x in enumerate(dict.fromkeys(Ns))}
 fmt=lambda x:' '.join(f'{i:.7f}'.rstrip('0').rstrip('.') if i else '0' for i in x)
 with target.open('w') as o:
  o.write(f'# Original editable metric furniture solid parts; shared Sella {role} texture role.\no {p["name"]}_{role}_{lod}\n')
  for x in V:o.write('v '+fmt(x)+'\n')
  for x in uvmap:o.write('vt '+fmt(x)+'\n')
  for x in nmap:o.write('vn '+fmt(x)+'\n')
  for rec in records:
   o.write('# component: '+rec['component']+'\n')
   for f in Faces[rec['face_start']:rec['face_end']]:o.write('f '+' '.join(f'{i}/{uvmap[Uvs[j]]}/{nmap[Ns[k]]}' for i,j,k in f)+'\n')
 return {'asset_id':key,'lod':lod,'role':role,'file':str(target.relative_to(HOST)),'triangles':len(Faces),'components':records,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(key,p,roles):
 path=HOST/'Map001/Props'/key/f'{key}.tscn'
 n=1+len(roles)*3+len(p['collision'])
 out=[f'[gd_scene load_steps={n} format=3]']
 for role in roles:
  mat='MAT_SellaWood.tres' if role=='wood' else 'MAT_SellaFittings.tres'
  out.append(f'[ext_resource type="Material" path="../C-TABLE-003/{mat}" id="m_{role}"]')
  for lod in ('Near','Far'):out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 vec=lambda q:'Vector3('+','.join(f'{v:.6f}' for v in q)+')'
 for c in p['collision']:
  if c['kind']=='box':out.extend([f'[sub_resource type="BoxShape3D" id="{c["name"]}"]',f'size = {vec(c["size"])}'])
  else:out.extend([f'[sub_resource type="ConvexPolygonShape3D" id="{c["name"]}"]','points = PackedVector3Array('+','.join(f'{v:.6f}' for pt in c['points'] for v in pt)+')'])
 out.extend([f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{key}"',f'metadata/seat_mode = "{p["seat_mode"]}"','metadata/approval = "Source-first held draft; actual visuals/placement/performance and final acceptance not verified."'])
 for lod in ('Near','Far'):
  for role in roles:
   out.extend([f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"] if lod=="Near" else 38.0}'])
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 out.extend(['[node name="StaticFurnitureProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0'])
 for c in p['collision']:
  out.append(f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticFurnitureProxy"]')
  if c['kind']=='box':out.append('position = '+vec(c['center']))
  out.append(f'shape = SubResource("{c["name"]}")')
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for key,p in PROPS.items():
  roles=sorted(set(c['role'] for c in p['components']))
  for lod in ('Near','Far'):
   for role in roles:rows.append(write_mesh(key,p,lod,role))
  scene(key,p,roles)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{key:{**{a:p[a] for a in ['name','lod','seat_mode','seat_points','native_ray','collision']},'roles':sorted(set(c['role'] for c in p['components'])),'mesh_results':[{k:r[k] for k in ['lod','role','triangles','components']} for r in rows if r['asset_id']==key]} for key,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['role'],r['triangles'],len(r['components'])) for r in rows])
