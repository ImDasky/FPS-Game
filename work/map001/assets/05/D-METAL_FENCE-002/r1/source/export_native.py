"""Build correct GLB from 7 original independently editable prototype meshes. 18 blade nodes reference 2 native mesh resources. No external glTF asset fabrication."""
from form_lydford import *
from form_posts import buildpost
from bake_metric_charts import add_charts
import struct
ROLE={k:('Zinc' if k=='Studs' else 'Powder')for k in ['BladeA','BladeB','MountingCarriers','PostShell','FittedCap','Sole','Studs']}
def write(tier,meshes,out):
 chunks=bytearray();j={'asset':{'version':'2.0','generator':'Original Map001 Lydford Court / paired formed slats'},'scene':0,'scenes':[{'name':'LydfordCourt','nodes':[0,1]}],'nodes':[{'name':'Span','children':[]},{'name':'Post','children':[]}],'meshes':[],'materials':[{'name':'Powder','pbrMetallicRoughness':{'baseColorFactor':[.131,.166,.135,1.],'metallicFactor':0.,'roughnessFactor':.47}},{'name':'Zinc','pbrMetallicRoughness':{'baseColorFactor':[.44,.47,.49,1.],'metallicFactor':.89,'roughnessFactor':.5}}],'buffers':[],'bufferViews':[],'accessors':[]}
 def acc(a,kind,type_,target,pos=False):
  while len(chunks)%4:chunks.extend(b'\x00')
  a=np.ascontiguousarray(a);vi=len(j['bufferViews']);j['bufferViews'].append({'buffer':0,'byteOffset':len(chunks),'byteLength':a.nbytes,'target':target});chunks.extend(a.tobytes());o={'bufferView':vi,'componentType':kind,'count':a.shape[0],'type':type_}
  if pos:o.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
  i=len(j['accessors']);j['accessors'].append(o);return i
 idx={};diag={}
 for name,m in meshes.items():
  v,f,meta=m.fixed();h,chart=add_charts([[v,v,f]]);v,f=h[0];i=len(j['meshes']);idx[name]=i
  attrs={key:acc(v[:,ls],5126,ty,34962,key=='POSITION')for key,ls,ty in [('POSITION',slice(0,3),'VEC3'),('NORMAL',slice(3,6),'VEC3'),('TEXCOORD_0',slice(6,8),'VEC2'),('TANGENT',slice(8,12),'VEC4'),('TEXCOORD_1',slice(12,14),'VEC2')]};ic=f.reshape(-1,1);dt,co=('<u2',5123)if len(v)<65536 else('<u4',5125);ii=acc(ic.astype(dt),co,'SCALAR',34963)
  j['meshes'].append({'name':name,'primitives':[{'attributes':attrs,'indices':ii,'mode':4,'material':int(ROLE[name]=='Zinc')}]});diag[name]={**meta,'uv2':chart,'final_verts':len(v),'input_material':ROLE[name]}
 def node(parent,n,m,x=None):
  i=len(j['nodes']);d={'name':n,'mesh':idx[m]}
  if x is not None:d['translation']=[x,0,0]
  j['nodes'][parent]['children'].append(i);j['nodes'].append(d)
 for i,x in enumerate(CENTRES):n=['BladeA','BladeB'][i%2];node(0,n+('%02d'%(i+1)),n,round(x,6))
 node(0,'MountingCarriers','MountingCarriers')
 for n in ['PostShell','FittedCap','Sole','Studs']:node(1,n,n)
 while len(chunks)%4:chunks.append(0)
 j['buffers']=[{'byteLength':len(chunks)}];jb=json.dumps(j,separators=(',',':')).encode();jb+=b' '*((-len(jb))%4);raw=struct.pack('<III',0x46546C67,2,28+len(jb)+len(chunks))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(chunks),0x004e4942)+chunks;p=out/('LydfordCourt-'+tier+'.glb');p.write_bytes(raw)
 return {'individual_roles':diag,'unique_meshes':len(j['meshes']),'render_mesh_instances':len(j['nodes'])-2,'real_triangles_in_assembly':sum(diag[n]['triangles']*(9 if n in ['BladeA','BladeB']else 1)for n in diag),'unique_stored_triangles':sum(d['triangles']for d in diag.values()),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('--out',required=True,type=Path);a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True);g={}
 for tier in ['Near','Far']:
  near=tier=='Near';g[tier]=write(tier,{**build(near),**buildpost(near)},a.out);print(tier,g[tier]['real_triangles_in_assembly'],g[tier]['unique_stored_triangles'],g[tier]['bytes'],g[tier]['sha256'],flush=True)
 (a.out/'geometry-register.json').write_text(json.dumps({'id':'D-METAL_FENCE-002','stage':'source/native-validation-candidate not entire art acceptance','noninterchangeability':'Folded broad open-backed slats and real fitted hollow post, not a variant of the earlier pierced rail picket.','pitch_m':2,'blade_centres':CENTRES,'per_element_which_owns_post':'Left. The next module owns shared right post; separate terminal for an isolated final run.','native_coordinates':'meters X along panel Y up +Z front; source geometry authored around junction.','material_provenance':'Two existing own authored in-game surfaces: A-DOOR_FRAME-002 powder and K-METAL-001 R2 weathered zinc, not photographed fence assets.','tiers':g},indent=2)+'\n')
