# Independent source-code parent/child arithmetic from actual native mip sample bytes.
import numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent
a=json.loads((p/'actual-native-mip-role-candidate-receipt.json').read_text())
pre=json.loads((p/'predeclared-independent-mip-sample-tolerances.json').read_text())
out=[];checks=[]
for row in a['actual_native_levels']:
 role=row['role'];errors=[];lengths=[];bad=[]
 for level in row['actual_levels']:
  for x in level['actual_sample_codes']:
   obs=np.array(x['actual'],float);pr=np.array(x['actual_four_parent_codes'],float)
   ave=pr.mean(axis=0)
   if role=='NormalGL':
    v=ave/255*2-1; expected=(v/np.linalg.norm(v)+1)*127.5
    lengths.append(float(np.linalg.norm(obs/255*2-1)))
    limit=pre['normal_normalized_expected_code_error_max']
   else:
    expected=ave; limit=pre['scalar_and_color_expected_code_error_max']
   error=float(np.max(np.abs(expected-obs)));errors.append(error)
   if error>limit:bad.append({'level':level['level'],'xy':x['xy'],'error':error})
 checks.append({'check':role+' independent actual 2x2 code role arithmetic','passed':not bad and len(errors)==221,'actual_count':len(errors),'bad':bad})
 if lengths:
  lo,hi=pre['normal_decoded_vector_length_range']
  checks.append({'check':'actual lower normal vectors retain bounded unit length','passed':min(lengths)>=lo and max(lengths)<=hi,'range':[min(lengths),max(lengths)]})
 out.append({'role':role,'actual_independent_pixel_samples':len(errors),'max_abs_code_error':max(errors),'normal_decoded_lengths_range':[min(lengths),max(lengths)] if lengths else None,'actual_bad_samples':len(bad)})
result={'scope':'Independent parent/child code arithmetic sampled from actual native lower-mip bytes. Encoded scalar/color averaging, normal vector average and renormalization. Not actual GPU texture-residency/visual or color-space optimal filter claim.','checks':checks,'passed':sum(x['passed'] for x in checks),'total':len(checks),'roles':out}
(p/'actual-independent-native-mip-role-math.json').write_text(json.dumps(result,indent=2)+'\n')
print('ACTUAL NATIVE MIP ROLE MATH',result['passed'],'/',result['total'],sum(i['actual_independent_pixel_samples'] for i in out))
raise SystemExit(0 if result['passed']==result['total'] else 1)
