"""All readings from actual serialized native meshes. Authored analytic profiles supply only probe loci/control;
no new physical-world calibration or hardware claim."""
from pathlib import Path
import numpy as np,json,sys,hashlib,collections
from PIL import Image
import cast_profile as g
p,n=map(Path,sys.argv[1:]);h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();r=json.loads((n/'native.json').read_text());assert r['pass'];data={}
def read(k):
 f=n/(k+'.json');mesh=next(a for a in r['meshes'] if a['tier']==k);assert h(f)==mesh['actual_native_SHA']
 a=json.loads(f.read_text());first=next(q for q in a if q['role']=='AccessibleFace');V=np.asarray(first['p'])*1e3;ids=np.asarray(first['indices']);uvs=np.asarray(first['uv'])
 U=np.max(abs(uvs-np.column_stack((V[:,0]/g.W,1.-V[:,1]/g.H)))*[768,512]);trigs=V[ids]
 all_faces=np.concatenate([(np.asarray(s['p'])[np.asarray(s['indices'])]*1e3).round(5) for s in a]);tally=collections.Counter();direct=collections.Counter()
 for tri in all_faces:
  for j in range(3):
   v,w=tuple(tri[j]),tuple(tri[(j+1)%3]);key=tuple(sorted((v,w)));tally[key]+=1;direct[key]+=1 if v<w else -1
 assert set(tally.values())=={2} and set(direct.values())=={0}
 A=trigs[:,0];B=trigs[:,1]-A;C=trigs[:,2]-A;det=B[:,0]*C[:,1]-B[:,1]*C[:,0]
 def cast(x,y):
  dx=x-A[:,0];dy=y-A[:,1];u=(dx*C[:,1]-dy*C[:,0])/det;v=(B[:,0]*dy-B[:,1]*dx)/det;visible=(u>=-0.000006)&(v>=-.000006)&(u+v<=1.000006);assert np.any(visible),(k,x,y)
  zz=(A[:,2]+B[:,2]*u+C[:,2]*v)[visible];assert np.ptp(zz)<.00015,(k,x,y,zz);return float(np.max(zz))
 return cast,{'native_digest':h(f),'all_undirected_edges_have_two_contacts':len(tally),'all_oriented_edges_cancel':all(v==0 for v in direct.values()),'maximum_face_UV_error_768x512_texels':float(U)}
srcD={}
for k in ['near','far','filled_control']:
 c,v=read(k);data[k]=c;srcD[k]=v
pnt=[];sheltered_check=[];records=[];native_rub={}
for cx,cy,a,b,an,depth,phase in g.pits:
 cp=np.cos(an);sp=np.sin(an);samples=[]
 for rad,ang in [(0,0),(.28,0),(.37,1.62),(.30,3.02),(.28,5.2)]:
  xx=cx+a*rad*np.cos(ang)*cp-b*rad*np.sin(ang)*sp;yy=cy+a*rad*np.cos(ang)*sp+b*rad*np.sin(ang)*cp
  z0=data['filled_control'](xx,yy);z1=data['near'](xx,yy);z2=data['far'](xx,yy);samples.append([xx,yy,z0-z1,z0-z2])
 records.append({'center_mm':[cx,cy],'center_depth_near_mm':samples[0][2],'center_depth_far_mm':samples[0][3],'ring_burial_ranges':np.min(np.array(samples)[:,2:],axis=0).tolist(),'points':samples})
allcent=np.array([s['points'][0] for s in records]);allrad=np.vstack([s['points'] for s in records]);assert len(records)==19 and np.min(allcent[:,2:])>.058,(len(records),allcent[:,2:].min());assert np.min(allrad[:,2:])>.020,np.min(allrad[:,2:])
for x in [21,38,55,81,106,133]:
 rs={}
 for k in data:
  zbase=data[k](x,g.H-18.);zc=data[k](x,g.H-6.75);ztoe=data[k](x,g.H-10.0);rs[k]={'crest_minus_main_mm':zc-zbase,'crest_minus_recess_mm':zc-ztoe};assert zc-zbase>2.22 and zc-ztoe>2.75
 sheltered_check.append({'x_mm':x,'output':rs})
# Read original exact decoded 8-bit data at actual native projected face coordinates, bilinearly.
imgs={q['name']:q for q in r['native_textures']};P=p/'production'
def tex(fn):
 assert h(P/fn)==imgs[fn]['source_sha'];return np.asarray(Image.open(P/fn).convert('RGB'),'f')/255.
local=tex('Merrow_Local_Crest_Shelter.png');mask=tex('Merrow_Skin_AO_Rough_Metal.png')
def sample(im,u,v):
 y,x=im.shape[:2];u=u*x-.5;v=v*y-.5;i,j=int(np.floor(u)),int(np.floor(v));k=u-i;l=v-j;return (1-l)*((1-k)*im[j%y,i%x]+k*im[j%y,(i+1)%x])+l*((1-k)*im[(j+1)%y,i%x]+k*im[(j+1)%y,(i+1)%x])
for name,y0 in [('handled top crown',g.H-6.75),('sheltered root',g.H-10),('unworn flat',g.H-27),('opposite less-used crown',6.75)]:
 rr=[]
 for x0 in np.linspace(40,70,91):
  u,v=x0/g.W,1-y0/g.H;loc=sample(local,u,v);M=sample(mask,u*g.W/128,v*g.H/128);X=loc[0]*.86*(.84+.22*(1.-M[1]))*(1.-.50*loc[1])*(1.-.36*loc[2]);met=M[2]*(1-X)+.96*X;rough=M[1]*(1-X)+(.37+.125*M[1])*X
  rr.append([X,met,rough])
 native_rub[name]={'samples':len(rr),'min_median_max_contact':np.percentile(np.array(rr)[:,0],[0,50,100]).tolist(),'min_median_max_metallic':np.percentile(np.array(rr)[:,1],[0,50,100]).tolist(),'min_median_max_roughness':np.percentile(np.array(rr)[:,2],[0,50,100]).tolist()}
assert native_rub['handled top crown']['min_median_max_metallic'][1]>.63 and native_rub['sheltered root']['min_median_max_metallic'][1]<.1 and native_rub['unworn flat']['min_median_max_roughness'][1]> native_rub['handled top crown']['min_median_max_roughness'][1]+.11,native_rub
o={'id':'K-METAL-005 R1','scope':'Returned native mesh surfaces vs deliberately fully filled negative, and actual registered PBR parameter / image readbacks. No delivered graphical Godot pixels or measured real casting properties.','closed_source':srcD,'true_pits':len(records),'95_visible_pit_rays':{'center_depths_min_p50_max_mm_per_tier':np.percentile(allcent[:,2:],[0,50,100],axis=0).tolist(),'all_95_min_p50_max_mm':np.percentile(allrad[:,2:],[0,50,100],axis=0).tolist(),'max_near_reduced_depth_loss_mm':float(np.max(np.abs(allrad[:,3]-allrad[:,2]))),'groups':records},'six_crown_and_recess_sections':sheltered_check,'true_optical_state_364_sites':native_rub}
(p/'evidence/real-native-casting.json').write_text(json.dumps(o,indent=2)+'\n');print(h(p/'evidence/real-native-casting.json'),len(records),o['95_visible_pit_rays']['center_depths_min_p50_max_mm_per_tier'],native_rub)
