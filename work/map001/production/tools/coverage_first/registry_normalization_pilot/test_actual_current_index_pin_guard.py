"""Actual remote verified 106 base + explicitly synthetic index guard controls; no canonical edits."""
from pathlib import Path
import argparse,json
import normalize_draft_registry as n
import verified_registry_snapshot as v
def test(s):
    remote=s/"remote106-verified-reconstruction";r=remote/"receipt.json";pin=n.git_blob(r.read_bytes());assert pin=="4e7d21d4efbace73b2f9f5b3cf8caa8cdf893d24"
    target="4f1d793be92a2f476bed072bf78a2375fdc1d7d2";actual=remote/"index.json";idx=n.strict_json(actual.read_bytes())
    assert n.git_blob(actual.read_bytes())=="69da5deaa162e9fbade4d38190b7e7424b2a5839"
    old,summary=v.read_pinned(r,pin,remote/"normalized","normalized",index=actual,expected_index_blob=n.git_blob(actual.read_bytes()))
    assert n.git_blob(old)==target
    idx["draft_coverage"].update(expanded_registry_git_blob=target,normalized_registry_receipt=v.RECEIPT,normalized_snapshot_receipt_git_blob=pin)
    valid=s/"latest106-synthetic-authoritative-index-valid.json";v.exclusive_json(valid,idx)
    projected,new_summary=v.read_pinned(r,pin,remote/"normalized","normalized",index=valid,expected_index_blob=n.git_blob(valid.read_bytes()),require_current_index_snapshot_pin=True)
    assert projected==old and summary==new_summary
    wrong=s/"latest106-synthetic-same-count-wrong-expanded-pin.json";idx["draft_coverage"]["expanded_registry_git_blob"]="81197fc608154f6e4290f0f80898ae8de699bdd6";v.exclusive_json(wrong,idx)
    bad_receipt=s/"latest106-synthetic-wrong-receipt-pin.json";idx["draft_coverage"]["expanded_registry_git_blob"]=target;idx["draft_coverage"]["normalized_snapshot_receipt_git_blob"]="997d8f92af151755b34d395d6e2726a0a291d040";v.exclusive_json(bad_receipt,idx)
    neg=[]
    def reject(label,path=None,strict=True):
        try:
            v.read_pinned(r,pin,remote/"normalized","normalized",index=path,expected_index_blob=n.git_blob(path.read_bytes())if path else None,require_current_index_snapshot_pin=strict)
        except ValueError as e:neg.append({"control":label,"rejected":True,"observed":str(e)})
        else:raise AssertionError("accepted stale/unsupported reader "+label)
    reject("same counts/timestamp but stale expanded identity, valid synthetic index body hash",wrong)
    reject("same counts/timestamp but stale receipt identity",bad_receipt)
    reject("strict migrated reader without current authoritative field",actual)
    reject("strict migrated reader without current pinned index")
    reject("historical compatibility mode still rejects a supplied stale pin",wrong,False)
    assert n.git_blob(actual.read_bytes())=="69da5deaa162e9fbade4d38190b7e7424b2a5839"
    return {"scope":"Actual prior remote verified 106 normalized base and exact historical real index; new index fields planted in synthetic scratch controls ONLY, not current canonical or published state.","actual_remote_previous_106_commit":"f92ddbeab1a2fb1545008a9ff7285a2973e5467c","actual_current_106_index_git_blob":n.git_blob(actual.read_bytes()),"actual_106_projection_git_blob":target,"actual_previous_remote_receipt_blob":pin,"synthetic_valid_index_git_blob":n.git_blob(valid.read_bytes()),"actual_historical_compatibility_read_still_pass":True,"synthetic_strict_index_read_exact_106":True,"actual_canonical_source_unchanged":True,"negative_controls":neg,"known_future_root_action":"Publish current expanded_registry_git_blob field with each coherent root snapshot; strict actual remote readback of real field required after introduction."}
if __name__=="__main__":
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("scratch",type=Path);x=a.parse_args();print(json.dumps(test(x.scratch),indent=2))
