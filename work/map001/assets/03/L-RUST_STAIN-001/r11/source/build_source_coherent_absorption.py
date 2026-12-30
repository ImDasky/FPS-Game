"""R1.1 measured thin optical chromatic absorption correction, distinct from original absolute-color transfer. The exact existing R1 source-derived alpha and ORM remain unchanged. Preserve all recipient high frequency, normal/AO and geometry. The measured reference is actual local source substrate median in linear color, not an authored arbitrary hue. No new photos/material maps."""
from pathlib import Path
import json,numpy as np,hashlib
from scipy.ndimage import gaussian_filter
from PIL import Image
r=Path(__file__).resolve().parents[1];a=r.parent;old=a/'crowhurst-rust-r1';S=a/'narrow-seam-r1';p=r/'production'
raw=np.asarray(Image.open(S/'licensed/concrete_slab_wall_02_diff_2k.jpg'),float)/255.;lin=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)
A=np.asarray(Image.open(old/'production/TEX_Crowhurst_ActualOchreStreak_AlbedoAlpha.png'));sel=A[...,3]>=60
b=gaussian_filter(lin(raw),(3,14,0),mode='wrap')[593:704,705:803];med=np.median(b[sel],axis=0);endpoint=lin(np.array([138,123,102])/255.);ratio=endpoint/med
assert all((ratio>.5)&(ratio<=1.01)) and sel.sum()==575
s=(old/'production/SH_Crowhurst_VerticalBoundOchre.gdshader').read_text();s=s.replace('shader_type spatial;','// R1.1 thin chromatic absorption; all R1 actual source shape and channels retained.\nshader_type spatial;')
s=s.replace('uniform float receiver_specular',f'uniform vec3 measured_clean_reference_linear = vec3({med[0]:.9f},{med[1]:.9f},{med[2]:.9f});\nuniform float receiver_specular')
s=s.replace('ALBEDO=mix(texture(base_color,UV).rgb,d.rgb,a);','vec3 stock=texture(base_color,UV).rgb;\n    vec3 measured_ratio=d.rgb/max(measured_clean_reference_linear,vec3(0.001));\n    ALBEDO = stock * mix(vec3(1.0), measured_ratio, a);')
(p/'SH_Crowhurst_RegisteredAbsorption.gdshader').write_text(s)
for name in ['Tavernell','Concrete040']:
 q=(old/'production'/f'MAT_Crowhurst_{name}.tres').read_text().replace('SH_Crowhurst_VerticalBoundOchre.gdshader','SH_Crowhurst_RegisteredAbsorption.gdshader').replace('path="TEX_Crowhurst_ActualOchreStreak','path="../../r1/production/TEX_Crowhurst_ActualOchreStreak').replace('actual registered ochre streak','actual measured chromatic absorption')
 q+=f'\nshader_parameter/measured_clean_reference_linear = Vector3({med[0]:.9f},{med[1]:.9f},{med[2]:.9f})\n'
 (p/f'MAT_Crowhurst_{name}.tres').write_text(q)
for name in ['TavernellReceiver','Concrete040Receiver']:
 (p/f'PF_Crowhurst_{name}.tscn').write_text((old/'production'/f'PF_Crowhurst_{name}.tscn').read_text())
j={'scope':'Measured single optical shader correction: actual source endpoint / actual median clean-reference linear RGB across the exact 575 original nonzero-core source pixels. Absolute deposit RGB mixing suppressed receiver aggregate; thin multiplicative optical attenuation retains all relative high-frequency source-color detail where mask applies. Source photograph, mask, roughness and native physical geometry are unchanged. Native standalone Decal remains original absolute-color approximation, not visually preferred until tested. No arbitrary repaint.','clean_reference_source_core_count':int(sel.sum()),'clean_reference_linear_RGB':med.tolist(),'actual_RGB_endpoint_linear':endpoint.tolist(),'actual_linear_attenuation_ratio':ratio.tolist(),'actual_source_RGBA_sha256':hashlib.sha256((old/'production/TEX_Crowhurst_ActualOchreStreak_AlbedoAlpha.png').read_bytes()).hexdigest(),'actual_source_ORM_sha256':hashlib.sha256((old/'production/TEX_Crowhurst_ActualOchreStreak_ORM.png').read_bytes()).hexdigest(),'recipient_color_response':'stock_linear_rgb * mix(vec3(1), observed_endpoint / measured_adjacent_clean_reference, actual_alpha); actual normals and AO unchanged; local roughness treatment exactly R1.'}
(r/'evidence/actual-measured-absorption-reference.json').write_text(json.dumps(j,indent=2)+'\n');print(j['actual_linear_attenuation_ratio'])
