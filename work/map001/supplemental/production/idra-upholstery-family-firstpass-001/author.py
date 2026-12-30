"""Original distinct static upholstered seating family. Reuses exact source role shader/texture
Idra 66mm authored hopsack / corded / felt, Sella original .8m source timber and end grain.
Requires exact previous Sella author helper adjacent (not duplicated in publication)."""
from pathlib import Path
from collections import defaultdict
import numpy as np,math,json,hashlib,time
from exact_prior_sella_author import make as wood_make,outline_rect,rect,box_proxy
ROOT=Path(__file__).resolve().parent; HOST=ROOT/'host'
def soft(name,c,size,ax,r,grade='upholstery'):
 return {'name':name,'kind':'soft','center':c,'size':size,'axis':ax,'r':r,'role':'cloth','grade':grade}
def welt(name,c,size,ax,r,cord=.003):
 return {'name':name,'kind':'welt','center':c,'size':size,'axis':ax,'r':r,'cord':cord,'role':'cloth','grade':'corded'}
def add_seat(P,J,tag,c,size,ax,r):
 P.append(soft(tag,c,size,ax,r))
 # Physical piping follows the full bulged side section, with actual partial embedding.
 P.append(welt(tag+'Welt',c,size,ax,r))
 J.append((tag,tag+'Welt'))
def legs(P,J,coords,frame,y=.155):
 for i,(x,z) in enumerate(coords):
  tag='Foot'+str(i)
  P.append(soft(tag+'Felt',(x,.003,z),(.059,.006,.059),1,.009,'felt'))
  P.append(rect(tag,(x,(y+.005)/2,z),(.066,y-.005,.066),1,1,.010,.003))
  J.extend([(tag+'Felt',tag),(tag,frame if isinstance(frame,str)else frame[i])])
def armchair():
 P=[];J=[];feet=[(-.309,-.292),(.309,-.292),(-.309,.286),(.309,.286)]
 P.extend([rect('TimberBase',(0,.175,0),(.720,.064,.660),1,0,.013,.003),
  soft('Apron',(0,.300,0),(.752,.195,.710),1,.045)])
 legs(P,J,feet,'TimberBase',.153)
 J.append(('TimberBase','Apron'))
 add_seat(P,J,'CrownedSeat',(0,.456,.044),(.561,.146,.606),1,.084)
 add_seat(P,J,'HighBack',(0,.708,-.277),(.665,.674,.181),2,.11)
 add_seat(P,J,'LeftPaddedArm',(-.329,.516,.018),(.147,.327,.655),1,.058)
 add_seat(P,J,'RightPaddedArm',(.329,.516,.018),(.147,.327,.655),1,.058)
 P.extend([soft('LeftShoulderWing',(-.293,.862,-.222),(.105,.360,.202),0,.069),soft('RightShoulderWing',(.293,.862,-.222),(.105,.360,.202),0,.069)])
 J.extend([('Apron','CrownedSeat'),('Apron','HighBack'),('Apron','LeftPaddedArm'),('Apron','RightPaddedArm'),('HighBack','LeftShoulderWing'),('HighBack','RightShoulderWing')])
 collision=[box_proxy('Base',(0,.30,0),(.716,.32,.676)),box_proxy('Seat',(0,.456,.044),(.53,.13,.57)),box_proxy('Back',(0,.708,-.277),(.61,.63,.156)),box_proxy('LeftArm',(-.329,.516,.018),(.13,.30,.61)),box_proxy('RightArm',(.329,.516,.018),(.13,.30,.61))]
 return P,J,feet,collision,{'seat':[0,.044,.515,.54],'low':[0,1.0,.0,.185],'clear':[0,.075,.02]}
def daybed():
 P=[];J=[];feet=[(-.747,-.293),(.747,-.293),(-.747,.293),(.747,.293)]
 P.extend([rect('SolidLowPlatform',(0,.212,0),(1.746,.134,.755),1,0,.026,.008),rect('LongFrontRail',(0,.176,.335),(1.706,.101,.046),2,0,.009,.003)])
 legs(P,J,feet,'SolidLowPlatform',.160)
 J.append(('SolidLowPlatform','LongFrontRail'))
 add_seat(P,J,'LongDaybedSeat',(0,.373,.005),(1.693,.208,.712),1,.089)
 add_seat(P,J,'RaisedOneEnd',(-.753,.494,.0),(.229,.435,.687),0,.095)
 add_seat(P,J,'ShortRearHeadSupport',(-.474,.487,-.271),(.706,.362,.176),2,.072)
 J.extend([('SolidLowPlatform','LongDaybedSeat'),('RaisedOneEnd','LongDaybedSeat'),('ShortRearHeadSupport','LongDaybedSeat'),('RaisedOneEnd','ShortRearHeadSupport')])
 collision=[box_proxy('Platform',(0,.212,0),(1.704,.125,.72)),box_proxy('LongSeat',(0,.373,.005),(1.632,.19,.67)),box_proxy('EndArm',(-.753,.494,0),(.20,.40,.64)),box_proxy('RearHead',(-.474,.487,-.271),(.66,.33,.151))]
 return P,J,feet,collision,{'seat':[.38,.005,.462,.49],'low':[.37,.60,.0,.19],'clear':[.33,.075,.02]}
def sectional():
 P=[];J=[];feet=[(-.787,-.622),(.0,-.622),(-.787,-.135),(.0,-.135),(.279,-.622),(.757,-.622),(.279,.622),(.757,.622)]
 P.extend([rect('A_TimberPlatform',(-.389,.183,-.38),(1.015,.072,.713),1,0,.012,.003),rect('B_TimberPlatform',(.49,.183,0),(.762,.072,1.475),1,2,.012,.003),
  soft('A_LowApron',(-.389,.303,-.38),(1.027,.181,.72),1,.042),soft('B_LongApron',(.49,.303,0),(.775,.181,1.49),1,.042)])
 legs(P,J,feet,['A_TimberPlatform']*4+['B_TimberPlatform']*4,.156)
 J.extend([('A_TimberPlatform','A_LowApron'),('B_TimberPlatform','B_LongApron'),('A_LowApron','B_LongApron')])
 add_seat(P,J,'A_WideSeat',(-.399,.449,-.332),(1.003,.127,.625),1,.064)
 add_seat(P,J,'B_ChaiseSeat',(.491,.449,.005),(.746,.127,1.431),1,.064)
 add_seat(P,J,'A_Back',(-.399,.622,-.669),(.997,.458,.155),2,.075)
 add_seat(P,J,'B_RearBack',(.491,.622,-.669),(.751,.458,.155),2,.075)
 add_seat(P,J,'B_RightSide',(.791,.589,-.207),(.152,.404,.865),0,.072)
 J.extend([('A_LowApron','A_WideSeat'),('B_LongApron','B_ChaiseSeat'),('A_Back','A_LowApron'),('B_RearBack','B_LongApron'),('B_RightSide','B_LongApron'),('B_RightSide','B_RearBack')])
 collision=[box_proxy('LeftBase',(-.389,.303,-.38),(1.0,.24,.69)),box_proxy('LongBase',(.49,.303,0),(.743,.24,1.45)),box_proxy('WideSeat',(-.399,.449,-.332),(.96,.11,.59)),box_proxy('LongSeat',(.491,.449,.005),(.70,.11,1.38)),box_proxy('RearA',(-.399,.622,-.669),(.957,.422,.133)),box_proxy('RearB',(.491,.622,-.669),(.717,.422,.133)),box_proxy('RightSide',(.791,.595,-.207),(.132,.36,.82))]
 return P,J,feet,collision,{'seat':[.49,.38,.499,.53],'low':[-.39,.90,0,.19],'clear':[.40,.075,.0]}
PROPS={}
for aid,name,fn,desc,receiver in [
 ('C-SOFA-002','DunwickHighbackWingChair',armchair,'Single raised high-back reading chair with distinct arm/shoulder wings, shaped seat/back and actual four low timber feet. Distinct from 001 two-seater and original Idra exposed-frame chair.',[-.10,.23]),
 ('C-SOFA-003','BrookfieldAsymmetricDaybed',daybed,'Long exposed timber platform, one raised padded end/short rear support and continuous deep single lounging cushion; non-symmetrical reclining furnishing.',[.02,.21]),
 ('C-SOFA-004','HenswickCornerChaiseSofa',sectional,'Original L-plan sectional with actual long chaise and short crosswise seat, two physical base pieces, split cushion/back seam and asymmetric side.',[-.02,.19])]:
 P,J,feet,C,feature=fn();PROPS[aid]={'name':name,'purpose':desc,'components':P,'joins':J,'seats':[[x+dx,z+dz]for x,z in feet for dx,dz in [(0,0),(.012,0),(-.012,0),(0,.012),(0,-.012)]],'foot_centers':feet,'collision':C,'feature':feature,'receiver':receiver,'lod':7.5}
def solid_finish(v,f,c):
 v=np.asarray(v);f=np.asarray(f);vol=np.einsum('ij,ij->i',v[f[:,0]],np.cross(v[f[:,1]],v[f[:,2]])).sum()/6
 if vol<0:f=f[:,::-1];vol=-vol
 n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);a=np.linalg.norm(n,axis=1);assert a.min()>1e-10,(c['name'],a.min())
 n/=a[:,None];edges=defaultdict(list);adj=defaultdict(list)
 for i,t in enumerate(f):
  for x in t:adj[x].append(i)
  for x,y in zip(t,np.roll(t,-1)):edges[tuple(sorted((x,y)))].append(x<y)
 eu=len(v)-len(edges)+len(f)
 assert vol>1e-10 and all(len(x)==2 and x[0]!=x[1]for x in edges.values()) and eu==(0 if c['kind']=='welt' else 2),(c['name'],eu)
 return v,f,n,adj,{'component':c['name'],'role':c['role'],'grade':c.get('grade','wood'),'triangles':len(f),'vertices':len(v),'component_bounds':[v.min(0).tolist(),v.max(0).tolist()],'volume_m3':float(vol),'closed_edges':len(edges),'Euler':eu}
def make(c,lod):
 if c['role']=='wood':return wood_make(c,lod)
 center=np.array(c['center'],float);ax=c['axis'];ort=[i for i in range(3)if i!=ax];d=np.array(c['size']);th=d[ax];w,h=d[ort]/2;r=min(c['r'],w*.45,h*.45)
 V=[];F=[]
 def vv(a,p):
  v=center.copy();v[ax]+=a;v[ort]+=p;V.append(v);return len(V)-1
 if c['kind']=='welt':
  # Actual cross-section and continuously closed tube at cushion maximum waist.
  s=8 if lod=='Near' else 4;outline=outline_rect(w,h,r,s)
  nr=8 if lod=='Near' else 6;q=[]
  for i,p in enumerate(outline):
   tan=outline[(i+1)%len(outline)]-outline[i-1];tan/=np.linalg.norm(tan);normal=np.array([tan[1],-tan[0]])
   q.append([vv(c['cord']*math.sin(2*math.pi*j/nr),p+normal*c['cord']*math.cos(2*math.pi*j/nr))for j in range(nr)])
  for i,a in enumerate(q):
   b=q[(i+1)%len(q)]
   for j in range(nr):
    k=(j+1)%nr;F.extend([[a[j],a[k],b[k]],[a[j],b[k],b[j]]])
 else:
  # Real smoothly rounded body section; fuller midsection and broad crown.
  # Outer ring transitions in physical mm, not normal-map facsimiles.
  s=7 if lod=='Near' else 3;edge=min(th*.37,r*.68)
  rings=[]
  profile=[(-.5*th,edge),(-.46*th,.46*edge),(-.32*th,.12*edge),(0,0),(.32*th,.12*edge),(.46*th,.46*edge),(.5*th,edge)]
  for a,b in profile:rings.append([vv(a,p)for p in outline_rect(w-b,h-b,max(r-b,r*.35),s)])
  n=len(rings[0]);bottom=vv(-th*.5,[0,0]);top=vv(th*.5,[0,0])
  for i in range(n):F.append([bottom,rings[0][(i+1)%n],rings[0][i]])
  for a,b in zip(rings,rings[1:]):
   for i in range(n):j=(i+1)%n;F.extend([[a[i],a[j],b[j]],[a[i],b[j],b[i]]])
  for i in range(n):F.append([top,rings[-1][i],rings[-1][(i+1)%n]])
 return solid_finish(V,F,c)
def write_mesh(aid,p,lod,role):
 target=HOST/'Map001/Props'/aid/'meshes'/f'SM_{p["name"]}_{role}_{lod}.obj';target.parent.mkdir(parents=True,exist_ok=True)
 V=[];Uvs=[];Ns=[];Faces=[];records=[]
 for seed,c in enumerate([c for c in p['components']if c['role']==role],1):
  v,f,n,adj,rec=make(c,lod);base=len(V);V.extend(v);start=len(Faces);cut=0;minuv=1e9
  for j,row in enumerate(f):
   dom=int(np.argmax(abs(n[j])));g=c.get('grain',0);uv=[];corn=[]
   for i in row:
    a=v[i];nn=n[adj[i]];sm=nn[(nn@n[j])>.82].sum(0);sm/=np.linalg.norm(sm)
    if role=='wood':
     if dom!=g:cross=3-dom-g;u=.097*seed+a[cross]/.80;w=.143*seed+a[g]/.80
     else:
      rem=[q for q in range(3)if q!=g];u=64+(a[rem[0]]-v[:,rem[0]].min())/.095+(seed%5)*.22;w=100+(a[rem[1]]-v[:,rem[1]].min())/.095
      cut+=1
    else:
     px,pz=([2,1]if dom==0 else [0,2]if dom==1 else[0,1]);u=.12+a[px]/.066;w=.25+a[pz]/.066+{'upholstery':0,'corded':40,'felt':85}[c['grade']]
    uv.append((u,w));Uvs.append((round(float(u),7),round(float(w),7)));Ns.append(tuple(round(float(x),7)for x in sm));corn.append((base+int(i)+1,len(Uvs)-1,len(Ns)-1))
   # positive chart area on actual source corner UV; original exact shader roles.
   a,b,c0=np.array(uv);m=abs((b[0]-a[0])*(c0[1]-a[1])-(b[1]-a[1])*(c0[0]-a[0]));assert m>1e-12,(aid,rec['component'],j,m);minuv=min(minuv,m);Faces.append(corn)
  rec.update({'face_start':start,'face_end':len(Faces),'source_cut_end_triangles':cut//3,'min_source_uv_area2':float(minuv)});records.append(rec)
 uvmap={x:i+1 for i,x in enumerate(dict.fromkeys(Uvs))};nmap={x:i+1 for i,x in enumerate(dict.fromkeys(Ns))}
 fmt=lambda x:' '.join(f'{i:.7f}'.rstrip('0').rstrip('.')if i else '0'for i in x)
 with target.open('w')as o:
  o.write(f'# Original editable metric closed furniture parts, physical upholstery and timber; exact prior {role} material.\no {p["name"]}_{role}_{lod}\n')
  for x in V:o.write('v '+fmt(x)+'\n')
  for x in uvmap:o.write('vt '+fmt(x)+'\n')
  for x in nmap:o.write('vn '+fmt(x)+'\n')
  for q in records:
   o.write('# component: '+q['component']+'\n')
   for f in Faces[q['face_start']:q['face_end']]:o.write('f '+' '.join(f'{i}/{uvmap[Uvs[j]]}/{nmap[Ns[k]]}'for i,j,k in f)+'\n')
 return {'asset_id':aid,'lod':lod,'role':role,'file':str(target.relative_to(HOST)),'triangles':len(Faces),'components':records,'bytes':target.stat().st_size,'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
def scene(aid,p):
 path=HOST/'Map001/Props'/aid/f'{aid}.tscn';out=['[gd_scene format=3]']
 for role,mat in [('wood','C-TABLE-003/MAT_SellaWood.tres'),('cloth','C-CHAIR-003/MAT_IdraUpholstery.tres')]:
  out.append(f'[ext_resource type="Material" path="../{mat}" id="m_{role}"]')
  for lod in ['Near','Far']:out.append(f'[ext_resource type="ArrayMesh" path="meshes/SM_{p["name"]}_{role}_{lod}.obj" id="{lod}_{role}"]')
 vec=lambda q:'Vector3('+','.join(f'{v:.6f}'for v in q)+')'
 for c in p['collision']:out+= [f'[sub_resource type="BoxShape3D" id="{c["name"]}"]',f'size = {vec(c["size"])}']
 out+=[f'[node name="{p["name"]}" type="Node3D"]',f'metadata/asset_id = "{aid}"','metadata/approval = "Native/source-first held draft; no visual, target-map, perf or AAA approval."']
 for lod in ['Near','Far']:
  for role in ['cloth','wood']:
   out+=[f'[node name="{lod}_{role}" type="MeshInstance3D" parent="."]',f'mesh = ExtResource("{lod}_{role}")',f'material_override = ExtResource("m_{role}")',f'visibility_range_end = {p["lod"] if lod=="Near"else 38.0}']
   if lod=='Far':out.append(f'visibility_range_begin = {p["lod"]}')
 out+=['[node name="StaticFurnitureProxy" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 0']
 for c in p['collision']:out+=[f'[node name="{c["name"]}" type="CollisionShape3D" parent="StaticFurnitureProxy"]',f'position = {vec(c["center"])}',f'shape = SubResource("{c["name"]}")']
 path.write_text('\n'.join(out)+'\n')
if __name__=='__main__':
 t=time.monotonic();rows=[]
 for aid,p in PROPS.items():
  for lod in ['Near','Far']:
   for role in ['wood','cloth']:rows.append(write_mesh(aid,p,lod,role))
  scene(aid,p)
 (ROOT/'source-geometry-checks.json').write_text(json.dumps({'profiles':PROPS,'results':rows},indent=2)+'\n')
 (HOST/'native_cfg.json').write_text(json.dumps({'specs':{aid:{**{k:p[k]for k in ['name','seats','foot_centers','feature','receiver','collision','lod']},'mesh_results':[{k:r[k]for k in ['role','lod','triangles','components']}for r in rows if r['asset_id']==aid]}for aid,p in PROPS.items()}},indent=2)+'\n')
 print('generation_elapsed_s',time.monotonic()-t,[(r['asset_id'],r['lod'],r['role'],r['triangles'],len(r['components']))for r in rows])
