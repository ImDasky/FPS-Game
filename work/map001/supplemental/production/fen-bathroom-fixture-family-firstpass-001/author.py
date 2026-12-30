"""Original decorative bathroom fixture family. Physical metric closed profiles and
separate passive ceramic/metal components; no running-water systems or operating
equipment design. Reuse exact existing original Fen glazed atlas; no new donor.
"""
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np,math,json,hashlib,time
ROOT=Path(__file__).resolve().parent;HOST=ROOT/'host'
# profile entry x radius, z radius, y, z center, superellipse power.
# Last row of closed single-axis shell is inner or solid pole depending on shape.
def R(x,z,y,cz=0,k=2.0):return (x,z,y,cz,k)
# Distinct practical primary shapes, separately authored, not resizes of existing wall basin.
TOILET=[
 R(0,0,2,-58),R(72,140,2,-58,3),R(105,216,1,-58,3),R(126,240,0,-58,3),R(139,248,0,-56,3.2),R(145,249,3,-56,3.2),R(145,248,10,-54,3.1),
 R(137,232,32,-44,3),R(122,209,67,-32,3),R(114,192,106,-12,2.8),R(114,185,149,12,2.6),R(129,189,195,50,2.4),R(149,202,246,73,2.25),R(166,214,302,93,2.15),R(177,220,350,104,2.12),R(180,223,385,104,2.14),R(180,223,400,104,2.15),R(177,221,406,104,2.15),R(171,214,410,104,2.15),R(155,198,411,105,2.15),R(134,177,409,106,2.15),R(130,172,405,106,2.15),R(124,164,394,106,2.12),R(119,156,374,106,2.08),R(111,145,348,106,2.07),R(100,129,318,106,2.04),R(87,112,287,106,2.0),R(65,84,262,106,2),R(44,56,247,106,2),R(22,29,242,106,2),R(0,0,242,106)]
RISER=[R(0,0,5,-231),R(105,68,5,-231,4),R(111,72,8,-231,4),R(113,74,14,-231,4),R(113,74,380,-231,4),R(110,72,396,-231,4),R(105,70,403,-231,4),R(0,0,403,-231)]
TANK=[R(0,0,392,-231),R(132,73,392,-231,4),R(147,79,400,-231,4),R(153,83,415,-231,4),R(155,83,434,-231,4),R(157,83,714,-231,4),R(155,82,730,-231,4),R(150,80,735,-231,4),R(0,0,735,-231)]
LID=[R(0,0,734,-231),R(146,78,734,-231,4),R(158,84,735,-231,4),R(159,85,739,-231,4),R(157,83,746,-231,4),R(151,79,750,-231,4),R(0,0,750,-231)]
SEAT=[R(170,207,408,105,2.14),R(174,210,411,105,2.14),R(176,212,418,105,2.14),R(172,208,423,105,2.14),R(163,199,425,105,2.14),R(137,173,425,105,2.16),R(132,168,422,105,2.16),R(130,166,416,105,2.16),R(134,170,410,105,2.16),R(143,181,408,105,2.15)]
TUB=[
 R(0,0,14),R(260,565,14,0,4.7),R(290,610,10,0,4.7),R(300,635,4,0,4.7),R(305,647,0,0,4.8),R(326,670,0,0,4.8),R(334,682,5,0,4.8),R(339,688,14,0,4.8),
 R(341,694,65,0,4.8),R(346,720,176,0,4.8),R(350,754,300,0,4.7),R(355,778,425,0,4.7),R(357,788,527,0,4.6),R(360,792,547,0,4.6),R(362,795,556,0,4.5),R(361,794,565,0,4.5),R(358,791,570,0,4.5),R(350,783,573,0,4.5),R(328,760,573,0,4.5),R(313,746,570,0,4.4),R(307,737,564,0,4.3),R(304,734,552,0,4.3),R(299,724,518,1,4.1),R(292,706,469,4,4),R(280,672,408,10,3.85),R(267,621,335,18,3.7),R(252,556,270,17,3.5),R(238,482,216,15,3.35),R(223,413,173,9,3.15),R(203,351,145,1,3),R(171,287,132,0,2.75),R(130,228,125,0,2.5),R(65,110,125,0,2.25),R(0,0,125,0)]
# A visible but inert plug trim, source floor flat y125 in receiving circle; no actual drain.
PLUG=[R(0,0,125),R(25,25,125),R(27,27,126),R(27.5,27.5,128),R(25,25,129),R(20,20,129.5),R(0,0,129.5)]
TRAY=[
 R(0,0,4),R(150,150,4,0,8),R(350,350,3,0,8),R(400,400,0,0,8),R(421,421,0,0,8),R(429,429,3,0,8),R(432,432,9,0,8),R(432,432,54,0,8),R(429,429,63,0,8),R(424,424,67,0,8),R(414,414,68,0,8),R(396,396,66,0,8),R(389,389,61,0,8),R(386,386,53,0,8),R(381,381,43,0,7.8),R(360,360,35,0,7.5),R(280,280,30,0,6.5),R(190,190,26.5,0,5.4),R(104,104,24,0,5),R(67,67,23,0,5),R(60,60,22.8,0,5),R(56,56,18,0,5),R(54,54,12,0,5),R(43,43,11.5,0,5),R(0,0,11.5)]
# Independent closed rolled rectangular grate hardware: bars seated INTO a closed frame
# support. The floor beneath is a blind decorative recess, not a functional drain.
def slug(name,cx,cz,rx,rz,y0,y1,role='metal'):
 d=max(.25,min(1.2,rx*.17,rz*.17));k=3.4
 return{"name":name,'profile':[R(0,0,y0,cz),R(rx-d,rz-d,y0,cz,k),R(rx,rz,y0+d,cz,k),R(rx,rz,y1-d,cz,k),R(rx-d,rz-d,y1,cz,k),R(0,0,y1,cz)],'zones':[(0,role)],'cx':cx,'cyclic':False,'small':True}
def comp(name,profile,zones,cyclic=False,small=False):
 return {'name':name,'profile':profile,'zones':zones,'cyclic':cyclic,'small':small,'cx':0}
PROPS={
 'C-BATHROOM_FIXTURE-002':{'name':'FenwickOpenBowlToilet','kind':'decorative ceramic toilet, separate cistern/lid/seat and floor pedestal', 'near_n':64,'far_n':32,'lod':5.5,
 'components':[comp('BowlAndPedestal',TOILET,[(0,'raw'),(7,'glaze'),(20,'bowl')]),comp('RearCisternSupport',RISER,[(0,'glaze')]),comp('CisternBody',TANK,[(0,'glaze')]),comp('SeparateCisternLid',LID,[(0,'glaze')]),comp('SeparateOpenSeatRing',SEAT,[(0,'glaze')],True)],
 'collision':[('BaseBody',(0,.12,-.035),(.23,.24,.40)),('BroadBowl',(0,.318,.102),(.315,.175,.377)),('RearSupport',(0,.20,-.231),(.19,.39,.12)),('Cistern',(0,.562,-.231),(.283,.327,.142))],
 'shape_probe':{'cavity':[0,.106,.242,.0008],'seat':[[0,-.302],[.132,-.058],[-.132,-.058]],'bounds_h':.750},'collision_probe':{'inside':[0,.106,.49,.4055],'outside':[.30,.40,0,.106]},
 },
 'C-BATHROOM_FIXTURE-003':{'name':'AverwickDeepBath','kind':'deep rectangular rounded bathtub with thick molded rim, sculpted basin and separate inert trim', 'near_n':80,'far_n':40,'lod':6.5,
 'components':[comp('ContinuousMoldedBathShell',TUB,[(0,'raw'),(7,'glaze'),(20,'bowl')]),comp('PassiveWasteTrim',PLUG,[(0,'metal')],False,True)],
 'collision':[('Floor',(0,.060,0),(.50,.12,1.17)),('Left',(-.331,.279,0),(.052,.558,1.30)),('Right',(.331,.279,0),(.052,.558,1.30)),('EndA',(0,.278,-.730),(.59,.556,.080)),('EndB',(0,.278,.730),(.59,.556,.080))],
 'shape_probe':{'cavity':[0,.065,.125,.001],'seat':[[.315,0],[-.315,0],[0,.660],[0,-.660]],'bounds_h':.573},'collision_probe':{'inside':[0,0,.65,.12],'outside':[.48,.45,0,.20]},
 },
 'C-BATHROOM_FIXTURE-004':{'name':'MellwickRecessedShowerTray','kind':'low square sculpted shower tray, molded threshold, separately modeled recessed grate structure', 'near_n':80,'far_n':40,'lod':5.5,
 'components':[comp('ClosedMoldedLowThresholdShell',TRAY,[(0,'raw'),(5,'glaze'),(14,'bowl')])]
   +[slug('GrateEnd'+str(k),0,z,51,3,19,25,'metal') for k,z in enumerate([-48.,48.])]
   +[slug('GrateSide'+str(k),x,0,3,47,19,25) for k,x in enumerate([-48.,48.])]
   +[slug('GrateBar'+str(k),0,z,47,2,19,25) for k,z in enumerate([-35.,-21.,-7.,7.,21.,35.])]
   +[slug('GrateSideSeat'+str(side)+'_'+str(k),x,z,2.5,4.,11.3,21.0) for side,x in enumerate([-48.,48.]) for k,z in enumerate([-29.,29.])]
   +[slug('GrateEndSeat'+str(side)+'_'+str(k),x,z,4.,2.5,11.3,21.0) for side,z in enumerate([-48.,48.]) for k,x in enumerate([-29.,29.])],
 'collision':[('Floor',(0,.010,0),(.8,.02,.8)),('Left',(-.413,.030,0),(.043,.06,.76)),('Right',(.413,.030,0),(.043,.06,.76)),('EndA',(0,.030,-.413),(.76,.06,.043)),('EndB',(0,.030,.413),(.76,.06,.043))],
 'shape_probe':{'cavity':[0,0,.0115,.001],'seat':[[.41,0],[-.41,0],[0,.41],[0,-.41]],'bounds_h':.068},'collision_probe':{'inside':[0,0,.16,.02],'outside':[.51,.04,0,.20]},
 },
}
ROLE={'raw':(.693,.761,.04,.96),'glaze':(.612,.677,.04,.96),'bowl':(.045,.195,.08,.92),'metal':(.811,.900,.04,.96)}
def profile_point(row,angle,cx,parametric_small=False):
 rx,rz,y,cz,k=row;c=math.cos(angle);s=math.sin(angle)
 if rx==0 or rz==0:return np.array([cx,y,cz])*.001
 if parametric_small:
  return np.array([cx+rx*math.copysign(abs(c)**(2/k),c),y,cz+rz*math.copysign(abs(s)**(2/k),s)])*.001
 rr=((abs(c)/rx)**k+(abs(s)/rz)**k)**(-1/k)
 return np.array([cx+rr*c,y,cz+rr*s])*.001
def zone_for(i,zones):
 return next(ro for j,ro in reversed(zones) if i>=j)
def make_component(c,lod,N):
 P=c['profile'];cyclic=c.get('cyclic',False);N=(28 if lod=='Near' else 16) if c.get('small') else N
 # Retain every cross-sectional role/roundover feature in both LODs, taper angular
 # samples only. Shared critical seats, opening and profile measurements preserved.
 V=[];F=[];UV=[];RO=[];vs={}
 def vert(j,i):
  row=P[j];i=i%N if row[0]>0 else 0;k=(j,i)
  if k not in vs:vs[k]=len(V);V.append(profile_point(row,i*2*math.pi/N,c['cx'],c.get('small',False)))
  return vs[k]
 def add(ids,uvs,r):
  if len(set(ids))==3:F.append(ids);UV.append(uvs);RO.append(r)
 arc=[0.]
 for i in range(len(P) if cyclic else len(P)-1):
  a,b=P[i],P[(i+1)%len(P)]
  arc.append(arc[-1]+math.dist(a[:4],b[:4]))
 sections=defaultdict(list)
 for j in range(len(P) if cyclic else len(P)-1):sections[zone_for(j,c['zones'])].append(j)
 for ro,js in sections.items():
  # Separate material charts and guarded original atlas. For closed insert ring,
  # periodic source wrap is explicit, geometry and UV seams are distinct.
  s0,s1,lo,hi=ROLE[ro]
  # Arc length normalized for physical width and height charts; use separate planar
  # angular pole charts for caps, otherwise rectangular strips do not collapse.
  amin=arc[min(js)];amax=arc[max(js)+1]
  for j in js:
   k=(j+1)%len(P);cap=P[j][0]==0 or P[k][0]==0
   def uv(q,i,a):
    if cap:
     p=V[vert(q,i)];cr=P[q][3]*.001;rad=max(P[j][0],P[k][0],P[j][1],P[k][1],1.)*.001
     return ((s0+s1)/2+(s1-s0)*.42*(p[0]-c['cx']*.001)/rad,(lo+hi)/2+(hi-lo)*.42*(p[2]-cr)/rad)
    return(s0+(s1-s0)*i/N,lo+(hi-lo)*(a-amin)/(amax-amin))
   for i in range(N):
    ids=[vert(j,i),vert(k,i),vert(k,i+1),vert(j,i+1)]
    u=[uv(j,i,arc[j]),uv(k,i,arc[j+1]),uv(k,i+1,arc[j+1]),uv(j,i+1,arc[j])]
    add(ids[:3],u[:3],ro);add([ids[0],ids[2],ids[3]],[u[0],u[2],u[3]],ro)
 v=np.asarray(V);f=np.array(F)
 vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];UV=[u[::-1] for u in UV];vol=-vol
 assert vol>1e-9,(c['name'],vol)
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
 a=np.linalg.norm(n,axis=1);assert a.min()>1e-10,(c['name'],a.min())
 u=np.asarray(UV);ua=np.abs(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0]));assert ua.min()>1e-10,(c['name'],ua.min())
 edges=defaultdict(list)
 for i,ff in enumerate(f):
  for x,y in zip(ff,np.roll(ff,-1)):edges[tuple(sorted((x,y)))].append(x<y)
 assert all(len(x)==2 and x[0]!=x[1] for x in edges.values())
 e=len(v)-len(edges)+len(f);assert e==(0 if cyclic else 2),(c['name'],e)
 vn=np.zeros_like(v)
 for i,ff in enumerate(f):
  for j,q in enumerate(ff):
   x=v[ff[(j+1)%3]]-v[q];y=v[ff[(j+2)%3]]-v[q]
   ang=math.acos(np.clip(x@y/(np.linalg.norm(x)*np.linalg.norm(y)),-1,1));vn[q]+=n[i]/a[i]*ang
 vn/=np.linalg.norm(vn,axis=1,keepdims=True)
 return v,f,vn,UV,{'component':c['name'],'triangles':len(f),'vertices':len(v),'closed_oriented_edges':len(edges),'Euler':e,'solid_volume_m3':float(vol),'bounds_m':[v.min(0).tolist(),v.max(0).tolist()],'min_source_uv_area2':float(ua.min()),'min_source_face_area2_m2':float(a.min()),'role_triangles':dict(Counter(RO))}
def fmt(row):return ' '.join(f'{i:.8f}'.rstrip('0').rstrip('.') if i else '0' for i in row)
def write_mesh(key,p,lod):
 path=HOST/'Map001/Props'/key/'meshes'/f'SM_{p["name"]}_{lod}.obj';path.parent.mkdir(parents=True,exist_ok=True)
 pos=uvpos=0;rec=[]
 with path.open('w') as o:
  o.write('# Original editable layered ceramic fixture and passive decorative components, +Y up metres.\n'+'o '+p['name']+'\n')
  for c in p['components']:
   v,f,n,uv,r=make_component(c,lod,p['near_n'] if lod=='Near' else p['far_n']);rec.append(r)
   pool={};uu=[];idx=[]
   for tri in uv:
    row=[]
    for u in tri:
     u=tuple(round(float(x),8) for x in u)
     if u not in pool:pool[u]=len(uu)+uvpos+1;uu.append(u)
     row.append(pool[u])
    idx.append(row)
   o.write('# component: '+c['name']+'\n')
   for x in v:o.write('v '+fmt(x)+'\n')
   for x in uu:o.write('vt '+fmt(x)+'\n')
   for x in n:o.write('vn '+fmt(x)+'\n')
   for fr,ur in zip(f,idx):o.write('f '+' '.join(f'{int(x)+pos+1}/{int(u)}/{int(x)+pos+1}' for x,u in zip(fr,ur))+'\n')
   pos+=len(v);uvpos+=len(uu)
 return {'asset_id':key,'lod':lod,'file':str(path.relative_to(HOST)),'triangles':sum(r['triangles'] for r in rec),'components':rec,'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
def scene(key,p):
 path=HOST/'Map001/Props'/key/f'{key}.tscn';num=4+len(p['collision'])
 lines=[f'[gd_scene load_steps={num} format=3]',f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_Near.obj" id="n"]',f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_Far.obj" id="f"]','[ext_resource type="Material" path="../C-BATHROOM_FIXTURE-001/FenCivicCeramic.tres" id="m"]']
 vec=lambda q:'Vector3('+','.join(str(x) for x in q)+')'
 for n,ctr,size in p['collision']:
  lines +=[f'[sub_resource type="BoxShape3D" id="{n}"]',f'size = {vec(size)}']
 lines +=[f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{key}"','metadata/placement = "Static decorative bathroom fixture, y0 floor seat. Coarse explicit static source-bounded proxies only, no operational hardware."','metadata/approval = "Source-first draft held. Independent full optics and actual receiver/performance not yet available."','[node name="Near" type="MeshInstance3D" parent="."]','mesh = ExtResource("n")','material_override = ExtResource("m")',f'visibility_range_end = {p["lod"]}','[node name="Far" type="MeshInstance3D" parent="."]','mesh = ExtResource("f")','material_override = ExtResource("m")',f'visibility_range_begin = {p["lod"]}','visibility_range_end = 32.0','[node name="StaticFixtureEnvelope" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for n,ctr,size in p['collision']:
  lines +=[f'[node name="{n}" type="CollisionShape3D" parent="StaticFixtureEnvelope"]',f'position = {vec(ctr)}',f'shape = SubResource("{n}")']
 path.write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
 import warnings;warnings.filterwarnings('ignore',category=DeprecationWarning)
 t=time.monotonic();rows=[]
 for k,p in PROPS.items():
  for lod in ['Near','Far']:rows.append(write_mesh(k,p,lod))
  scene(k,p)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{k:{'name':p['name'],'lod':p['lod'],'probe':p['shape_probe'],'collision_probe':p['collision_probe'],'collision':p['collision'],'triangles':{r['lod']:r['triangles'] for r in rows if r['asset_id']==k}} for k,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['triangles'],len(r['components'])) for r in rows])
