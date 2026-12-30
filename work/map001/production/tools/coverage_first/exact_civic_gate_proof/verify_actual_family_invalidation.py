#!/usr/bin/env python3
"""Actual nine-slot source/receipt graph tests using the root affected_gates helper.
This is an adapter/witness, not a second generic invalidation compiler. Pure hypothetical controls; no assets or approval state written.
"""
from pathlib import Path
import argparse,hashlib,importlib.util,json,sys,time,copy
sys.dont_write_bytecode=True
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 a=argparse.ArgumentParser(__doc__);a.add_argument('--graph',type=Path,required=True);a.add_argument('--helper',type=Path,required=True);a.add_argument('--current-witness',type=Path,required=True);a.add_argument('--output',type=Path,required=True);x=a.parse_args()
 graph=json.loads(x.graph.read_text());table=graph['input_key_table'];ids=dict(table)
 assert len(ids)==len(table)==1180
 records=[{'gate_id':g['gate_id'],'required_inputs':[table[j][0] for j in g['required_input_ids']],'inputs':{table[j][0]:table[j][1] for j in g['required_input_ids']}} for g in graph['gate_records']]
 assert len(records)==169 and len({g['gate_id'] for g in records})==169
 spec=importlib.util.spec_from_file_location('coverage_root_helper',x.helper);helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)
 observed=helper.affected_gates
 witness=json.loads(x.current_witness.read_text());assert graph['canonical_current_source_ref']==witness['pinned_main_ref'] and len(witness['ordered_observed_git_blobs_and_sizes'])==graph['source_body_current_exact_count']==312
 approval=copy.deepcopy(graph['current_canonical_states_unchanged']);assert len(approval)==9 and all(v['status']=='REVISION_REQUIRED' and v['visual_quality_score'] is None for v in approval.values())
 # Explicit expected receipt sets based on the known actual dependencies, not on helper output.
 A=lambda token:[token+':'+s for s in list(approval)]
 shared_assets=['B-STREET_SIGN-001','B-STREET_SIGN-002','B-STREET_SIGN-003','B-STREET_SIGN-004','B-STREET_SIGN-005','B-TRASH_CAN_DUMPSTER-005','B-TRASH_CAN_DUMPSTER-006','B-STREETLIGHT-003']
 six=['B-STREET_SIGN-004','B-STREET_SIGN-005','B-STREETLIGHT-003','B-TRASH_CAN_DUMPSTER-005','B-TRASH_CAN_DUMPSTER-006','B-PLANTER-004']
 specialized_shared=[s for s in six if s!='B-PLANTER-004']
 donor=next(k for k in ids if k.startswith('repo:') and k.endswith('/Fenwick_ReturnedZinc_NormalGL.png'))
 missing=next(k for k in ids if k.startswith('repo:') and k.endswith('/MAT_Vellwick_face.tres'))
 old={v['current_canonical_key']:v['old_identity_token'] for v in graph['actual_branwick_verified_previous_replay_control'].values()}
 kin='Map001/Props/B-TRASH_CAN_DUMPSTER-006/revisions/r1_1/meshes/SM_Kinsley_paint_Near.obj'
 full_assembly=['ASSEMBLY:henshaw-source-seat','ASSEMBLY:frontage-source-seat','ASSEMBLY:frontage-inner-native-hold','ASSEMBLY:frontage-inner-source-seam-hold']
 actual_cases=[
 ('unchanged_exact_inputs',{},[], 'Source-compatible prior receipts; failed/held prior states remain held.'),
 ('planted_shared_donor_byte_change',{donor:'TEST_ONLY_NEVER_COMMITTED_SOURCE_CHANGE'},
  ['CACHE:Map001/Props/B-TRASH_CAN_DUMPSTER-002/textures/Fenwick_ReturnedZinc_NormalGL.png']+['CLOSURE:'+s for s in shared_assets]+['GEOMETRY:'+s for s in shared_assets]+['SPECIALIZED:'+s for s in specialized_shared]+['FAMILY-DISTINCT:geometry-three','FAMILY-DISTINCT:geometry-six']+full_assembly,
  'Eight dependent source variants, not Rookery; exact evidence graph propagates to affected detached receipts.'),
 ('planted_missing_original_Vellwick_material',{missing:None},['CLOSURE:B-STREET_SIGN-001','GEOMETRY:B-STREET_SIGN-001','FAMILY-DISTINCT:geometry-three'],
  'Mirrors prior actual missing-material native negative; imported mesh/texture caches and unrelated Canal remain independent.'),
 ('counterfactual_two_verified_old_Branwick_mesh_bodies',old,
  ['ASSEMBLY:henshaw-source-seat','CACHE:Map001/Props/B-TRASH_CAN_DUMPSTER-005/meshes/SM_Branwick_zinc_Far.obj','CACHE:Map001/Props/B-TRASH_CAN_DUMPSTER-005/meshes/SM_Branwick_zinc_Near.obj','CLOSURE:B-TRASH_CAN_DUMPSTER-005','FAMILY-DISTINCT:geometry-six','GEOMETRY:B-TRASH_CAN_DUMPSTER-005','SPECIALIZED:B-TRASH_CAN_DUMPSTER-005'],
  'Actual prior R1 archive/source pin bytes differ from selected R1.1 bodies; hypothetical old body replacement only, never writes source. Henshaw uses Branwick; frontage and inner-room do not.'),
 ('planted_native_closure_test_source_change',{graph['native_test_key']:'TEST_ONLY_NEW_TEST_SOURCE'},A('CLOSURE'),'Only the native graph test receipt depends on this particular test file; cache-byte comparison and specialized tests use their own code.'),
 ('planted_geometry_six_test_source_change',{graph['geometry_six_test_key']:'TEST_ONLY_NEW_TEST_SOURCE'},
  ['FAMILY-DISTINCT:geometry-six']+['GEOMETRY:'+s for s in six]+['SPECIALIZED:'+s for s in six],
  'Actual six-asset replay shares the geometry test adapter; separate three-asset gate and cold import proof unaffected.'),
 ('planted_grade_receiver_source_change',{graph['actual_grade_receiver_key']:'TEST_ONLY_GRADE_SOURCE_CHANGE'},['SPECIALIZED:B-PLANTER-004','SPECIALIZED:B-TRASH_CAN_DUMPSTER-006'],'Exact original grade receiver is used by only these specialized replay scripts; local geometry plane and different detached receiver evidence not assumed affected.'),
 ('planted_wall_receiver_source_change',{graph['actual_wall_receiver_key']:'TEST_ONLY_WALL_SOURCE_CHANGE'},['SPECIALIZED:B-STREETLIGHT-003','SPECIALIZED:B-STREET_SIGN-004','SPECIALIZED:B-STREET_SIGN-005'],'Actual three wall receiver scripts, not universal invalidation.'),
 ('unadopted_new_master_path',{'repo:work/map001/assets/unselected/r-next/source-master':'TEST_ONLY_UNADOPTED'},[],'A new independent master revision does not invalidate any prior selected source receipt until explicitly referenced.'),
 ('explicit_new_Kinsley_selected_source_binding',{'selected-source-binding:B-TRASH_CAN_DUMPSTER-006':'TEST_ONLY_NEW_SELECTED_REVISION'},
  ['ASSEMBLY:frontage-inner-native-hold','ASSEMBLY:frontage-inner-source-seam-hold','ASSEMBLY:frontage-source-seat','CLOSURE:B-TRASH_CAN_DUMPSTER-006','FAMILY-DISTINCT:geometry-six','GEOMETRY:B-TRASH_CAN_DUMPSTER-006','SPECIALIZED:B-TRASH_CAN_DUMPSTER-006'],
  'Explicit adoption changes proof dependencies, not prior historical approval. Old separate raw imported cache result is not approval for new source.'),
 ('planted_selected_Kinsley_imported_cache_output_change',{'actual-imported-cache-output:'+kin:'TEST_ONLY_CACHE_CHANGE'},
  ['ASSEMBLY:frontage-source-seat','CACHE:'+kin,'CLOSURE:B-TRASH_CAN_DUMPSTER-006','FAMILY-DISTINCT:geometry-six','GEOMETRY:B-TRASH_CAN_DUMPSTER-006','SPECIALIZED:B-TRASH_CAN_DUMPSTER-006'],
  'These actual six-prop geometry and frontage source checks consume the same batch imported cache/output identity; earlier separate source-host receipts remain historical until explicit adoption.')]
 out=[];start=time.perf_counter()
 for name,changed,expect,why in actual_cases:
  actual=observed(records,changed);expect=sorted(expect)
  assert actual==expect,(name,actual,expect)
  out.append({'case':name,'exact_changed_input_keys':list(changed),'changed_value_tokens':changed,'expected_affected_gate_ids':expect,'actual_helper_affected_gate_ids':actual,'exact_expected_match':True,'explanation':why})
 # Remove a genuinely required pin from only one existing receipt. No actual source deletion.
 bad=copy.deepcopy(records);target=next(r for r in bad if r['gate_id']=='GEOMETRY:B-TRASH_CAN_DUMPSTER-006')
 del target['inputs'][graph['geometry_six_test_key']]
 actual=observed(bad,{})
 assert actual==['GEOMETRY:B-TRASH_CAN_DUMPSTER-006']
 out.append({'case':'planted_missing_required_test_identity_in_one_record','exact_missing_required_key':graph['geometry_six_test_key'],'expected_affected_gate_ids':['GEOMETRY:B-TRASH_CAN_DUMPSTER-006'],'actual_helper_affected_gate_ids':actual,'exact_expected_match':True,'explanation':'Record missing an explicitly required pin is stale even with no changed-source input. All other records remain exactly populated.'})
 assert graph['current_canonical_states_unchanged']==approval
 held=[q for q in graph['gate_records'] if q['actual_observed_state'].startswith('HELD_')]
 assert len(held)==2 and graph['whole_quality_hold_count']==9
 report={'scope':'Actual existing source/receipt dependency graph adapter to root affected_gates helper. Hypothetical test inputs only; no source change, not a new compiler, no accepted gate, no registry write, no new native or visual testing.','actual_graph_sha256':H(x.graph.read_bytes()),'actual_root_helper_sha256':H(x.helper.read_bytes()),'actual_current_source_pin_witness_sha256':H(x.current_witness.read_bytes()),'actual_input_identities':len(table),'actual_gate_records':len(records),'actual_test_controls_passed':len(out),'actual_test_controls_failed':0,'actual_test_wall_s':round(time.perf_counter()-start,6),'actual_cases':out,'unchanged_quality_hold_count':graph['whole_quality_hold_count'],'unchanged_prior_distinct_failed_context_receipt_ids':[q['gate_id'] for q in held],'actual_prior_quality_approval_changes':0,'note':'No stale evidence result means unchanged required input identity only, never indicates approval. Existing 9 REVISION_REQUIRED records and distinct interior placement/source-seam failures remain unchanged.'}
 x.output.write_text(json.dumps(report,indent=2)+'\n')
 print('ACTUAL_CIVIC_GATE_CONTROLS',len(out),'passed;',len(records),'receipt records;',len(table),'input identities; no promotions')
if __name__=='__main__':main()
