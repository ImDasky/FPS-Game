from pathlib import Path
import subprocess,json,sys
from PIL import Image
r=Path(sys.argv[1]);basis=Path(sys.argv[2]);exe=r/'proof/source-depth-test';out={}
for variant,root in [('before',basis),('candidate',r)]:
 rows=[]
 for t in ['Near','Far']:
  for cam in ['beauty','front','right','standing']:
   temp=r/'proof'/f'{variant}-{t}-{cam}.ppm'
   p=subprocess.run([str(exe),str(root/'production/Map001/Props/C-BED_MATTRESS-001/meshes'),t,cam,str(temp)],capture_output=True,text=True,check=True);row=json.loads(p.stdout);rows.append(row)
   if t=='Near' and cam=='beauty':Image.open(temp).save(r/'previews'/f'{variant}-cover-diagnostic.png')
   temp.unlink()
 out[variant]=rows
summary={k:{'covered_probe_pixels':sum(x['measured_overlay_pixels']for x in rows),'visible_underlay_pixels':sum(x['outer_skin_occlusion_deficit_pixels']for x in rows),'worst_per_view':max(x['outer_skin_occlusion_deficit_pixels']for x in rows)}for k,rows in out.items()}
(r/'proof/visible-cover-rebuild-comparison.json').write_text(json.dumps({'scope':'Perspective-correct CPU depth rasterization of the actual outer mattress/seat welts and physical throw at 900x660. Fixed views have same lens/poses in before and candidate; four camera angles x two actual LODs. Only visible-side upper outer band >0.4mm depth reversal counted, after 1px blanket-silhouette erosion. Static CPU geometric diagnostic, no game renderer/target GPU claim. Lower blanket/body self-invisibility excluded, no synthetic new asset pixels.','summary':summary,'views':out},indent=2)+'\n');print(summary)
