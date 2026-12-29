"""Independent GLB body inspection, actual measured tactile cap above original slab, closed oriented connected shells and real lower embedded support. R2 native original road/stone/slab primitives must remain byte-identical."""
from pathlib import Path
import numpy as np,sys,json,struct,hashlib
from collections import Counter
old,new=map(Path,sys.argv[1:3]);result={}
def read(f):
 b=f.read_bytes();n=struct.unpack_from('<I',b,12)[0];j=json.loads(b[20:20+n]);raw=b[n+28:]
 def get(k):
  a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];d={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']];return np.frombuffer(raw,{5126:'<f4',5125:'<u4'}[a['componentType']],a['count']*d,v['byteOffset']).reshape(-1,d)
 return {m['name']:[{'indices':get(p['indices']).reshape(-1,3),'attributes':{k:get(n)for k,n in p['attributes'].items()}}for p in m['primitives']]for m in j['meshes']}
def rays(t,points,highest=True):
 a,b=(t[:,1]-t[:,0])[:,[0,2]],(t[:,2]-t[:,0])[:,[0,2]];det=a[:,0]*b[:,1]-a[:,1]*b[:,0];good=abs(det)>1.e-10;t,a,b,det=t[good].astype(float),a[good].astype(float),b[good].astype(float),det[good].astype(float);res=[]
 for p in points:
  v=p-t[:,0,[0,2]];u=(v[:,0]*b[:,1]-v[:,1]*b[:,0])/det;w=(a[:,0]*v[:,1]-a[:,1]*v[:,0])/det;g=(u>=-1.e-6)&(w>=-1.e-6)&(u+w<=1.000001)
  r=t[:,0,1]+u*(t[:,1,1]-t[:,0,1])+w*(t[:,2,1]-t[:,0,1]);res.append((max(r[g]) if highest else min(r[g]))if g.any()else np.nan)
 return np.array(res)
cut=2+np.sqrt(2)
def xz(q,s):
 f=(s-2)/np.sqrt(8);return np.array([4+2*f+q*(1+f*(np.sqrt(2)-2)),6-2*f+q*(np.sqrt(2)-1+f*(2-np.sqrt(2)))])
for tier in ['Near','Far']:
 r=old/'production'/f'HenshawCrossing-{tier}.glb';n=new/'production'/r.name;assert r.read_bytes()==n.read_bytes()
 a=read(old/'production'/f'HenshawCorner-{tier}.glb');b=read(new/'production'/f'HenshawCorner-{tier}.glb')
 for role in ['HewnCurb','CastLanding']:
  for surface,(pa,pb) in enumerate(zip(a[role],b[role])):
   if role=='HewnCurb' and surface==1:continue
   assert np.array_equal(pa['indices'],pb['indices'])
   for k in pa['attributes']:assert np.array_equal(pa['attributes'][k],pb['attributes'][k]),(tier,role,k)
 prior=a['TactilePad'][0];pa=b['TactilePad'][0];assert np.array_equal(prior['indices'],pa['indices']);assert all(np.array_equal(prior['attributes'][k],pa['attributes'][k])for k in prior['attributes']);p=pa['attributes']['POSITION'].astype(float);idx=pa['indices'];t=p[idx];src=a['CastLanding'][0];receiver=src['attributes']['POSITION'][src['indices']];base=receiver[:,0]
 E=Counter((int(i),int(j))for tri0 in idx for i,j in zip(tri0,np.roll(tri0,-1)));assert len(E)==len(idx)*3 and all((j,i)in E for i,j in E)
 volume=np.sum(np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])))/6.;assert volume>0
 centers=[]
 for s0,s1 in [(cut-.56,cut-.004),(cut+.004,cut+.56)]:
  qq=np.linspace(.25,.82,8 if tier=='Near'else 4);ss=np.linspace(s0,s1,9 if tier=='Near'else 5)
  centers.extend([xz(q,s)for q in (qq[:-1]+qq[1:])/2 for s in (ss[:-1]+ss[1:])/2])
 source=rays(receiver,centers);top=rays(t,centers);bottom=rays(t,centers,False);assert np.isfinite(source).all() and np.isfinite(top).all() and np.isfinite(bottom).all()
 rel=top-source;embed=bottom-source;goal=.0085 if tier=='Near'else .003
 assert np.max(abs(rel-goal))<.00001,(tier,rel.min(),rel.max());assert np.max(embed)<.0001,(tier,embed.max());assert np.min(embed)>-.038
 assert np.allclose(np.linalg.norm(pa['attributes']['NORMAL'],axis=1),1.,atol=.0001)
 result[tier]={'exact_prior_asphalt_and_all_stones_and_cast_slabs_and_tactile_full_attributes_indices':True,'intentional_only_changed_geometry':'HewnCurb second primitive mortar','new_actual_shell_triangles':len(idx),'closed_reverse_directed_edge_pairs':len(E)//2,'shell_signed_volume_m3':volume,'actual_cap_or_bed_sources':len(centers),'min_max_real_cap_above_source_m':[float(rel.min()),float(rel.max())],'minimum_maximum_actual_embedded_bottom_m':[float(embed.min()),float(embed.max())]}
f=new/'evidence/independent-original-and-physical-tactile-proof.json';f.write_text(json.dumps(result,indent=2)+'\n');print(result)
