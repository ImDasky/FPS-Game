"""Original inert decorative Rookery Court unplanted masonry planter. Real closed wedges with registered 16-bit source variation, no physics engineering."""
from pathlib import Path
import sys,os,json,math,hashlib
from collections import defaultdict
import numpy as np
from scipy.ndimage import gaussian_filter
from PIL import Image
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-PLANTER-004';O=R/'proof';A.mkdir(parents=True,exist_ok=True);(A/'meshes').mkdir(exist_ok=True);(A/'materials').mkdir(exist_ok=True)
helper=R.parent/'branwick/author/closed_mesh.py';assert hashlib.sha256(helper.read_bytes()).hexdigest()==json.loads((R/'registered-source-helper.json').read_text())['sha256'];sys.path.insert(0,str(helper.parent))
from closed_mesh import Part
stock=json.loads((R/'registered-stock.json').read_text())
h=Path(os.environ.get('ROOKERY_REGISTERED_HEIGHT',str(R.parent.parent/'arch-recovery/corner-003/donors/stone/worn_rock_natural_01_disp_2k.png')))
assert hashlib.sha256(h.read_bytes()).hexdigest()==stock[h.name]['sha256'];height=np.asarray(Image.open(h),dtype=float)/65535.;height=gaussian_filter(height,1.8,mode='wrap')
PI=math.pi;N=10;PITCH=.86;SOURCE_MED=float(np.median(height));SOURCE_REFERENCE_PEAK=float(np.quantile(height,.86))
UV_PLAN={(q["course"],q["block"]):tuple(q["new_offset"])for q in json.loads((O/"uv-source-region-selection.json").read_text())["rows"]}
def huv(u,v):
 u=(u%1)*2048;v=((1-v)%1)*2048;i=int(u)%2048;j=int(v)%2048;x=u-int(u);y=v-int(v)
 return float((1-y)*((1-x)*height[j,i]+x*height[j,(i+1)%2048])+y*((1-x)*height[(j+1)%2048,i]+x*height[(j+1)%2048,(i+1)%2048]))
def polar(r,y,t):return (r*math.cos(t),y,r*math.sin(t))
def canonical_angle(x,z,center):
 a=math.atan2(z,x);return center+((a-center+PI)%(2*PI)-PI)
def uv_side(t,y,off):return t*.5/PITCH+off[0],y/PITCH+off[1]
def uv_top(t,r,off):return t*.5/PITCH+off[0],r/PITCH+off[1]+.41
def course_defs():
 return [dict(y0=.054,y1=.208,ri=.350,ro=.512,phase=0.,gap=.0058),dict(y0=.216,y1=.370,ri=.350,ro=.512,phase=.5,gap=.0063),dict(y0=.377,y1=.459,ri=.313,ro=.539,phase=.25,gap=.0055)]
def edge_theta(i,c):
 return 2*PI/N*(i+c['phase'])+.012*math.sin(i*2*PI/N*3+c['phase']*2)
def wedge(course,i,c,near,samples):
 y0,y1,ri,ro=(c[k]for k in ('y0','y1','ri','ro'));height_=y1-y0;be=.0055 if course<2 else .0075
 a=edge_theta(i,c)+c['gap']/(2*ro);b=edge_theta(i+1,c)-c['gap']/(2*ro);center=(a+b)/2;rm=(ri+ro)/2;ym=(y0+y1)/2
 p=Part(('Coping'if course==2 else'StoneCourse'+str(course+1))+'_Individually_Closed_Block_%02d'%i,'coping'if course==2 else'stone')
 p.theta_center=center;p.uvoff=UV_PLAN[(course,i)]
 # The profile has actual bevels and physically spaced face levels. Top coping receives an extra radial cut for a true worn crest.
 if near:
  prof=[(ri+be,y0,'bottom'),(ro-be,y0,'bottom'),(ro,y0+be,'outer')]
  prof += [(ro,y0+height_*f,'outer')for f in (.18,.29,.41,.53,.65,.77,.88)]
  prof += [(ro,y1-be,'outer'),(ro-be,y1,'top'),(ro*.76+ri*.24,y1,'top'),(rm,y1,'top'),(ro*.24+ri*.76,y1,'top'),(ri+be,y1,'top'),(ri,y1-be,'inner')]
  prof += [(ri,y0+height_*f,'inner')for f in (.80,.63,.46,.29,.16)]
  prof += [(ri,y0+be,'inner')]
  tvals=[0,.04,.13,.23,.33,.43,.54,.64,.74,.82,.91,.96,1]
 else:
  prof=[(ri+be,y0,'bottom'),(ro-be,y0,'bottom'),(ro,y0+be,'outer'),(ro,y1-be,'outer'),(ro-be,y1,'top'),(ri+be,y1,'top'),(ri,y1-be,'inner'),(ri,y0+be,'inner')]
  tvals=[0,.09,.48,.91,1]
 rings=[]
 for t in tvals:
  th=a+(b-a)*t
  # End arris bevel and two mild local chips intentionally based on exposed edge position; not arbitrary random noise.
  end=(.07 if t in (0,1) else 0.)
  q=[]
  fade=math.sin(PI*t)**.65 if t not in (0,1) else 0.
  for j,(r,y,role) in enumerate(prof):
   r0=r+(rm-r)*end;y0p=y+(ym-y)*end;d=0.
   if near and role in ('outer','inner','top'):
    uv=uv_top(th,r,p.uvoff)if role=='top'else uv_side(th,y,p.uvoff)
    sample=huv(*uv)
    # Finer actual source-aligned displaced grids. Dressed stone relief predominantly recesses
    # from an authored near-high source datum; no random noise or new height maps.
    amp=.031 if role=='outer'else(.022 if role=='top'else .020)
    venv=(min(1.,max(0.,min((y-y0)/height_,(y1-y)/height_)*5.))if role in ('outer','inner')else min(1.,max(0.,min((r-ri)/(ro-ri),(ro-r)/(ro-ri))*5.)))
    d=float(np.clip((sample-SOURCE_REFERENCE_PEAK)*amp,-.011,.0025))*fade*(.15+.85*venv)
    # Limited physical cut-edge erosion on a few stones, preserves mating gap.
    chip=(.0027 if (i+course)%4==0 and ((role=='outer'and abs(y-(y1-be))<1e-8)or(role=='top'and abs(r-(ro-be))<1e-8)) and t in (.23,.43)else 0.)
    if role=='outer':r0+=d-chip
    elif role=='inner':r0-=d
    else:y0p+=d-chip
    if len(samples)<40 and role=='outer' and t not in (0,1): samples.append({'block':p.name,'u':uv[0],'v':uv[1],'source_height_normalized':sample,'radial_source_delta_m':d,'separate_edge_chip_m':chip})
   # Subtle block-to-block broad shape irregularity, bounded independently of stock height.
   if role=='outer':r0+=.0018*math.sin(i*1.7+course)*fade
   q.append(polar(r0,y0p,th))
  rings.append(p.ring(q))
 p.seal([[p.vtx(polar(rm,ym,a))]]+rings+[[p.vtx(polar(rm,ym,b))]])
 return p
def continuous_ring(name,role,profile,near):
 p=Part(name,role);n=64 if near else 30
 # Avoid exact radial ray on a longitudinal outer/inner triangle branch at pi; closed shell unchanged.
 rr=[p.ring([polar(rad,y,2*PI*k/n+.017)for k in range(n)]) for rad,y in profile];return p.seal(rr,True)
def disk(name,role,profile,near):
 p=Part(name,role);n=64 if near else 30
 rr=[p.ring([polar(rad,y,2*PI*k/n)for k in range(n)]if rad else [(0,y,0)])for rad,y in profile];return p.seal(rr)
def make(near,samples):
 # Mortar/liner is physically recessed behind masonry seams; true cavity and separate floor.
 out=[disk('Closed_Precast_Planted_Court_Foundation','mortar',[(0,0),(.465,0),(.489,.008),(.489,.049),(.482,.064),(0,.064)],near),
      continuous_ring('Recessed_Continuous_Mortar_And_Liner','mortar',[(.362,.052),(.496,.052),(.496,.412),(.362,.412)],near),
      disk('Separate_Recessed_Empty_Planter_Floor','mortar',[(0,.057),(.370,.057),(.370,.072),(.357,.082),(0,.082)],near)]
 for k,c in enumerate(course_defs()):
  for i in range(N):out.append(wedge(k,i,c,near,samples))
 return out
def uvs(p,vv,nn):
 x,y,z=vv.T;axis=int(np.argmax(np.abs(nn)));rad=np.hypot(x,z)
 if hasattr(p,'uvoff'):
  t=np.array([canonical_angle(xx,zz,p.theta_center)for xx,zz in zip(x,z)])
  # Use angular/radial coordinates for top bands; angle/height for side bands.
  uv=np.array([uv_top(tt,rr,p.uvoff)if abs(nn[1])>.70 else uv_side(tt,yy,p.uvoff)for tt,rr,yy in zip(t,rad,y)])
 else:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/1.05
 area=lambda u:abs(np.linalg.det(np.stack([u[1]-u[0],u[2]-u[0]])))
 if area(uv)<1e-10:uv=vv[:,[(2,1),(0,2),(0,1)][axis]]/PITCH
 assert area(uv)>1e-14,(p.name,axis,vv)
 return uv
def write_mesh():
 stats={};samples=[]
 for tier in ('Near','Far'):
  parts=defaultdict(list);stats[tier]=[]
  for q in make(tier=='Near',samples):parts[q.role].append(q)
  for role,grp in parts.items():
   vs=[];uvs_=[];ns=[];uvindex={};nindex={};fl=[];offs=0
   def idx(d,arr,vec,precision):
    k=tuple(round(float(a),precision)for a in vec)
    if k not in d:d[k]=len(arr)+1;arr.append(k)
    return d[k]
   for q in grp:
    v,f,fn,vn,m=q.compute();stats[tier].append(m);fl.append('o '+q.name);vs.extend(v)
    for fs,nn in zip(f,fn):
     vv=v[fs];nr=vn[fs].copy()
     if abs(nn[1])>.995: nr[:]=nn
     uv=uvs(q,vv,nn)
     fl.append('f '+' '.join('%d/%d/%d'%(offs+int(a)+1,idx(uvindex,uvs_,uv[k],6),idx(nindex,ns,nr[k],6))for k,a in enumerate(fs)))
    offs+=len(v)
   lines=['# Rookery Court original SI Y-up closed stone masonry wedges; no commercial geometry.']+['v %.7f %.7f %.7f'%tuple(q)for q in vs]+['vt %.6f %.6f'%q for q in uvs_]+['vn %.6f %.6f %.6f'%q for q in ns]+fl
   (A/'meshes'/f'SM_RookeryCourt_{role}_{tier}.obj').write_text('\n'.join(lines)+'\n')
 (O/'geometry.json').write_text(json.dumps(stats,indent=2)+'\n');(O/'source-relief-witness.json').write_text(json.dumps({'scope':'Actual archived 16-bit Poly Haven Worn Rock Natural 01 original height, exact digest pinned, light filtered at 1.8px; dense UV-aligned physically displaced near grid, high source datum, bounded 11mm negative / 2.5mm positive range with edge taper; no random noise; uncalibrated artistic magnitude. Far vertex geometry and physical collision unchanged. Individual volume, bevel, joints and authored limited edge chips are real.','source_height_median':SOURCE_MED,'source_reference_86pct':SOURCE_REFERENCE_PEAK,'physical_source_deltas_first_40':samples,'source_pitch_artistic_m':PITCH,'courses':course_defs()},indent=2)+'\n');return stats
def make_materials():
 roles={}
 for role in ['stone','coping','mortar']:
  pref='TEX_URB_Concrete_Cast_001_'if role=='mortar'else'TEX_URB_Stone_Plinth_001_'
  paths={k:stock[pref+v+'.png']['godot_path']for k,v in [('base','BaseColor'),('normal','NormalGL'),('rough','Roughness'),('ao','AO')]}
  for k,q in paths.items():
   p=P/q;assert hashlib.sha256(p.read_bytes()).hexdigest()==stock[p.name]['sha256']
  col=[.57,.55,.51] if role=='mortar' else ([.90,.90,.86]if role=='coping'else [1.,.98,.94])
  spec={'paths':paths,'tint_linear':col,'normal_strength':.74 if role=='mortar'else .83,'roughness_factor':1.,'metallic':0.}
  roles[role]=spec
  lines=['[gd_resource type="StandardMaterial3D" load_steps=5 format=3]']
  lines+=['[ext_resource type="Texture2D" path="res://'+q+'" id="'+k+'"]'for k,q in paths.items()]
  lines+=['','[resource]','resource_name = "Rookery Court | '+role+'"','albedo_color = Color('+', '.join(map(str,col))+', 1)','albedo_texture = ExtResource("base")','metallic = 0.0','roughness = 1.0','roughness_texture = ExtResource("rough")','roughness_texture_channel = 0','normal_enabled = true','normal_texture = ExtResource("normal")','normal_scale = '+str(spec['normal_strength']),'ao_enabled = true','ao_texture = ExtResource("ao")','ao_texture_channel = 0','texture_repeat = true','texture_filter = 5']
  (A/'materials'/('MAT_RookeryCourt_'+role+'.tres')).write_text('\n'.join(lines)+'\n')
 (O/'material-roles.json').write_text(json.dumps(roles,indent=2)+'\n');return roles
def make_scene(roles):
 base='res://Map001/Props/B-PLANTER-004/';ext=[];mesh=[];sh=[];nodes=[]
 for role in roles:
  for tier in ('Near','Far'):ext.append('[ext_resource type="ArrayMesh" path="'+base+'meshes/SM_RookeryCourt_'+role+'_'+tier+'.obj" id="M_'+tier+'_'+role+'"]')
  ext.append('[ext_resource type="StandardMaterial3D" path="'+base+'materials/MAT_RookeryCourt_'+role+'.tres" id="S_'+role+'"]')
 far=defaultdict(list)
 for q in make(False,[]):far[q.role].append(q)
 for role,grp in far.items():
  v=[]
  for q in grp:
   a,f,*_=q.compute();v.extend(a[f].reshape(-1,3))
  # Exact exported Far concave shell allows true empty cavity, no hidden solid box.
  sh+=['[sub_resource type="ConcavePolygonShape3D" id="C_'+role+'"]','data = PackedVector3Array('+', '.join('%.7f, %.7f, %.7f'%tuple(q)for q in v)+')','backface_collision = true','']
  nodes+=['[node name="Collision_'+role+'" type="CollisionShape3D" parent="StaticCollision"]','shape = SubResource("C_'+role+'")','']
 for tier in ('Near','Far'):
  for role in roles:
   mesh+=['[node name="'+tier+'_'+role+'" type="MeshInstance3D" parent="."]','mesh = ExtResource("M_'+tier+'_'+role+'")','material_override = ExtResource("S_'+role+'")','visibility_range_begin = '+('0.0'if tier=='Near'else'10.0'),'visibility_range_end = '+('10.0'if tier=='Near'else'75.0'),'']
 (A/'PF_RookeryCourtEmptyMasonryPlanter.tscn').write_text('\n'.join(['[gd_scene load_steps='+str(1+len(ext)+len(far))+' format=3]','']+ext+['']+sh+['[node name="RookeryCourtEmptyMasonryPlanter" type="Node3D"]','metadata/asset_id = "B-PLANTER-004"','']+mesh+['[node name="StaticCollision" type="StaticBody3D" parent="."]','collision_layer = 1','collision_mask = 1','']+nodes)+'\n')
if __name__=='__main__':
 stats=write_mesh();make_scene(make_materials());print('ROOKERY_R2_GEOMETRY',[(t,len(v),sum(q['triangles']for q in v))for t,v in stats.items()])
