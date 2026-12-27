"""Independent domain check on actual native normals and UVs, distinct from the authoring code.
Checks macro rib orientation, and whether restored detail double-counts the macro rib on a formed face.
Uses a bounded x-slope comparison, not GPU/readback BRDF or exact original residual binary."""
from pathlib import Path
import sys,json,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
host=Path(sys.argv[1]).resolve();dest=Path(sys.argv[2]).resolve();a=host/'native-panels';proof=json.loads((a/'native-proof.json').read_text());assert not proof['errors']
p=host/'textures';m=lambda r:np.asarray(Image.open(p/('TEX_URB_Corrugated_Iron_001_'+r+'.png')),dtype='f')/127.5-1
raw=m('NormalGL');res=m('NormalResidualGL');out=[]
for tier in ['Near','Far']:
 nm=np.fromfile(a/(tier+'-0-norm.f32'),'<f4').reshape(-1,3);uv=np.fromfile(a/(tier+'-0-uv.f32'),'<f4').reshape(-1,2)
 sel=nm[:,2]>.5;N=nm[sel];uv=uv[sel];root=N[:,0]/N[:,2];xy=[uv[:,1]*2048-.5,uv[:,0]*2048-.5]
 def take(z):return map_coordinates(z,xy,order=1,mode='nearest',prefilter=False)
 orig=take(raw[:,:,0]/raw[:,:,2]);fine=take(res[:,:,0]/res[:,:,2])
 rms=lambda x:float(np.sqrt(np.mean(x*x)))
 agreement=float(np.corrcoef(root,orig)[0,1]);good=rms(root+fine-orig);wrong=rms(root+orig-orig);flat=rms(orig-fine)
 assert agreement>.975 and good<.09 and good<wrong*.20 and rms(fine)>.04
 out.append({'tier':tier,'actual_native_front_samples':len(root),'source_to_shape_signed_x_slope_correlation':agreement,'original_full_normal_vs_native_shape_plus_residual_x_slope_rms':good,'wrong_full_normal_on_shape_x_slope_rms':wrong,'wrong_residual_on_flat_x_slope_rms':flat,'fine_residual_x_slope_rms':rms(fine),'unit':'Nx/Nz in the horizontal transverse corrugation direction, a local numerical diagnostic. Not a full directional/native shader or hardware result.'})
j={'scope':'Independently tested native imported front orientation and source-registered full/residual normal optical role. Original full normal was independently pinned. New residual is diagnostic reconstruction, not an exact old bit-recovery.','samples':out};dest.write_text(json.dumps(j,indent=2)+'\n');print([(x['tier'],round(x['source_to_shape_signed_x_slope_correlation'],5),round(x['original_full_normal_vs_native_shape_plus_residual_x_slope_rms'],5),round(x['wrong_full_normal_on_shape_x_slope_rms'],5)) for x in out],flush=True)
