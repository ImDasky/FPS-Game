"""Use pre-registered genuine original native-source camera ray groups and actual source images.
Metrics are display-code proxies, never physical lux, GPU shading or game performance.
"""
from pathlib import Path
from PIL import Image,ImageFont,ImageDraw
import hashlib,json,numpy as np
r=Path(__file__).resolve().parents[1];p=r/'previews';h=lambda b:hashlib.sha256(b).hexdigest();mask=json.loads((r/'evidence/native-source-camera-ray-sample-mask.json').read_text());rec=json.loads((p/'actual-source-light-study-render-receipt.json').read_text())
names=['doorway_inward','original_inside_eye'];modes=['underfilled_negative','baseline','balanced_candidate'];I={};metrics={}
def summarize(data):
 l=data[:,0]*.2126+data[:,1]*.7152+data[:,2]*.0722
 a={'sample_count':len(data),'median_display_luma_8bit':float(np.median(l)),'p10_display_luma':float(np.percentile(l,10)),'p90_display_luma':float(np.percentile(l,90)),'dark_below_25_code_fraction':float(np.mean(l<25)),'near_black_below_10_code_fraction':float(np.mean(l<10)),'highlight_luma_above_245_fraction':float(np.mean(l>245)),'median_rgb_8bit':list(map(float,np.median(data,axis=0)))}
 return a
for n in names:
 I[n]={};metrics[n]={}
 for mode in modes:
  f=p/(n+'-'+mode+'.jpg');v=next(x for x in rec['actual_source_renders'] if x['camera']==n and x['profile']==mode)
  assert f.stat().st_size==v['bytes'] and h(f.read_bytes())==v['sha256'];im=Image.open(f).convert('RGB');assert im.size==(640,384);I[n][mode]=np.asarray(im).astype('f4')
 for group,parts in mask['pixel_sample_mask_xy'][n].items():
  q=np.asarray(parts,'i4');X,Y=q[:,0],q[:,1];tags={m:summarize(I[n][m][Y,X])for m in modes}
  # Compare actual matched source sample edges at 4px within the same original role group. This is an image contrast proxy, not a surface grade.
  coord={tuple(a):j for j,a in enumerate(parts)};pairs=np.array([(j,coord[(x+4,y)])for j,(x,y)in enumerate(parts)if (x+4,y)in coord],dtype='i4')
  for md in modes:
   pix=I[n][md][Y,X];lum=pix@np.array([.2126,.7152,.0722])
   tags[md]['median_4px_horizontal_luma_edge_change_proxy']=float(np.median(np.abs(lum[pairs[:,0]]-lum[pairs[:,1]])))if len(pairs)else None
  baseline=tags['baseline'];candidate=tags['balanced_candidate'];under=tags['underfilled_negative'];metrics[n][group]={'profiles':tags,'candidate_minus_original_median_8bit_luma_delta':candidate['median_display_luma_8bit']-baseline['median_display_luma_8bit'],'negative_minus_baseline_median_8bit_luma_delta':under['median_display_luma_8bit']-baseline['median_display_luma_8bit'],'candidate_minus_original_dark_fraction_delta':candidate['dark_below_25_code_fraction']-baseline['dark_below_25_code_fraction'],'sample_role_note':'Original outer assembly plaster label includes inward-facing entrance surface for reverse camera, not necessarily exterior sunlit area.'if group=='original_outer_plaster' else ''}
o={'scope':'Actual fixed native camera source ray masks by original source mesh/material role, exact genuine CPU-rendered JPEGs using native study mode values. Display-code proxies only, not photometric lux, physical luminance, live native GPU or image quality certification. Transparent glass excluded from original ray group classification. Original reverse entrance-side plaster may be inside-facing. Exterior original paving and unoccluded sky separately measured.','source_mask_sha256':h((r/'evidence/native-source-camera-ray-sample-mask.json').read_bytes()),'actual_cpu_source_raw_render_receipt_sha256':h((p/'actual-source-light-study-render-receipt.json').read_bytes()),'actual_native_mask_samples_per_camera':15360,'comparison':metrics}
(r/'evidence/actual-matched-lighting-display-metrics.json').write_text(json.dumps(o,indent=2)+'\n')
# Genuine six frame source contact sheet. No photoshop corrections, only resizing, labeled.
canvas=Image.new('RGB',(1240,1010),(20,25,27));d=ImageDraw.Draw(canvas);font=lambda x:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',x)
def put(x,y,v,k=15,col=(221,224,219)):d.text((x,y),v,font=font(k),fill=col)
put(15,11,'WICKLOW / doorway daylight readability study',28,(242,240,233));put(17,52,'Same actual native source geometry, PBR textures, camera transforms, CPU tone/exposure and sun; only test bounce changed.',15)
for i,n in enumerate(names):
 y=90+306*i;put(14,y-19,'Threshold inward source'if i==0 else 'Original native InsideEye / reverse source view',16)
 for k,mode in enumerate(modes):
  f=p/(n+'-'+mode+'.jpg');im=Image.open(f).convert('RGB');im=im.resize((405,243),Image.Resampling.LANCZOS);x=9+413*k;canvas.paste(im,(x,y+7))
  title={'underfilled_negative':'UNDERFILLED / negative','baseline':'ORIGINAL / control','balanced_candidate':'BALANCED / test-only'}[mode];put(x+7,y+13,title,15,(255,254,244))
  g='interior_plaster'if i==0 else 'exterior_pavement';m=metrics[n][g]['profiles'][mode];put(x+4,y+257,f'{g.replace("_"," ")} median: {m["median_display_luma_8bit"]:.1f}/255',14)
# Show meaningful original-source matched material proxy, not overinterpret unchanged source. Clip dark-fraction and exterior anchor group.
a=metrics[names[0]]['interior_plaster'];b=metrics[names[0]]['interior_parquet'];c=metrics[names[1]]['exterior_pavement'];sky=metrics[names[1]].get('unoccluded_open_or_sky')
put(16,727,'Actual pre-registered source-ray material sample metrics',19,(239,239,230))
put(20,768,f'Interior plaster median  {a["profiles"]["baseline"]["median_display_luma_8bit"]:.1f} → {a["profiles"]["balanced_candidate"]["median_display_luma_8bit"]:.1f};  parquet {b["profiles"]["baseline"]["median_display_luma_8bit"]:.1f} → {b["profiles"]["balanced_candidate"]["median_display_luma_8bit"]:.1f}',18)
put(20,808,f'Exterior pavement median  {c["profiles"]["baseline"]["median_display_luma_8bit"]:.1f} → {c["profiles"]["balanced_candidate"]["median_display_luma_8bit"]:.1f}',18)
put(20,844,f'Interior plaster dark (<25 code)  {100*a["profiles"]["baseline"]["dark_below_25_code_fraction"]:.1f}% → {100*a["profiles"]["balanced_candidate"]["dark_below_25_code_fraction"]:.1f}%',18)
if sky:put(20,883,f'Unoccluded sky/open median  {sky["profiles"]["baseline"]["median_display_luma_8bit"]:.1f} → {sky["profiles"]["balanced_candidate"]["median_display_luma_8bit"]:.1f}',16)
put(17,953,'Source CPU renders / display-code statistics only — no live Godot visuals or measured GI/performance, no production lighting approval.',13)
primary=p/'Wicklow-R-LIGHT-003-R1-actual-lighting-comparison.jpg';canvas.save(primary,quality=91,subsampling=0,optimize=True)
print('Primary',primary.stat().st_size,h(primary.read_bytes()))
for n in names:
 print(n,[(k,round(x['candidate_minus_original_median_8bit_luma_delta'],2),round(x['negative_minus_baseline_median_8bit_luma_delta'],2))for k,x in metrics[n].items()])
