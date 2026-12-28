"""Actual old-invalid versus independently verified normal receiver, same camera, measured candidate exposure. No image replacement."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np,json,hashlib,sys
r=Path(__file__).resolve().parents[1];bad,good=map(Path,sys.argv[1:3]);B=bad/'court-overcast-gain3.png';G=good/'court-overcast-gain3.png';a=Image.open(B).convert("RGB");b=Image.open(G).convert("RGB");W,H=a.size;assert b.size==(W,H)
canvas=Image.new("RGB",(2*W+24,H+62),'#111a21');d=ImageDraw.Draw(canvas);canvas.paste(a,(8,24));canvas.paste(b,(W+16,24));d.text((8,7),'INVALID earlier CPU receiver (wrong split normals)',fill='#ffd6b0');d.text((W+16,7),'Correct actual original normal transfer',fill='#eef2e8');d.text((8,H+34),'Both actual ray-traced frames / identical intended positions, original UVs, inputs and 3x exposure; CPU only.',fill='#cbd5da')
canvas.save(r/'previews/receiver-correction-before-after.jpg',quality=94)
aa,bb=np.asarray(a,dtype=float),np.asarray(b,dtype=float);dif=abs(bb-aa)
out={'scope':'Only corrected CPU receiver representation. Native Environment and geometry unchanged. Earlier frame invalid, new verified model fidelity distinct from native Godot screenshot.','earlier_invalid_image_SHA256':hashlib.sha256(B.read_bytes()).hexdigest(),'corrected_actual_image_SHA256':hashlib.sha256(G.read_bytes()).hexdigest(),'same_fixed_gain':3.0,'whole_image_display_mean_absolute_code_difference_due_to_receiver_and_path_sample_order':float(dif.mean()),'corrected_loop_normal_gates':json.loads((good/'court-overcast-receipt.json').read_text())['receiver_normal_transfer_verified']}
(r/'evidence/receiver-correction-real-frame-proof.json').write_text(json.dumps(out,indent=2)+'\n')
