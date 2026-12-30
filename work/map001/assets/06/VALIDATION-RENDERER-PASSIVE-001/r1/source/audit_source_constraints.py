"""Read-only static source review combined with actual headless resource witness.
Does not model or execute the GPU. Run from this diagnostic's original relative repo path."""
from pathlib import Path
import hashlib,json,re
r=Path(__file__).resolve().parents[1]
p=json.loads((r/'source/original-project-and-fx-source-pins.json').read_text())
native=json.loads((r/'evidence/native-passive-resource-and-geometry.json').read_text())
src=r.parents[1]
out=[]
for row in native['rows']:
 path=row['actual_shader_resource_path'].removeprefix('res://work/map001/assets/06/')
 e=next(v for v in p['files'] if v['path']==path)
 raw=(src/path).read_bytes();s=raw.decode()
 assert len(raw)==e['bytes'] and hashlib.sha256(raw).hexdigest()==e['sha256']==row['actual_shader_source_sha256']
 assert row['actual_native_geometry']['surface_count']==1
 q={'asset':row['asset'],'shader_actual_source_readback_sha256':e['sha256'],'actual_native_geometry':row['actual_native_geometry'],'initial_visible':row['initial_visible'],'registered_resource_shared':row['mesh_resource_shared'] and row['shader_resource_shared'],'per_instance_material_distinct':row['shader_material_instances_distinct']}
 if 'Quaymere' in row['asset']:
  assert 'for(int i=0;i<8;i++)' in s and 'hint_depth_texture' in s
  q['source_candidate_fragment_cost']='one source depth lookup (textureLod), up to eight analytic patch subexpressions; loop and ordinary fragment falloffs, compiler/runtime behavior unmeasured'
  q['source_optical_depth_path']='GL branch reconstructs depth from dep*2-1; actual GPU branch execution, depth, transparent sorting, color not observed'
  q['source_explicit_GL_color_transfer']=False
  q['observed_source_risk']='GL depth branch but no explicit color conversion unlike Marshbank. Potential tonal inconsistency only; compare on supported native renderer at same inputs. Fade is applied after patch evaluations; no actual overdraw or GPU time measured.'
 elif 'Marshbank' in row['asset']:
  assert 'for(int i=0;i<4;i++)' in s and 'for(int side=0;side<2;side++)' in s and 'linear_to_compat_srgb' in s
  q['source_candidate_fragment_cost']='one source depth lookup, up to four by two authored radiance-density subexpressions, fade applied afterward; unmeasured compiler/runtime behavior'
  q['source_optical_depth_path']='explicit GL depth and color branches. Native GPU optical and transparency mixing unverified'
  q['source_explicit_GL_color_transfer']=True
  q['observed_source_risk']='Default visibility true (confirmed native). Largest declared proxy may occupy much screen area when near, and manual opaque depth requires in-engine test against existing transparent art.'
 else:
  assert 'depth_prepass_alpha' in s and len(row['actual_bound_textures'])==2
  q['source_candidate_fragment_cost']='two declared 2D texture sample expressions for non-discarded fragment; declared alpha depth prepass and shadow contribution; actual passes, GPU time, overdraw unverified'
  q['observed_source_risk']='Alpha/depth-prepass/shadow behavior and animated blend surfaces need native graphical validation.'
  q['actual_bound_texture_resources']=row['actual_bound_textures']
 out.append(q)
record={'scope':'Exact original source static work counts plus actual native resource geometry. No hardware speed, actual fragment counts, texture GPU memory or draw calls claimed. Original project rendering target/configuration is not hardware acceptance.','current_exact_repo_commit':p['commit'],'native_headless_report_checks':native['actual_node_resource_checks'],'renderer_config_reported':native['configured_renderer'],'actual_headless_display':native['display_server'],'current_reported_driver':native['driver_reported_by_native_API'],'actual_rendering_device_available':native['rendering_device_available'],'actual_rows':out,'hardware_targets_unconfirmed':True,'must_hold':['Native GL raster/sRGB comparison at fixed camera and exposure; transparent/opaque depth occlusion and alpha ordering; actual GPU timings, frame-time, shader passes, texture memory and representative overlap; no measured hardware approval.'],'recommendation':'No speculative correction from headless-only observations. Leave original held donors untouched.'}
(r/'evidence/source-constraint-analysis.json').write_text(json.dumps(record,indent=2)+'\n')
