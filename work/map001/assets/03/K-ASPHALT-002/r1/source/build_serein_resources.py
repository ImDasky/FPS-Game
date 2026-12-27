from pathlib import Path
import numpy as np
from PIL import Image
import hashlib,json
r=Path(__file__).resolve().parents[1];p=r/'production';ev=r/'evidence';e=json.loads((ev/'authentic-spill-and-source.json').read_text());x0,y0=e['witness']['origin_x_y_pixels'];ninterval=e['witness']['size_intervals_px'];pitch=2.5/2048
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for name,wet,phys in [('Rain',1,False),('RainWitness',1,True),('NoRainWitness',0,True),('NoRain',0,False)]:
 sam=[('captured_pigment','res://textures/TEX_URB_Asphalt_Dry_001_BaseColor.png'),('captured_dry_normal','res://textures/TEX_URB_Asphalt_Dry_001_NormalGL.png'),('captured_roughness','res://textures/TEX_URB_Asphalt_Dry_001_Roughness.png'),('captured_occlusion','res://textures/TEX_URB_Asphalt_Dry_001_AO.png'),('rain_retention','Serein_RainRetention.png'),('scanned_and_liquid_normal','Serein_WetOpticalGL.png')]
 s='[gd_resource type="ShaderMaterial" load_steps=8 format=3]\n[ext_resource type="Shader" path="serein_rain.gdshader" id="s"]\n'+''.join('[ext_resource type="Texture2D" path="%s" id="t%d"]\n'%(path,i) for i,(k,path) in enumerate(sam))+'\n[resource]\nshader = ExtResource("s")\n'+''.join('shader_parameter/%s = ExtResource("t%d")\n'%(k,i) for i,(k,path) in enumerate(sam))+f'shader_parameter/after_rain = {wet:.1f}\nshader_parameter/horizontal_displaced_witness = {str(phys).lower()}\n';(p/('MAT_URB_Serein_'+name+'.tres')).write_text(s)
(p/'serein.mtl').write_text('newmtl SurveyedCourse\nKd .22 .23 .24\nnewmtl VerificationCut\nKd .16 .15 .14\n')
(p/'MAT_URB_Serein_DarkCut.tres').write_text('[gd_resource type="StandardMaterial3D" format=3]\n[resource]\nalbedo_color = Color(0.095,0.093,0.089,1)\nroughness = 0.88\n')
record={};records={}
for code,fn,step in [('WetNear','WetTop16',2),('WetFar','WetTop16',8),('ExposedBed','SettledBed16',2)]:
 Z=(np.asarray(Image.open(p/('Serein_'+fn+'.png'))).astype('d')/65535.*12.-7.)*.001;yx=np.arange(0,ninterval+1,step);assert yx[-1]==ninterval;S=len(yx);mm=Z[y0+yx[:,None],x0+yx[None,:]]
 xs=yx*pitch;oss=[];uvs=[];nms=[];faces=[];sides=[];dy,dx=np.gradient(mm,step*pitch);nn=np.stack([-dx,np.ones_like(dx),-dy],2);nn/=np.linalg.norm(nn,axis=2)[:,:,None]
 for j,i in np.ndindex((S,S)):
  oss.append([xs[i],mm[j,i],xs[j]]);uvs.append([(x0+yx[i]+.5)/2048,1.-(y0+yx[j]+.5)/2048]);nms.append(nn[j,i])
 for j in range(S-1):
  for i in range(S-1):
   a=j*S+i; b=a+1; c=a+S; d=c+1
   faces.extend([(a,c,b),(b,c,d)] if (i+j)%2==0 else [(a,c,d),(a,d,b)])
 edges=[list(range(S)),list(range(S-1,S*S,S)),list(range(S*S-1,S*(S-1)-1,-1)),list(range(S*(S-1),-1,-S))]
 for ed,normal in zip(edges,[[0,0,-1],[1,0,0],[0,0,1],[-1,0,0]]):
  ix=len(oss)
  for j,q in enumerate(ed):
   pos=oss[q];oss.extend([pos,[pos[0],-.015,pos[2]]]);uvs.extend([[j/(S-1),1.],[j/(S-1),0.]]);nms.extend([normal,normal])
  for j in range(S-1):
   a=ix+2*j;sides.extend([(a,a+2,a+1),(a+1,a+2,a+3)])
 ix=len(oss)
 for i,j in [(0,0),(S-1,0),(S-1,S-1),(0,S-1)]:oss.append([xs[i],-.015,xs[j]]);uvs.append([i/(S-1),j/(S-1)]);nms.append([0,-1,0])
 sides.extend([(ix,ix+1,ix+2),(ix,ix+2,ix+3)])
 obj=p/('SM_URB_Serein_'+code+'.obj')
 with obj.open('w') as f:
  f.write('# Original metric registered physical asphalt witness. Faces in metre space, Y-up, source chart 2.5m, no gameplay collision.\nmtllib serein.mtl\no SereinMeasuredCourse\n')
  f.writelines('v %.7f %.7f %.7f\n'%tuple(v) for v in oss);f.writelines('vt %.8f %.8f\n'%tuple(v) for v in uvs);f.writelines('vn %.6f %.6f %.6f\n'%tuple(v) for v in nms)
  for name,fs in [('SurveyedCourse',faces),('VerificationCut',sides)]:
   f.write('usemtl '+name+'\n');f.writelines('f '+' '.join('%d/%d/%d'%(q+1,q+1,q+1) for q in t)+'\n' for t in fs)
 record[code]={'obj':obj.name,'sha256':sha(obj),'bytes':obj.stat().st_size,'triangles_top':len(faces),'triangles_return_and_base':len(sides),'triangles_total':len(faces)+len(sides),'top_vertex_grid':S,'actual_y_range_mm':[float(mm.min()*1e3),float(mm.max()*1e3)]};records[code]=mm
def prefab(dry):
 f='ExposedBed' if dry else 'WetNear';mode='NoRainWitness' if dry else 'RainWitness'
 s='[gd_scene format=3]\n[ext_resource type="ArrayMesh" path="SM_URB_Serein_'+f+'.obj" id="n"]\n[ext_resource type="ShaderMaterial" path="MAT_URB_Serein_'+mode+'.tres" id="m"]\n[ext_resource type="StandardMaterial3D" path="MAT_URB_Serein_DarkCut.tres" id="c"]\n'
 if not dry:s+='[ext_resource type="ArrayMesh" path="SM_URB_Serein_WetFar.obj" id="f"]\n'
 s+='[node name="SereinWitness" type="Node3D"]\n[node name="Near" type="MeshInstance3D" parent="."]\nmesh = ExtResource("n")\nsurface_material_override/0 = ExtResource("m")\nsurface_material_override/1 = ExtResource("c")\n'
 if not dry:s+='visibility_range_end = 2.25\n[node name="Far" type="MeshInstance3D" parent="."]\nvisibility_range_begin = 2.25\nmesh = ExtResource("f")\nsurface_material_override/0 = ExtResource("m")\nsurface_material_override/1 = ExtResource("c")\n'
 (p/('PF_URB_Serein_'+('ExposedBedControl' if dry else 'RetainedRain')+'.tscn')).write_text(s)
prefab(0);prefab(1)
dep=records['WetNear']-records['ExposedBed'];assert dep.min()>-1e-10 and dep.max()>.0005
proof={'assets':record,'actual_rise_mm':np.percentile(dep*1000,[0,25,50,75,90,95,99,100]).tolist(),'footprint_m':ninterval*pitch,'fixed_y_up_sampling_xz':True,'normal_intent':'Full optical survey/condition normal projected along canonical horizontal axes for this shaped scan; never add a full sheet normal a second time to displaced geometry. Default UV material uses ordinary tangent-space normal for a flat receiving surface.'};(ev/'actual-physical-three-meshes.json').write_text(json.dumps(proof,indent=2)+'\n')
with (ev/'known-native-stations.tsv').open('w') as f:
 for j in range(4,169,9):
  for i in range(3,169,9):
   f.write('%.7f\t%.7f\t%.7f\t%.7f\n'%(i*2*pitch,j*2*pitch,records['WetNear'][j,i],records['ExposedBed'][j,i]))
print(record,flush=True)
