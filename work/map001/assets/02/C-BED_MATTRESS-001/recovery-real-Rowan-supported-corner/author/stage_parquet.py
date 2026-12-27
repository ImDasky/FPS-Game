"""Assemble only a NEW detached proof host over the functional floorless furnishing fixture and released stage of original A-FLOOR-001. Do not mutate original donors, label renderer datum as flooring, or duplicate original art in the submission."""
from pathlib import Path
import sys,json,hashlib,shutil,math,re
root=Path(__file__).resolve().parents[1];old=Path(sys.argv[1]).resolve();floor=Path(sys.argv[2]).resolve();H=root/'host'
if (H/'PF_Mere_ActualRowanFloor_Corner.tscn').exists():raise SystemExit('Finished stage exists; refuse overwrite')
if not H.exists():shutil.copytree(old,H,ignore=shutil.ignore_patterns('.godot','*.uid','export_real_receiver.gd','verify_bedside_room.gd'))
else:assert (H/'PF_Mere_ActualPlasterCorner_BedsideSet.tscn').read_bytes()==(old/'PF_Mere_ActualPlasterCorner_BedsideSet.tscn').read_bytes()
all=[]
for rel in ['assets/map001/architecture/A-FLOOR-001','assets/map001/shared/materials/RowanParquet']:
 for p in sorted((floor/rel).rglob('*')):
  if not p.is_file() or p.name.endswith('.uid'):continue
  b=p.read_bytes();rp=p.relative_to(floor);q=H/rp;q.parent.mkdir(parents=True,exist_ok=True)
  if q.exists():assert q.read_bytes()==b,rp
  else:q.write_bytes(b)
  all.append(dict(path=str(rp),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
for n in ['MAT_URB_Concrete_Cast_001.tres',*re.findall(r'path="res://([^"]+)"',(floor/'MAT_URB_Concrete_Cast_001.tres').read_text())]:
 p=floor/n;q=H/n
 assert p.is_file() and q.is_file() and p.read_bytes()==q.read_bytes(),n
 all.append(dict(path=n,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),shared=True))
f=['[gd_scene load_steps=3 format=3]','','[ext_resource type="PackedScene" path="res://PF_Mere_ActualPlasterCorner_BedsideSet.tscn" id="set"]','[ext_resource type="PackedScene" path="res://assets/map001/architecture/A-FLOOR-001/PF_URB_Rowan_Parquet_Floor_2m_001.tscn" id="parquet"]','','[node name="MereSupportedResidentialCorner" type="Node3D"]','metadata/scope = "Detached furnishing proof on four floor modules, not a completed map or apartment assembly."','','[node name="Contents" parent="." instance=ExtResource("set")]','[node name="Parquet" type="Node3D" parent="."]']
for ix in range(2):
 for iz in range(2):
  x=-3.65+ix*2;z=-4.+iz*2;q={(0,0):2,(0,1):1,(1,0):3,(1,1):0}[ix,iz]
  xoff,zoff=[(0,0),(0,2),(2,2),(2,0)][q]
  f.extend(['',f'[node name="Bay{ix}{iz}" parent="Parquet" instance=ExtResource("parquet")]',f'position = Vector3({x+xoff:.6f},0,{z+zoff:.6f})',f'rotation = Vector3(0,{q*math.pi/2:.9f},0)'])
s='\n'.join(f)+'\n';(H/'PF_Mere_ActualRowanFloor_Corner.tscn').write_text(s);(root/'receiver/PF_Mere_ActualRowanFloor_Corner.tscn').write_text(s)
(root/'proof/actual-new-floor-dependencies.json').write_text(json.dumps({'scope':'Architecture agent’s actual original A-FLOOR-001 native Rowan and registered original licensed Poly Haven source textures as supplied at time of test. No duplicate new inventory. Four coordinate-registered shared instances; original floorless control untouched.','existing_fixture':'C-BED_MATTRESS-001/recovery-real-plaster-bedside','new_bounded_plan':'4 × native 2×2 m floor bays; x [-3.65,0.35], z [-4,0]; open stage beyond walls, not a full room or map','new_genuine_floor_dependencies':all},indent=2)+'\n')
