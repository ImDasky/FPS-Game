"""Original same-asset targeted paint roughness correction.
Removes narrow registered brushed-zinc row bias only. Actual residual source marks retained; no generated noise."""
from pathlib import Path
import json,hashlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d
R=Path(__file__).resolve().parents[1];P=R/'production';A=P/'Map001/Props/B-STREETLIGHT-003';V=A/'revisions/r1_1';O=R/'r11-proof'
V.mkdir(exist_ok=True);(V/'materials').mkdir(exist_ok=True);(V/'textures').mkdir(exist_ok=True);O.mkdir(exist_ok=True)
stock=json.loads((R/'registered-stock.json').read_text());s=stock['Fenwick_ReturnedZinc_Roughness.png'];src=P/s['godot_path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==s['sha256']
rr=np.asarray(Image.open(src).convert('L'),dtype=float)/255.
med=np.median(rr,axis=1);low=gaussian_filter1d(med,24,mode='wrap');bias=med-low
clean=rr-bias[:,None]
orig=np.asarray(Image.open(A/'textures/Brookmere_WeatheredSatinCast_Registered_Roughness.png').convert('L'),dtype=float)
ref=np.round(np.clip(.58+(rr-.43)*.66,0,1)*255);assert np.array_equal(orig,ref)
now=np.uint8(np.round(np.clip(.58+(clean-.43)*.66,0,1)*255))
dest=V/'textures/Brookmere_CastPaint_DirectionalBiasCorrected_Roughness.png';Image.fromarray(now).save(dest)
def high(a):
 m=np.median(a,axis=1);return m-gaussian_filter1d(m,24,mode='wrap')
before=float(np.std(high(orig)));after=float(np.std(high(now.astype(float))))
# Actual within-row residuals retain their original relative differences to within 8-bit quantization.
b=orig-np.median(orig,axis=1)[:,None];c=now.astype(float)-np.median(now,axis=1)[:,None];err=float(np.sqrt(np.mean((b-c)**2)))
out={'scope':'Only the authored cast paint roughness derivative; registered returned-zinc original is unchanged for actual exposed zinc role. Removed measured high-frequency row median stripe bias, preserved broad roughness and authentic local source residuals. No random replacement noise or source geometry changes.','original_stock':s,'sigma_rows':24,'old_directional_row_highpass_std_8bit':before,'new_directional_row_highpass_std_8bit':after,'relative_reduction_percent':100*(1-after/before),'within_row_residual_rmse_8bit':err,'original_map_sha256':hashlib.sha256((A/'textures/Brookmere_WeatheredSatinCast_Registered_Roughness.png').read_bytes()).hexdigest(),'revised_map_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'dimensions':[now.shape[1],now.shape[0]],'old_mean_8bit':float(orig.mean()),'new_mean_8bit':float(now.mean())}
(O/'actual-directional-roughness-correction.json').write_text(json.dumps(out,indent=2)+'\n')
# Exact native alternate cast material, same shared stock and parameters except one unique roughness path.
srcmat=A/'materials/MAT_Brookmere_cast.tres'
m=srcmat.read_text().replace('Map001/Props/B-STREETLIGHT-003/textures/Brookmere_WeatheredSatinCast_Registered_Roughness.png','Map001/Props/B-STREETLIGHT-003/revisions/r1_1/textures/'+dest.name)
assert m!=srcmat.read_text()
(V/'materials/MAT_Brookmere_cast_R1_1.tres').write_text(m)
# Actual inherited native prefab reuses base scene and every existing mesh/collision; changes only two cast material instances.
r='res://Map001/Props/B-STREETLIGHT-003/'
scene=['[gd_scene load_steps=3 format=3]','',f'[ext_resource type="PackedScene" path="{r}PF_BrookmereLaneWallFixture.tscn" id="base"]',f'[ext_resource type="StandardMaterial3D" path="{r}revisions/r1_1/materials/MAT_Brookmere_cast_R1_1.tres" id="paint"]','','[node name="BrookmereLaneWallFixtureR11" instance=ExtResource("base")]','','[node name="Near_cast" parent="." index="0"]','material_override = ExtResource("paint")','','[node name="Far_cast" parent="." index="4"]','material_override = ExtResource("paint")','']
(V/'PF_BrookmereLaneWallFixture_R1_1.tscn').write_text('\n'.join(scene)+'\n')
print('DIRECTIONAL_CAST_CORRECTION',before,after,out['relative_reduction_percent'],err)
